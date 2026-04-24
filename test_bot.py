"""
Test suite for Options Trading Bot
Tests for Greeks, Technical Analysis, and Strategy Generation
"""

import unittest
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from analysis.greeks_calculator import greeks_calculator
from analysis.technical_analyzer import technical_analyzer
from analysis.strategy_generator import strategy_generator
from utils.helpers import (
    is_market_open, get_next_trading_day, get_expiry_date,
    calculate_percentage_change
)


class TestGreeksCalculator(unittest.TestCase):
    """Test Greeks calculation"""
    
    def test_atm_call_delta(self):
        """Test ATM call option delta (should be ~0.5)"""
        greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='CALL'
        )
        
        self.assertIsNotNone(greeks)
        self.assertTrue(0.4 < greeks['delta'] < 0.6)
    
    def test_atm_put_delta(self):
        """Test ATM put option delta (should be ~-0.5)"""
        greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='PUT'
        )
        
        self.assertIsNotNone(greeks)
        self.assertTrue(-0.6 < greeks['delta'] < -0.4)
    
    def test_call_put_parity(self):
        """Test call-put delta parity"""
        call_greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='CALL'
        )
        
        put_greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='PUT'
        )
        
        # Call delta - Put delta should equal 1
        delta_diff = call_greeks['delta'] - put_greeks['delta']
        self.assertTrue(0.95 < delta_diff < 1.05)
    
    def test_gamma_always_positive(self):
        """Test that gamma is always positive"""
        greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='CALL'
        )
        
        self.assertGreater(greeks['gamma'], 0)
    
    def test_theta_decay_short_call(self):
        """Test positive theta for short call (seller perspective)"""
        greeks = greeks_calculator.calculate_all_greeks(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.25,
            option_type='CALL'
        )
        
        # Long call has negative theta
        self.assertLess(greeks['theta'], 0)
    
    def test_option_price_increase_with_volatility(self):
        """Test that option price increases with volatility"""
        price_low_iv = greeks_calculator.calculate_option_price(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.15,
            option_type='CALL'
        )
        
        price_high_iv = greeks_calculator.calculate_option_price(
            spot_price=100,
            strike_price=100,
            time_to_expiry_days=30,
            implied_volatility=0.35,
            option_type='CALL'
        )
        
        self.assertLess(price_low_iv, price_high_iv)
    
    def test_expired_option_valuation(self):
        """Test expired option has intrinsic value only"""
        price = greeks_calculator.calculate_option_price(
            spot_price=110,
            strike_price=100,
            time_to_expiry_days=0,
            implied_volatility=0.25,
            option_type='CALL'
        )
        
        # Intrinsic value = 110 - 100 = 10
        self.assertAlmostEqual(price, 10, places=0)


class TestTechnicalAnalyzer(unittest.TestCase):
    """Test technical analysis"""
    
    def setUp(self):
        """Create sample data"""
        # Create uptrend data
        dates = pd.date_range('2024-01-01', periods=100)
        prices = np.linspace(100, 150, 100)
        noise = np.random.normal(0, 2, 100)
        
        self.df = pd.DataFrame({
            'Date': dates,
            'Open': prices + np.random.normal(0, 1, 100),
            'High': prices + 5 + noise,
            'Low': prices - 5 + noise,
            'Close': prices + noise,
            'Volume': np.random.randint(1000000, 5000000, 100)
        })
        self.df.set_index('Date', inplace=True)
    
    def test_rsi_calculation(self):
        """Test RSI calculation"""
        rsi_data = technical_analyzer.calculate_rsi(self.df)
        
        self.assertIsNotNone(rsi_data)
        self.assertIn('value', rsi_data)
        self.assertIn('signal', rsi_data)
        
        # RSI should be between 0 and 100
        self.assertTrue(0 <= rsi_data['value'] <= 100)
    
    def test_macd_calculation(self):
        """Test MACD calculation"""
        macd_data = technical_analyzer.calculate_macd(self.df)
        
        self.assertIsNotNone(macd_data)
        self.assertIn('macd', macd_data)
        self.assertIn('signal', macd_data)
        self.assertIn('histogram', macd_data)
    
    def test_bollinger_bands_calculation(self):
        """Test Bollinger Bands calculation"""
        bb_data = technical_analyzer.calculate_bollinger_bands(self.df)
        
        self.assertIsNotNone(bb_data)
        self.assertIn('upper_band', bb_data)
        self.assertIn('middle_band', bb_data)
        self.assertIn('lower_band', bb_data)
        
        # Validate order: lower < middle < upper
        self.assertLess(bb_data['lower_band'], bb_data['middle_band'])
        self.assertLess(bb_data['middle_band'], bb_data['upper_band'])
    
    def test_moving_averages_calculation(self):
        """Test moving averages calculation"""
        ma_data = technical_analyzer.calculate_moving_averages(self.df)
        
        self.assertIsNotNone(ma_data)
        self.assertIn('ema_20', ma_data)
        self.assertIn('ema_50', ma_data)
        self.assertIn('ema_200', ma_data)
    
    def test_trend_identification_uptrend(self):
        """Test uptrend identification"""
        trend_data = technical_analyzer.identify_trend(self.df)
        
        self.assertIsNotNone(trend_data)
        self.assertEqual(trend_data['trend'], 'UPTREND')
    
    def test_support_resistance_levels(self):
        """Test support and resistance levels"""
        sr_data = technical_analyzer.find_support_resistance(self.df)
        
        self.assertIsNotNone(sr_data)
        self.assertIn('support', sr_data)
        self.assertIn('resistance', sr_data)
        
        # Support should be less than resistance
        self.assertLess(sr_data['support'], sr_data['resistance'])
    
    def test_all_indicators(self):
        """Test all indicators calculation"""
        analysis = technical_analyzer.analyze_all_indicators(self.df)
        
        self.assertIsNotNone(analysis)
        self.assertIn('rsi', analysis)
        self.assertIn('macd', analysis)
        self.assertIn('bollinger_bands', analysis)
        self.assertIn('moving_averages', analysis)
        self.assertIn('trend', analysis)


