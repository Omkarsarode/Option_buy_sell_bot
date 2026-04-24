"""
Configuration management for the Options Trading Bot
Handles API keys, database settings, and application constants
"""

import os
from dotenv import load_dotenv
from datetime import time
import pytz

# Load environment variables
load_dotenv()


class Config:
    """Base configuration"""
    
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

    # Market Data APIs
    NSE_API_KEY = os.getenv('NSE_API_KEY', '')
    BROKER_API_KEY = os.getenv('BROKER_API_KEY', '')
    BROKER_API_SECRET = os.getenv('BROKER_API_SECRET', '')
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./trading_bot.db')
    DATABASE_PATH = os.getenv('DATABASE_PATH', './data/trading_bot.db')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = './logs/bot.log'
    
    # Market Settings
    MARKET_TIMEZONE = pytz.timezone('Asia/Kolkata')  # IST for Indian markets
    MARKET_OPEN_TIME = time(9, 15)  # 9:15 AM
    MARKET_CLOSE_TIME = time(15, 30)  # 3:30 PM
    
    # Trading Settings
    DEFAULT_EXPIRY_DAYS = 7  # Weekly options
    OPTION_STRIKES_AROUND = 2  # Number of strikes ATM
    MIN_VOLUME_THRESHOLD = 100  # Minimum contract volume
    MIN_OPEN_INTEREST = 1000  # Minimum open interest
    
    # Technical Analysis Settings
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    
    BB_PERIOD = 20
    BB_STD_DEV = 2
    
    MA_PERIODS = [20, 50, 200]  # EMA periods
    
    # Greeks Calculation Settings
    RISK_FREE_RATE = 0.06  # 6% annual rate
    VOLATILITY_WINDOW = 60  # days for IV calculation
    
    # Strategy Settings
    AGGRESSIVE_DELTA = 0.80
    MODERATE_DELTA = 0.50
    CONSERVATIVE_DELTA = 0.30
    
    # Greeks Thresholds
    IDEAL_THETA = 0.01  # Positive theta preferred for selling
    IDEAL_VEGA_SHORT = -0.10  # Negative vega for IV crush profits
    IDEAL_GAMMA_LONG = 0.005  # Positive gamma for long options
    
    # Risk Management
    MAX_POSITION_SIZE = 5  # Maximum positions per day
    DEFAULT_RISK_PERCENT = 2  # Risk 2% of capital per trade
    PROFIT_TARGET_PERCENT = 3  # Target 3% profit
    STOP_LOSS_PERCENT = 1  # Stop loss at 1%
    
    # Retries & Timeouts
    MAX_RETRIES = 3
    RETRY_DELAY = 5  # seconds
    API_TIMEOUT = 30  # seconds
    
    # Data Refresh Intervals
    PRICE_REFRESH_INTERVAL = 60  # seconds
    OPTION_CHAIN_REFRESH = 300  # 5 minutes
    TECHNICAL_ANALYSIS_INTERVAL = 900  # 15 minutes
    
    # Stocks & Indices to Monitor
    INDICES = {
        'NIFTY50': {
            'symbol': '^NSEI',
            'spot_symbol': 'NIFTY 50',
            'lot_size': 50,
            'expiry_pattern': 'weekly'
        },
        'BANKNIFTY': {
            'symbol': '^NSEBANK',
            'spot_symbol': 'NIFTY BANK',
            'lot_size': 20,
            'expiry_pattern': 'weekly'
        },
        'SENSEX': {
            'symbol': '^BSESN',
            'spot_symbol': 'BSE SENSEX',
            'lot_size': 10,
            'expiry_pattern': 'monthly'
        }
    }
    
    # Preferred Stocks
    PREFERRED_STOCKS = [
        'TCS.NS', 'INFY.NS', 'WIPRO.NS', 'RELIANCE.NS', 'HDFC.NS',
        'ICICIBANK.NS', 'SBIN.NS', 'BAJAJ-AUTO.NS', 'LT.NS', 'MARUTI.NS'
    ]
    
    # Feature Flags
    USE_REAL_TIME_DATA = True
    USE_CACHE = True
    ENABLE_NOTIFICATIONS = True
    DRY_RUN = False  # Set to True for testing without actual trades
    
    # Cache Settings
    CACHE_DURATION = 60  # seconds
    MAX_CACHE_SIZE = 1000  # items


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    DRY_RUN = True
    USE_REAL_TIME_DATA = False  # Use test data


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'INFO'
    DRY_RUN = False
    USE_REAL_TIME_DATA = True


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    DATABASE_PATH = './test_trading_bot.db'
    TELEGRAM_BOT_TOKEN = 'test_token'
    DRY_RUN = True


# Configuration selector
def get_config():
    """Get configuration based on environment"""
    env = os.getenv('ENVIRONMENT', 'development').lower()
    
    if env == 'production':
        return ProductionConfig()
    elif env == 'testing':
        return TestingConfig()
    else:
        return DevelopmentConfig()


# Global config instance
config = get_config()

if __name__ == "__main__":
    print(f"Loaded config: {config.__class__.__name__}")
    print(f"Database URL: {config.DATABASE_URL}")
    print(f"Telegram Bot Token: {'✓ Set' if config.TELEGRAM_BOT_TOKEN else '✗ Not Set'}")
