"""
Greeks calculation module
Calculates option Greeks (Delta, Gamma, Theta, Vega, Rho) using Black-Scholes model
"""

import math
import numpy as np
from typing import Dict, Optional
from datetime import datetime
from scipy.stats import norm
from utils.logger import logger
from utils.exceptions import GreeksCalculationException
from config import config


class GreeksCalculator:
    """Calculates option Greeks using Black-Scholes model"""
    
    def __init__(self):
        """Initialize Greeks calculator"""
        self.risk_free_rate = config.RISK_FREE_RATE
    
    def calculate_all_greeks(self, spot_price: float, strike_price: float,
                            time_to_expiry_days: float, 
                            implied_volatility: float,
                            option_type: str = 'CALL',
                            dividend_yield: float = 0.0) -> Optional[Dict[str, float]]:
        """
        Calculate all Greeks for an option
        
        Args:
            spot_price: Current spot price
            strike_price: Strike price
            time_to_expiry_days: Days to expiry
            implied_volatility: IV as decimal (e.g., 0.25 for 25%)
            option_type: 'CALL' or 'PUT'
            dividend_yield: Dividend yield as decimal
            
        Returns:
            Dict with all Greeks or None on error
        """
        try:
            # Validate inputs
            if spot_price <= 0 or strike_price <= 0 or implied_volatility <= 0:
                raise ValueError(f"Invalid inputs: S={spot_price}, K={strike_price}, IV={implied_volatility}")
            
            if time_to_expiry_days <= 0:
                logger.warning(f"Expired option: {time_to_expiry_days} days to expiry")
                return self._expired_option_greeks(spot_price, strike_price, option_type)
            
            # Convert time to years
            t = time_to_expiry_days / 365.0
            
            # Black-Scholes parameters
            d1 = self._calculate_d1(spot_price, strike_price, t, 
                                   implied_volatility, self.risk_free_rate, dividend_yield)
            d2 = d1 - (implied_volatility * math.sqrt(t))
            
            greeks = {
                'delta': self._calculate_delta(d1, option_type),
                'gamma': self._calculate_gamma(spot_price, t, implied_volatility, d1),
                'theta': self._calculate_theta(spot_price, strike_price, t, 
                                             implied_volatility, self.risk_free_rate, 
                                             option_type, dividend_yield),
                'vega': self._calculate_vega(spot_price, t, d1),
                'rho': self._calculate_rho(strike_price, t, d2, option_type),
                'iv': implied_volatility,
                'spot_price': spot_price,
                'strike_price': strike_price,
                'time_to_expiry': time_to_expiry_days,
            }
            
            logger.debug(f"Calculated Greeks for {option_type}: δ={greeks['delta']:.4f}, γ={greeks['gamma']:.6f}")
            
            return greeks
            
        except Exception as e:
            logger.error(f"Error calculating Greeks: {e}")
            raise GreeksCalculationException(f"Failed to calculate Greeks: {str(e)}")
    
    def calculate_option_price(self, spot_price: float, strike_price: float,
                              time_to_expiry_days: float,
                              implied_volatility: float,
                              option_type: str = 'CALL',
                              dividend_yield: float = 0.0) -> Optional[float]:
        """
        Calculate option price using Black-Scholes
        
        Args:
            spot_price: Current spot price
            strike_price: Strike price
            time_to_expiry_days: Days to expiry
            implied_volatility: IV as decimal
            option_type: 'CALL' or 'PUT'
            dividend_yield: Dividend yield
            
        Returns:
            Option price or None
        """
        try:
            t = time_to_expiry_days / 365.0
            
            if t <= 0:
                # Expired - intrinsic value only
                if option_type == 'CALL':
                    return max(spot_price - strike_price, 0)
                else:
                    return max(strike_price - spot_price, 0)
            
            d1 = self._calculate_d1(spot_price, strike_price, t,
                                   implied_volatility, self.risk_free_rate, dividend_yield)
            d2 = d1 - (implied_volatility * math.sqrt(t))
            
            if option_type == 'CALL':
                price = (spot_price * math.exp(-dividend_yield * t) * norm.cdf(d1) -
                        strike_price * math.exp(-self.risk_free_rate * t) * norm.cdf(d2))
            else:  # PUT
                price = (strike_price * math.exp(-self.risk_free_rate * t) * norm.cdf(-d2) -
                        spot_price * math.exp(-dividend_yield * t) * norm.cdf(-d1))
            
            return max(price, 0)  # Ensure non-negative
            
        except Exception as e:
            logger.error(f"Error calculating option price: {e}")
            return None
    
    def estimate_iv_from_price(self, spot_price: float, strike_price: float,
                              option_price: float, time_to_expiry_days: float,
                              option_type: str = 'CALL') -> Optional[float]:
        """
        Estimate Implied Volatility from option price (Newton-Raphson method)
        
        Args:
            spot_price: Current spot price
            strike_price: Strike price
            option_price: Market option price
            time_to_expiry_days: Days to expiry
            option_type: 'CALL' or 'PUT'
            
        Returns:
            Estimated IV or None
        """
        try:
            iv = 0.25  # Initial guess
            max_iterations = 100
            tolerance = 0.001
            
            for i in range(max_iterations):
                # Calculate price with current IV
                calculated_price = self.calculate_option_price(
                    spot_price, strike_price, time_to_expiry_days, iv, option_type
                )
                
                if calculated_price is None:
                    return None
                
                # Check convergence
                if abs(calculated_price - option_price) < tolerance:
                    return iv
                
                # Calculate vega for Newton-Raphson
                t = time_to_expiry_days / 365.0
                d1 = self._calculate_d1(spot_price, strike_price, t, iv, 
                                       self.risk_free_rate, 0)
                vega = spot_price * norm.pdf(d1) * math.sqrt(t)
                
                if vega < 0.01:  # Avoid division by very small number
                    return None
                
                # Newton-Raphson update
                iv = iv - (calculated_price - option_price) / vega
                
                # Bounds check
                iv = max(0.001, min(5.0, iv))
            
            return iv
            
        except Exception as e:
            logger.error(f"Error estimating IV: {e}")
            return None
    
    def get_delta_impact(self, current_delta: float, spot_change: float) -> float:
        """
        Get expected price change impact from delta
        
        Args:
            current_delta: Current delta value
            spot_change: Change in spot price
            
        Returns:
            Expected option price change
        """
        return current_delta * spot_change
    
    def get_gamma_impact(self, current_gamma: float, spot_change: float) -> float:
        """
        Get gamma impact on price change
        
        Args:
            current_gamma: Current gamma value
            spot_change: Change in spot price
            
        Returns:
            Gamma impact on option price
        """
        return 0.5 * current_gamma * (spot_change ** 2)
    
    def get_theta_impact(self, current_theta: float, days_passed: float = 1) -> float:
        """
        Get theta impact (time decay)
        
        Args:
            current_theta: Current theta value (daily)
            days_passed: Number of days passed
            
        Returns:
            Theta impact on option price
        """
        return current_theta * days_passed
    
    def get_vega_impact(self, current_vega: float, iv_change: float) -> float:
        """
        Get vega impact from IV change
        
        Args:
            current_vega: Current vega value
            iv_change: Change in IV (as decimal, e.g., 0.01 for 1%)
            
        Returns:
            Vega impact on option price
        """
        return current_vega * iv_change
    
    def analyze_greeks_for_strategy(self, greeks: Dict[str, float]) -> Dict[str, str]:
        """
        Analyze Greeks and provide trading insights
        
        Args:
            greeks: Dict with Greeks values
            
        Returns:
            Dict with analysis insights
        """
        analysis = {}
        
        # Delta analysis
        delta = greeks.get('delta', 0)
        if abs(delta) < 0.3:
            analysis['delta'] = '💤 Low directional exposure'
        elif abs(delta) < 0.7:
            analysis['delta'] = '⚡ Moderate directional exposure'
        else:
            analysis['delta'] = '🔥 High directional exposure (ITM-like)'
        
        # Gamma analysis
        gamma = greeks.get('gamma', 0)
        if gamma < 0.001:
            analysis['gamma'] = 'Low gamma (stable delta)'
        elif gamma < 0.005:
            analysis['gamma'] = 'Moderate gamma'
        else:
            analysis['gamma'] = '⚡ High gamma (delta accelerates)'
        
        # Theta analysis
        theta = greeks.get('theta', 0)
        if theta > 0:
            analysis['theta'] = '✅ Positive theta (time decay helps)'
        elif theta > -0.05:
            analysis['theta'] = '⚠️ Slight negative theta'
        else:
            analysis['theta'] = '❌ High negative theta (time decay hurts)'
        
        # Vega analysis
        vega = greeks.get('vega', 0)
        if vega > 0:
            analysis['vega'] = '⬆️ Long volatility (benefits from IV increase)'
        elif vega > -0.1:
            analysis['vega'] = 'Low vega sensitivity'
        else:
            analysis['vega'] = '⬇️ Short volatility (benefits from IV decrease)'
        
        return analysis
    
    # Private helper methods
    
    @staticmethod
    def _calculate_d1(s: float, k: float, t: float, sigma: float, r: float, q: float) -> float:
        """Calculate d1 for Black-Scholes"""
        return (math.log(s / k) + (r - q + 0.5 * sigma ** 2) * t) / (sigma * math.sqrt(t))
    
    @staticmethod
    def _calculate_delta(d1: float, option_type: str = 'CALL') -> float:
        """Calculate delta"""
        if option_type == 'CALL':
            return norm.cdf(d1)
        else:  # PUT
            return norm.cdf(d1) - 1
    
    @staticmethod
    def _calculate_gamma(s: float, t: float, sigma: float, d1: float) -> float:
        """Calculate gamma"""
        return norm.pdf(d1) / (s * sigma * math.sqrt(t))
    
    @staticmethod
    def _calculate_theta(s: float, k: float, t: float, sigma: float, r: float,
                        option_type: str, q: float) -> float:
        """Calculate theta (daily)"""
        d1 = (math.log(s / k) + (r - q + 0.5 * sigma ** 2) * t) / (sigma * math.sqrt(t))
        d2 = d1 - sigma * math.sqrt(t)
        
        if option_type == 'CALL':
            theta = (-s * norm.pdf(d1) * sigma * math.exp(-q * t) / (2 * math.sqrt(t)) -
                    r * k * math.exp(-r * t) * norm.cdf(d2) +
                    q * s * math.exp(-q * t) * norm.cdf(d1))
        else:  # PUT
            theta = (-s * norm.pdf(d1) * sigma * math.exp(-q * t) / (2 * math.sqrt(t)) +
                    r * k * math.exp(-r * t) * norm.cdf(-d2) -
                    q * s * math.exp(-q * t) * norm.cdf(-d1))
        
        return theta / 365  # Convert to daily
    
    @staticmethod
    def _calculate_vega(s: float, t: float, d1: float) -> float:
        """Calculate vega (per 1% change in IV)"""
        return s * norm.pdf(d1) * math.sqrt(t) / 100
    
    @staticmethod
    def _calculate_rho(k: float, t: float, d2: float, option_type: str = 'CALL') -> float:
        """Calculate rho (per 1% change in interest rate)"""
        if option_type == 'CALL':
            return k * t * math.exp(-0.06 * t) * norm.cdf(d2) / 100
        else:  # PUT
            return -k * t * math.exp(-0.06 * t) * norm.cdf(-d2) / 100
    
    @staticmethod
    def _expired_option_greeks(spot_price: float, strike_price: float,
                              option_type: str) -> Dict[str, float]:
        """Return Greeks for expired option"""
        if option_type == 'CALL':
            delta = 1.0 if spot_price > strike_price else 0.0
        else:
            delta = -1.0 if spot_price < strike_price else 0.0
        
        return {
            'delta': delta,
            'gamma': 0.0,
            'theta': 0.0,
            'vega': 0.0,
            'rho': 0.0,
        }


# Global instance
greeks_calculator = GreeksCalculator()


if __name__ == "__main__":
    calc = GreeksCalculator()
    
    # Example: Calculate Greeks for ATM CALL option
    greeks = calc.calculate_all_greeks(
        spot_price=3500,
        strike_price=3500,
        time_to_expiry_days=7,
        implied_volatility=0.25,
        option_type='CALL'
    )
    
    if greeks:
        print(f"Greeks for ATM CALL:")
        for greek, value in greeks.items():
            if greek not in ['spot_price', 'strike_price', 'time_to_expiry']:
                print(f"  {greek}: {value:.6f}")