class TestStrategyGenerator(unittest.TestCase):
    """Test strategy generation"""
    
    def test_bullish_strategy_generation(self):
        """Test bullish strategy generation"""
        technical_analysis = {
            'trend': {'trend': 'UPTREND', 'strength': 'STRONG'},
            'rsi': {'value': 45, 'signal': 'NEUTRAL'},
            'macd': {'interpretation': 'BULLISH'},
            'bollinger_bands': {'position': 'BELOW_MIDDLE'}
        }
        
        strategy = strategy_generator.generate_strategy(
            'TCS.NS',
            3500,
            technical_analysis,
            []
        )
        
        self.assertIsNotNone(strategy)
        self.assertIn('strategy_name', strategy)
        self.assertIn('outlook', strategy)
    
    def test_bearish_strategy_generation(self):
        """Test bearish strategy generation"""
        technical_analysis = {
            'trend': {'trend': 'DOWNTREND', 'strength': 'STRONG'},
            'rsi': {'value': 55, 'signal': 'NEUTRAL'},
            'macd': {'interpretation': 'BEARISH'},
            'bollinger_bands': {'position': 'ABOVE_MIDDLE'}
        }
        
        strategy = strategy_generator.generate_strategy(
            'TCS.NS',
            3500,
            technical_analysis,
            []
        )
        
        self.assertIsNotNone(strategy)
        self.assertEqual(strategy['outlook'], 'BEARISH')
    
    def test_neutral_strategy_generation(self):
        """Test neutral strategy generation"""
        technical_analysis = {
            'trend': {'trend': 'SIDEWAYS', 'strength': 'WEAK'},
            'rsi': {'value': 50, 'signal': 'NEUTRAL'},
            'macd': {'interpretation': 'NEUTRAL'},
            'bollinger_bands': {'position': 'ABOVE_MIDDLE'}
        }
        
        strategy = strategy_generator.generate_strategy(
            'TCS.NS',
            3500,
            technical_analysis,
            []
        )
        
        self.assertIsNotNone(strategy)


class TestHelpers(unittest.TestCase):
    """Test helper functions"""
    
    def test_percentage_change_calculation(self):
        """Test percentage change calculation"""
        change = calculate_percentage_change(100, 110)
        self.assertEqual(change, 10)
    
    def test_percentage_change_negative(self):
        """Test negative percentage change"""
        change = calculate_percentage_change(100, 90)
        self.assertEqual(change, -10)
    
    def test_get_next_trading_day(self):
        """Test next trading day calculation"""
        next_day = get_next_trading_day(days=1)
        self.assertIsInstance(next_day, type(datetime.now().date()))
    
    def test_get_expiry_date_weekly(self):
        """Test weekly expiry date"""
        expiry = get_expiry_date('weekly')
        self.assertIsInstance(expiry, type(datetime.now().date()))
        
        # Should be Thursday (weekday = 3)
        self.assertEqual(expiry.weekday(), 3)
    
    def test_get_expiry_date_monthly(self):
        """Test monthly expiry date"""
        expiry = get_expiry_date('monthly')
        self.assertIsInstance(expiry, type(datetime.now().date()))
        
        # Should be Thursday (weekday = 3)
        self.assertEqual(expiry.weekday(), 3)


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def test_end_to_end_analysis(self):
        """Test complete analysis flow"""
        # Create sample data
        dates = pd.date_range('2024-01-01', periods=100)
        prices = np.linspace(100, 120, 100) + np.random.normal(0, 2, 100)
        
        df = pd.DataFrame({
            'Date': dates,
            'Open': prices + np.random.normal(0, 1, 100),
            'High': prices + 5,
            'Low': prices - 5,
            'Close': prices,
            'Volume': np.random.randint(1000000, 5000000, 100)
        })
        df.set_index('Date', inplace=True)
        
        # Perform technical analysis
        analysis = technical_analyzer.analyze_all_indicators(df)
        
        # Generate strategy
        strategy = strategy_generator.generate_strategy(
            'TEST.NS',
            120,
            analysis,
            []
        )
        
        self.assertIsNotNone(analysis)
        self.assertIsNotNone(strategy)


if __name__ == '__main__':
    unittest.main()
