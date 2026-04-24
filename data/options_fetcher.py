"""
Options chain data fetching module
Fetches real-time options chain data and processes it
"""

import pandas as pd
import yfinance as yf
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import time
from utils.logger import logger
from utils.exceptions import OptionChainException, DataFetchException
from utils.helpers import retry_on_exception, get_expiry_date
from config import config


class OptionsChainFetcher:
    """Handles fetching and processing options chain data"""
    
    def __init__(self):
        """Initialize options chain fetcher"""
        self.cache = {}
        self.cache_duration = config.OPTION_CHAIN_REFRESH
    
    @retry_on_exception(max_retries=3, delay=2)
    def get_options_chain(self, symbol: str, expiry_date: Optional[str] = None) -> Optional[pd.DataFrame]:
        """
        Get options chain for a stock/index
        
        Args:
            symbol: Stock symbol (e.g., 'NIFTY50-I', 'SBIN.NS')
            expiry_date: Expiry date in YYYY-MM-DD format (optional, uses next expiry if not provided)
            
        Returns:
            DataFrame with options chain data
        """
        try:
            # For Indian options, use broker APIs or alternate sources
            # Since yfinance has limited options data for Indian market,
            # we'll implement a fallback mechanism
            
            logger.info(f"Fetching options chain for {symbol}")
            
            # This is a placeholder - actual implementation would use broker APIs
            # For now, we'll create a mock structure
            
            # Try to get from yfinance first (for US stocks)
            try:
                ticker = yf.Ticker(symbol)
                if expiry_date is None:
                    expirations = ticker.options
                    if not expirations:
                        raise OptionChainException(f"No option expirations for {symbol}")
                    expiry_date = expirations[0]
                
                opt_chain = ticker.option_chain(expiry_date)
                calls = opt_chain.calls
                puts = opt_chain.puts
                
                # Combine and add indicators
                calls['OptionType'] = 'CALL'
                puts['OptionType'] = 'PUT'
                
                chain_data = pd.concat([calls, puts], ignore_index=True)
                logger.debug(f"Got {len(chain_data)} contracts for {symbol}")
                
                return chain_data
                
            except Exception as yf_error:
                logger.warning(f"yfinance failed for {symbol}: {yf_error}")
                # Fall back to broker API or database
                return self._get_from_broker_api(symbol, expiry_date)
        
        except Exception as e:
            logger.error(f"Error fetching options chain for {symbol}: {e}")
            raise OptionChainException(f"Failed to fetch options chain: {str(e)}")
    
    def get_atm_strikes(self, symbol: str, spot_price: float, 
                        num_strikes: int = 5) -> List[float]:
        """
        Get ATM (At The Money) strike prices
        
        Args:
            symbol: Stock symbol
            spot_price: Current spot price
            num_strikes: Number of strikes around ATM to return
            
        Returns:
            List of ATM strike prices
        """
        try:
            # For Indian market, strikes are usually in increments of 50-100
            chain = self.get_options_chain(symbol)
            
            if chain is None or chain.empty:
                # Generate strikes based on price
                return self._generate_strikes(spot_price, num_strikes)
            
            # Get unique strikes
            strikes = sorted(chain['strike'].unique())
            
            # Find closest strike to spot price
            atm_idx = min(range(len(strikes)), key=lambda i: abs(strikes[i] - spot_price))
            
            # Return strikes around ATM
            start_idx = max(0, atm_idx - num_strikes // 2)
            end_idx = min(len(strikes), start_idx + num_strikes)
            
            return strikes[start_idx:end_idx]
            
        except Exception as e:
            logger.error(f"Error getting ATM strikes: {e}")
            return self._generate_strikes(spot_price, num_strikes)
    
    def filter_liquid_options(self, chain: pd.DataFrame, 
                             min_volume: int = None,
                             min_oi: int = None) -> pd.DataFrame:
        """
        Filter options chain for liquid contracts
        
        Args:
            chain: Options chain DataFrame
            min_volume: Minimum volume threshold
            min_oi: Minimum open interest threshold
            
        Returns:
            Filtered DataFrame
        """
        if min_volume is None:
            min_volume = config.MIN_VOLUME_THRESHOLD
        if min_oi is None:
            min_oi = config.MIN_OPEN_INTEREST
        
        try:
            # Filter by volume and OI
            filtered = chain[
                (chain['volume'] >= min_volume) & 
                (chain['openInterest'] >= min_oi)
            ].copy()
            
            logger.debug(f"Filtered {len(chain)} contracts to {len(filtered)} liquid contracts")
            
            return filtered
            
        except Exception as e:
            logger.error(f"Error filtering options: {e}")
            return chain
    
    def get_option_prices(self, symbol: str, strike: float, 
                         option_type: str = 'CALL') -> Optional[Dict[str, Any]]:
        """
        Get specific option contract price
        
        Args:
            symbol: Stock symbol
            strike: Strike price
            option_type: 'CALL' or 'PUT'
            
        Returns:
            Dict with option pricing data
        """
        try:
            chain = self.get_options_chain(symbol)
            
            if chain is None or chain.empty:
                raise OptionChainException(f"No chain data for {symbol}")
            
            # Filter for specific strike and option type
            option = chain[
                (chain['strike'] == strike) &
                (chain['OptionType'] == option_type)
            ]
            
            if option.empty:
                raise OptionChainException(f"No {option_type} at strike {strike}")
            
            option = option.iloc[0]
            
            price_data = {
                'symbol': symbol,
                'strike': strike,
                'option_type': option_type,
                'ltp': option.get('lastPrice', option.get('impliedVolatility')),
                'bid': option.get('bid', 0),
                'ask': option.get('ask', 0),
                'bid_qty': option.get('bidSize', 0),
                'ask_qty': option.get('askSize', 0),
                'volume': option.get('volume', 0),
                'open_interest': option.get('openInterest', 0),
                'iv': option.get('impliedVolatility', 0),
                'timestamp': datetime.now()
            }
            
            return price_data
            
        except Exception as e:
            logger.error(f"Error getting option price: {e}")
            return None
    
    def _generate_strikes(self, spot_price: float, num_strikes: int) -> List[float]:
        """Generate strike prices around spot price"""
        # For Indian market, determine increment based on price
        if spot_price < 1000:
            increment = 10
        elif spot_price < 10000:
            increment = 50
        elif spot_price < 100000:
            increment = 100
        else:
            increment = 500
        
        # Find nearest strike below and above
        base_strike = (spot_price // increment) * increment
        
        strikes = []
        for i in range(-num_strikes // 2, num_strikes // 2 + 1):
            strikes.append(base_strike + (i * increment))
        
        return [s for s in strikes if s > 0]
    
    def _get_from_broker_api(self, symbol: str, expiry_date: str) -> Optional[pd.DataFrame]:
        """
        Get options data from broker API (fallback)
        This is a placeholder - implement with your broker's API
        """
        try:
            logger.info(f"Fetching from broker API for {symbol}")
            
            # Placeholder implementation
            # Replace with actual broker API call (e.g., Zerodha, Shoonya, etc.)
            
            # Example structure:
            # chain_data = broker.get_option_chain(symbol, expiry_date)
            
            logger.warning(f"Broker API not configured for {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Broker API error: {e}")
            return None
    
    def get_bid_ask_spread(self, symbol: str, strike: float, 
                          option_type: str) -> Optional[Dict[str, Any]]:
        """
        Get bid-ask spread for an option
        
        Args:
            symbol: Stock symbol
            strike: Strike price
            option_type: 'CALL' or 'PUT'
            
        Returns:
            Dict with spread information
        """
        try:
            option_data = self.get_option_prices(symbol, strike, option_type)
            
            if not option_data:
                return None
            
            bid = option_data.get('bid', 0)
            ask = option_data.get('ask', 0)
            ltp = option_data.get('ltp', (bid + ask) / 2 if bid and ask else 0)
            
            spread = ask - bid if bid and ask else 0
            spread_percent = (spread / ltp * 100) if ltp > 0 else 0
            
            return {
                'symbol': symbol,
                'strike': strike,
                'option_type': option_type,
                'bid': bid,
                'ask': ask,
                'ltp': ltp,
                'spread': spread,
                'spread_percent': spread_percent,
                'mid_price': (bid + ask) / 2 if bid and ask else ltp
            }
            
        except Exception as e:
            logger.error(f"Error getting spread: {e}")
            return None
    
    def is_liquid_contract(self, volume: int, open_interest: int) -> bool:
        """
        Check if contract is liquid
        
        Args:
            volume: Contract volume
            open_interest: Open interest
            
        Returns:
            bool: True if liquid
        """
        return (volume >= config.MIN_VOLUME_THRESHOLD and 
                open_interest >= config.MIN_OPEN_INTEREST)


# Global instance
options_fetcher = OptionsChainFetcher()


if __name__ == "__main__":
    fetcher = OptionsChainFetcher()
    
    try:
        # Test ATM strikes
        strikes = fetcher.get_atm_strikes("TCS.NS", 3500.0, num_strikes=5)
        print(f"ATM Strikes: {strikes}")
    except Exception as e:
        print(f"Error: {e}")
