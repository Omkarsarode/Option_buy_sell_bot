"""
Technical analysis module
Provides technical indicators and trend analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from utils.logger import logger
from utils.exceptions import TechnicalAnalysisException
from utils.constants import Trend, SignalStrength
from config import config


class TechnicalAnalyzer:
    """Performs technical analysis on price data"""
    
    def __init__(self):
        """Initialize technical analyzer"""
        self.rsi_period = config.RSI_PERIOD
        self.macd_fast = config.MACD_FAST
        self.macd_slow = config.MACD_SLOW
        self.macd_signal = config.MACD_SIGNAL
        self.bb_period = config.BB_PERIOD
        self.bb_std_dev = config.BB_STD_DEV
    
    def analyze_all_indicators(self, df: pd.DataFrame) -> Optional[Dict]:
        """
        Analyze all technical indicators
        
        Args:
            df: DataFrame with OHLC data and 'Close' column
            
        Returns:
            Dict with all indicator values
        """
        try:
            if df is None or df.empty:
                raise TechnicalAnalysisException("Empty dataframe provided")
            
            if 'Close' not in df.columns:
                raise TechnicalAnalysisException("'Close' column not found in dataframe")
            
            logger.info("Analyzing technical indicators")
            
            analysis = {
                'rsi': self.calculate_rsi(df),
                'macd': self.calculate_macd(df),
                'bollinger_bands': self.calculate_bollinger_bands(df),
                'moving_averages': self.calculate_moving_averages(df),
                'trend': self.identify_trend(df),
                'support_resistance': self.find_support_resistance(df),
                'volume': self.analyze_volume(df) if 'Volume' in df.columns else None,
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in technical analysis: {e}")
            raise TechnicalAnalysisException(f"Technical analysis failed: {str(e)}")
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = None) -> Dict[str, float]:
        """
        Calculate Relative Strength Index (RSI)
        
        Args:
            df: DataFrame with Close prices
            period: RSI period (default: config.RSI_PERIOD)
            
        Returns:
            Dict with RSI value and signals
        """
        try:
            if period is None:
                period = self.rsi_period
            
            close = df['Close']
            delta = close.diff()
            
            # Separate gains and losses
            gains = delta.where(delta > 0, 0)
            losses = -delta.where(delta < 0, 0)
            
            # Calculate averages
            avg_gain = gains.rolling(window=period).mean()
            avg_loss = losses.rolling(window=period).mean()
            
            # Calculate RS and RSI
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            
            current_rsi = rsi.iloc[-1]
            
            # Determine signal
            if current_rsi > config.RSI_OVERBOUGHT:
                signal = 'OVERBOUGHT'
            elif current_rsi < config.RSI_OVERSOLD:
                signal = 'OVERSOLD'
            else:
                signal = 'NEUTRAL'
            
            return {
                'value': float(current_rsi),
                'signal': signal,
                'overbought': config.RSI_OVERBOUGHT,
                'oversold': config.RSI_OVERSOLD,
                'series': rsi.tail(period).tolist()
            }
            
        except Exception as e:
            logger.error(f"Error calculating RSI: {e}")
            return {'value': None, 'signal': 'ERROR'}
    
    def calculate_macd(self, df: pd.DataFrame) -> Dict:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        Args:
            df: DataFrame with Close prices
            
        Returns:
            Dict with MACD values and signals
        """
        try:
            close = df['Close']
            
            # Calculate EMAs
            ema_fast = close.ewm(span=self.macd_fast, adjust=False).mean()
            ema_slow = close.ewm(span=self.macd_slow, adjust=False).mean()
            
            # MACD line
            macd_line = ema_fast - ema_slow
            
            # Signal line
            signal_line = macd_line.ewm(span=self.macd_signal, adjust=False).mean()
            
            # Histogram
            histogram = macd_line - signal_line
            
            current_macd = macd_line.iloc[-1]
            current_signal = signal_line.iloc[-1]
            current_histogram = histogram.iloc[-1]
            
            # Determine signal
            if current_histogram > 0 and histogram.iloc[-2] <= 0:
                signal = 'BULLISH_CROSS'
            elif current_histogram < 0 and histogram.iloc[-2] >= 0:
                signal = 'BEARISH_CROSS'
            elif current_histogram > 0:
                signal = 'BULLISH'
            else:
                signal = 'BEARISH'
            
            return {
                'macd': float(current_macd),
                'signal': float(current_signal),
                'histogram': float(current_histogram),
                'interpretation': signal,
            }
            
        except Exception as e:
            logger.error(f"Error calculating MACD: {e}")
            return {'macd': None, 'signal': 'ERROR'}
    
    def calculate_bollinger_bands(self, df: pd.DataFrame, period: int = None,
                                  std_dev: float = None) -> Dict:
        """
        Calculate Bollinger Bands
        
        Args:
            df: DataFrame with Close prices
            period: BB period (default: config.BB_PERIOD)
            std_dev: Number of standard deviations
            
        Returns:
            Dict with Bollinger Bands values
        """
        try:
            if period is None:
                period = self.bb_period
            if std_dev is None:
                std_dev = self.bb_std_dev
            
            close = df['Close']
            
            # Calculate SMA and standard deviation
            sma = close.rolling(window=period).mean()
            std = close.rolling(window=period).std()
            
            # Calculate bands
            upper_band = sma + (std_dev * std)
            middle_band = sma
            lower_band = sma - (std_dev * std)
            
            current_price = close.iloc[-1]
            current_upper = upper_band.iloc[-1]
            current_middle = middle_band.iloc[-1]
            current_lower = lower_band.iloc[-1]
            
            # Determine position
            if current_price >= current_upper:
                position = 'AT_UPPER_BAND'
            elif current_price <= current_lower:
                position = 'AT_LOWER_BAND'
            elif current_price > current_middle:
                position = 'ABOVE_MIDDLE'
            else:
                position = 'BELOW_MIDDLE'
            
            # Calculate bandwidth
            bandwidth = (current_upper - current_lower) / current_middle * 100
            
            return {
                'upper_band': float(current_upper),
                'middle_band': float(current_middle),
                'lower_band': float(current_lower),
                'position': position,
                'bandwidth': float(bandwidth),
                'price': float(current_price),
            }
            
        except Exception as e:
            logger.error(f"Error calculating Bollinger Bands: {e}")
            return {'upper': None, 'middle': None, 'lower': None}
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate Moving Averages
        
        Args:
            df: DataFrame with Close prices
            
        Returns:
            Dict with MA values
        """
        try:
            close = df['Close']
            mas = {}
            
            for period in config.MA_PERIODS:
                if len(df) >= period:
                    ma = close.ewm(span=period, adjust=False).mean()
                    mas[f'ema_{period}'] = float(ma.iloc[-1])
            
            current_price = close.iloc[-1]
            
            # Determine trend based on MA
            if mas:
                mas['price'] = float(current_price)
                
                # Golden cross / Death cross logic
                if len(mas) >= 3:
                    short_ma = mas.get('ema_20', current_price)
                    medium_ma = mas.get('ema_50', current_price)
                    long_ma = mas.get('ema_200', current_price)
                    
                    if short_ma > medium_ma > long_ma:
                        mas['signal'] = 'STRONG_UPTREND'
                    elif short_ma < medium_ma < long_ma:
                        mas['signal'] = 'STRONG_DOWNTREND'
                    else:
                        mas['signal'] = 'NEUTRAL'
            
            return mas
            
        except Exception as e:
            logger.error(f"Error calculating MA: {e}")
            return {}
    
    def identify_trend(self, df: pd.DataFrame, period: int = 20) -> Dict:
        """
        Identify market trend
        
        Args:
            df: DataFrame with price data
            period: Period for trend identification
            
        Returns:
            Dict with trend information
        """
        try:
            if len(df) < period:
                return {'trend': Trend.SIDEWAYS, 'strength': 0}
            
            close = df['Close'].tail(period)
            
            # Calculate trend using linear regression
            x = np.arange(len(close))
            y = close.values
            
            # Simple trend detection
            higher_highs = (df['High'].tail(period).iloc[-1] > 
                           df['High'].tail(period).iloc[0])
            higher_lows = (df['Low'].tail(period).iloc[-1] > 
                          df['Low'].tail(period).iloc[0])
            
            lower_highs = (df['High'].tail(period).iloc[-1] < 
                          df['High'].tail(period).iloc[0])
            lower_lows = (df['Low'].tail(period).iloc[-1] < 
                         df['Low'].tail(period).iloc[0])
            
            if higher_highs and higher_lows:
                trend = Trend.UPTREND
                strength = 'STRONG'
            elif lower_highs and lower_lows:
                trend = Trend.DOWNTREND
                strength = 'STRONG'
            else:
                trend = Trend.SIDEWAYS
                strength = 'WEAK'
            
            return {
                'trend': trend.value,
                'strength': strength,
                'direction': 'UP' if trend == Trend.UPTREND else 
                            'DOWN' if trend == Trend.DOWNTREND else 'SIDEWAYS'
            }
            
        except Exception as e:
            logger.error(f"Error identifying trend: {e}")
            return {'trend': Trend.SIDEWAYS.value, 'strength': 'UNKNOWN'}
    
    def find_support_resistance(self, df: pd.DataFrame, 
                               lookback: int = 20) -> Dict[str, float]:
        """
        Find support and resistance levels
        
        Args:
            df: DataFrame with price data
            lookback: Lookback period
            
        Returns:
            Dict with support and resistance levels
        """
        try:
            if len(df) < lookback:
                lookback = len(df)
            
            recent_data = df.tail(lookback)
            
            # Simple support/resistance: recent highs/lows
            resistance = recent_data['High'].max()
            support = recent_data['Low'].min()
            
            # Pivot points
            pivot = (recent_data['High'].iloc[-1] + 
                    recent_data['Low'].iloc[-1] + 
                    recent_data['Close'].iloc[-1]) / 3
            
            current_price = df['Close'].iloc[-1]
            
            return {
                'resistance': float(resistance),
                'support': float(support),
                'pivot': float(pivot),
                'current_price': float(current_price),
                'distance_to_resistance': float(resistance - current_price),
                'distance_to_support': float(current_price - support),
            }
            
        except Exception as e:
            logger.error(f"Error finding support/resistance: {e}")
            return {}
    
    def analyze_volume(self, df: pd.DataFrame) -> Dict:
        """
        Analyze volume data
        
        Args:
            df: DataFrame with volume data
            
        Returns:
            Dict with volume analysis
        """
        try:
            if 'Volume' not in df.columns:
                return None
            
            volume = df['Volume']
            current_volume = volume.iloc[-1]
            avg_volume = volume.tail(20).mean()
            
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
            
            if volume_ratio > 1.5:
                signal = 'HIGH_VOLUME'
            elif volume_ratio < 0.7:
                signal = 'LOW_VOLUME'
            else:
                signal = 'NORMAL_VOLUME'
            
            return {
                'current': int(current_volume),
                'average': float(avg_volume),
                'ratio': float(volume_ratio),
                'signal': signal,
            }
            
        except Exception as e:
            logger.error(f"Error analyzing volume: {e}")
            return None
    
    def get_trading_signal(self, analysis: Dict) -> Dict:
        """
        Generate trading signal based on all indicators
        
        Args:
            analysis: Dict with all technical analysis
            
        Returns:
            Dict with trading signal
        """
        try:
            score = 0  # Bull=+, Bear=-
            
            # RSI scoring
            rsi = analysis.get('rsi', {})
            if rsi.get('signal') == 'OVERSOLD':
                score += 1
            elif rsi.get('signal') == 'OVERBOUGHT':
                score -= 1
            
            # MACD scoring
            macd = analysis.get('macd', {})
            if 'BULLISH' in macd.get('interpretation', ''):
                score += 1
            elif 'BEARISH' in macd.get('interpretation', ''):
                score -= 1
            
            # Trend scoring
            trend = analysis.get('trend', {})
            if trend.get('trend') == Trend.UPTREND.value:
                score += 1
            elif trend.get('trend') == Trend.DOWNTREND.value:
                score -= 1
            
            # Bollinger Bands scoring
            bb = analysis.get('bollinger_bands', {})
            if bb.get('position') == 'AT_LOWER_BAND':
                score += 1
            elif bb.get('position') == 'AT_UPPER_BAND':
                score -= 1
            
            # Determine signal
            if score >= 2:
                signal = 'STRONG_BUY'
                strength = SignalStrength.VERY_STRONG
            elif score >= 1:
                signal = 'BUY'
                strength = SignalStrength.STRONG
            elif score <= -2:
                signal = 'STRONG_SELL'
                strength = SignalStrength.VERY_STRONG
            elif score <= -1:
                signal = 'SELL'
                strength = SignalStrength.STRONG
            else:
                signal = 'NEUTRAL'
                strength = SignalStrength.MODERATE
            
            return {
                'signal': signal,
                'strength': strength.value,
                'score': score,
                'analysis': analysis
            }
            
        except Exception as e:
            logger.error(f"Error generating signal: {e}")
            return {'signal': 'ERROR', 'strength': 'UNKNOWN'}


# Global instance
technical_analyzer = TechnicalAnalyzer()


if __name__ == "__main__":
    import yfinance as yf
    
    # Example: Analyze TCS
    ticker = yf.Ticker("TCS.NS")
    df = ticker.history(period="3mo")
    
    analyzer = TechnicalAnalyzer()
    analysis = analyzer.analyze_all_indicators(df)
    
    if analysis:
        print("Technical Analysis:")
        print(f"RSI: {analysis['rsi']['value']:.2f}")
        print(f"Trend: {analysis['trend']['trend']}")
