"""
Stock and Index price fetching module
Fetches real-time and historical price data from multiple sources
"""

import yfinance as yf
import pandas as pd
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import time
from utils.logger import logger
from utils.exceptions import DataFetchException
from utils.helpers import retry_on_exception, is_market_open, validate_price
from config import config


class PriceFetcher:
    """Handles fetching stock and index prices"""
    
    def __init__(self):
        """Initialize price fetcher"""
        self.cache = {}
        self.cache_duration = config.CACHE_DURATION
    
    @retry_on_exception(max_retries=3, delay=2)
    def get_stock_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get current stock price
        
        Args:
            symbol: Stock symbol (e.g., 'TCS.NS')
            
        Returns:
            Dict with price data or None
        """
        try:
            # Check cache
            if self._is_cached(symbol):
                return self.cache[symbol]['data']
            
            logger.info(f"Fetching price for {symbol}")
            
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1d")
            info = ticker.info
            
            if hist.empty:
                raise DataFetchException(f"No data available for {symbol}")
            
            current_price = hist['Close'].iloc[-1]
            
            # Validate price
            if not validate_price(current_price):
                raise DataFetchException(f"Invalid price for {symbol}: {current_price}")
            
            price_data = {
                'symbol': symbol,
                'price': float(current_price),
                'open': float(hist['Open'].iloc[-1]) if 'Open' in hist else None,
                'high': float(hist['High'].iloc[-1]) if 'High' in hist else None,
                'low': float(hist['Low'].iloc[-1]) if 'Low' in hist else None,
                'volume': int(hist['Volume'].iloc[-1]) if 'Volume' in hist else 0,
                'timestamp': datetime.now(),
                'currency': info.get('currency', 'INR'),
                'market_cap': info.get('marketCap'),
                'pe_ratio': info.get('trailingPE'),
            }
            
            # Cache the result
            if config.USE_CACHE:
                self.cache[symbol] = {
                    'data': price_data,
                    'timestamp': time.time()
                }
            
            logger.debug(f"Successfully fetched {symbol}: ₹{current_price}")
            return price_data
            
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            raise DataFetchException(f"Failed to fetch price for {symbol}: {str(e)}")
    
    @retry_on_exception(max_retries=3, delay=2)
    def get_historical_data(self, symbol: str, period: str = "1y", 
                           interval: str = "1d") -> Optional[pd.DataFrame]:
        """
        Get historical price data
        
        Args:
            symbol: Stock symbol
            period: Period for data ('1mo', '3mo', '6mo', '1y', '2y', '5y')
            interval: Interval ('1m', '5m', '15m', '30m', '60m', '1d', '1wk', '1mo')
            
        Returns:
            DataFrame with historical data
        """
        try:
            logger.info(f"Fetching historical data for {symbol} ({period}, {interval})")
            
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)
            
            if hist.empty:
                raise DataFetchException(f"No historical data for {symbol}")
            
            logger.debug(f"Got {len(hist)} bars for {symbol}")
            return hist
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            raise DataFetchException(f"Failed to fetch historical data: {str(e)}")
    
    def get_multiple_prices(self, symbols: list) -> Dict[str, Dict[str, Any]]:
        """
        Get prices for multiple symbols
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Dict with symbol -> price data mapping
        """
        prices = {}
        
        for symbol in symbols:
            try:
                price_data = self.get_stock_price(symbol)
                if price_data:
                    prices[symbol] = price_data
            except Exception as e:
                logger.warning(f"Failed to fetch {symbol}: {e}")
                continue
        
        return prices
    
    def get_index_price(self, index_symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get index price (NIFTY50, BANKNIFTY, SENSEX, etc.)
        
        Args:
            index_symbol: Index symbol (e.g., '^NSEI' for NIFTY50)
            
        Returns:
            Dict with index price data
        """
        try:
            # Check cache
            if self._is_cached(index_symbol):
                return self.cache[index_symbol]['data']
            
            logger.info(f"Fetching index price for {index_symbol}")
            
            ticker = yf.Ticker(index_symbol)
            hist = ticker.history(period="1d")
            
            if hist.empty:
                raise DataFetchException(f"No data for index {index_symbol}")
            
            current_price = hist['Close'].iloc[-1]
            
            index_data = {
                'symbol': index_symbol,
                'price': float(current_price),
                'open': float(hist['Open'].iloc[-1]),
                'high': float(hist['High'].iloc[-1]),
                'low': float(hist['Low'].iloc[-1]),
                'volume': int(hist['Volume'].iloc[-1]),
                'timestamp': datetime.now(),
            }
            
            # Cache the result
            if config.USE_CACHE:
                self.cache[index_symbol] = {
                    'data': index_data,
                    'timestamp': time.time()
                }
            
            return index_data
            
        except Exception as e:
            logger.error(f"Error fetching index {index_symbol}: {e}")
            raise DataFetchException(f"Failed to fetch index: {str(e)}")
    
    def get_price_change(self, symbol: str) -> Optional[Dict[str, float]]:
        """
        Get price change for the day
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dict with change amount and percentage
        """
        try:
            price_data = self.get_stock_price(symbol)
            
            if not price_data or price_data['open'] is None:
                return None
            
            change = price_data['price'] - price_data['open']
            change_percent = (change / price_data['open']) * 100 if price_data['open'] != 0 else 0
            
            return {
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'price': price_data['price'],
                'open': price_data['open']
            }
            
        except Exception as e:
            logger.error(f"Error calculating price change for {symbol}: {e}")
            return None
    
    def _is_cached(self, symbol: str) -> bool:
        """Check if symbol data is in cache and not expired"""
        if not config.USE_CACHE or symbol not in self.cache:
            return False
        
        cached_time = self.cache[symbol]['timestamp']
        if time.time() - cached_time > self.cache_duration:
            del self.cache[symbol]
            return False
        
        return True
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_intraday_data(self, symbol: str, interval: str = "15m") -> Optional[pd.DataFrame]:
        """
        Get intraday data for technical analysis
        
        Args:
            symbol: Stock symbol
            interval: Time interval ('1m', '5m', '15m', '30m', '60m')
            
        Returns:
            DataFrame with intraday data
        """
        try:
            # For intraday, we fetch last 60 days with specified interval
            return self.get_historical_data(symbol, period="60d", interval=interval)
        except Exception as e:
            logger.error(f"Error fetching intraday data for {symbol}: {e}")
            return None


# Global instance
price_fetcher = PriceFetcher()


if __name__ == "__main__":
    # Test the price fetcher
    fetcher = PriceFetcher()
    
    # Test single stock
    try:
        data = fetcher.get_stock_price("TCS.NS")
        print(f"TCS Price: ₹{data['price']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test historical data
    try:
        hist = fetcher.get_historical_data("TCS.NS", period="1mo")
        print(f"Got {len(hist)} bars of historical data")
    except Exception as e:
        print(f"Error: {e}")
