"""
Helper utilities for the Options Trading Bot
"""

import requests
import time
import json
from typing import Optional, Dict, Any
from functools import wraps
from datetime import datetime, timedelta
import pytz
from utils.logger import logger
from utils.exceptions import APIRateLimitException, DataFetchException


def retry_on_exception(max_retries=3, delay=5, backoff=2.0):
    """
    Decorator to retry a function on exception
    
    Args:
        max_retries: Maximum number of retries
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for exponential backoff
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            current_delay = delay
            
            while retries < max_retries:
                try:
                    return func(*args, **kwargs)
                except (APIRateLimitException, DataFetchException) as e:
                    retries += 1
                    if retries >= max_retries:
                        logger.error(f"Max retries reached for {func.__name__}")
                        raise
                    logger.warning(f"Retry {retries}/{max_retries} for {func.__name__} in {current_delay}s")
                    time.sleep(current_delay)
                    current_delay *= backoff
                except Exception as e:
                    logger.error(f"Unexpected error in {func.__name__}: {e}")
                    raise
            
            return None
        
        return wrapper
    return decorator


def safe_api_call(func, *args, timeout=30, **kwargs):
    """
    Safely call an API with error handling
    
    Args:
        func: Function to call
        timeout: Request timeout in seconds
        *args: Function arguments
        **kwargs: Function keyword arguments
        
    Returns:
        Function result or None on error
    """
    try:
        return func(*args, timeout=timeout, **kwargs)
    except requests.exceptions.Timeout:
        logger.error(f"API call timeout: {func.__name__}")
        raise DataFetchException(f"API timeout for {func.__name__}")
    except requests.exceptions.ConnectionError:
        logger.error(f"API connection error: {func.__name__}")
        raise DataFetchException(f"Connection error for {func.__name__}")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            raise APIRateLimitException("API rate limit reached")
        raise DataFetchException(f"HTTP error for {func.__name__}: {e}")
    except Exception as e:
        logger.error(f"API call error: {e}")
        raise DataFetchException(str(e))


def is_market_open():
    """
    Check if Indian stock market is currently open
    
    Returns:
        bool: True if market is open
    """
    from config import config
    
    tz = config.MARKET_TIMEZONE
    now = datetime.now(tz)
    
    # Market closed on weekends
    if now.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
        return False
    
    # Market closed on holidays (simplified)
    market_holidays = get_market_holidays()
    if now.date() in market_holidays:
        return False
    
    # Check market hours
    market_open = datetime.combine(now.date(), config.MARKET_OPEN_TIME, tzinfo=tz)
    market_close = datetime.combine(now.date(), config.MARKET_CLOSE_TIME, tzinfo=tz)
    
    return market_open <= now <= market_close


def get_market_holidays():
    """
    Get list of Indian market holidays for current year
    
    Returns:
        list: Dates of market holidays
    """
    from datetime import date
    
    # 2024-2025 holidays (simplified)
    holidays = [
        date(2024, 1, 26),   # Republic Day
        date(2024, 3, 8),    # Maha Shivaratri
        date(2024, 3, 25),   # Holi
        date(2024, 3, 29),   # Good Friday
        date(2024, 4, 11),   # Eid ul-Fitr
        date(2024, 4, 21),   # Mahavir Jayanti
        date(2024, 5, 23),   # Buddha Purnima
        date(2024, 8, 15),   # Independence Day
        date(2024, 8, 26),   # Janmashtami
        date(2024, 9, 16),   # Milad un-Nabi
        date(2024, 10, 2),   # Gandhi Jayanti
        date(2024, 10, 12),  # Dussehra
        date(2024, 10, 31),  # Diwali
        date(2024, 11, 1),   # Diwali (Day 2)
        date(2024, 11, 15),  # Guru Nanak Jayanti
        date(2024, 12, 25),  # Christmas
        
        # 2025
        date(2025, 1, 26),   # Republic Day
        date(2025, 3, 14),   # Holi
        date(2025, 3, 31),   # Eid ul-Fitr
        date(2025, 4, 18),   # Good Friday
    ]
    
    return holidays


def get_next_trading_day(days=1):
    """
    Get next trading day(s)
    
    Args:
        days: Number of trading days ahead
        
    Returns:
        datetime: Next trading day
    """
    from config import config
    
    tz = config.MARKET_TIMEZONE
    current_date = datetime.now(tz).date()
    holidays = get_market_holidays()
    
    trading_days = 0
    check_date = current_date + timedelta(days=1)
    
    while trading_days < days:
        # Skip weekends
        if check_date.weekday() < 5 and check_date not in holidays:
            trading_days += 1
        
        if trading_days < days:
            check_date += timedelta(days=1)
    
    return check_date


def get_expiry_date(option_type='weekly'):
    """
    Get next option expiry date
    
    Args:
        option_type: 'weekly' or 'monthly'
        
    Returns:
        datetime: Next expiry date
    """
    from config import config
    
    tz = config.MARKET_TIMEZONE
    today = datetime.now(tz).date()
    
    if option_type == 'weekly':
        # Weekly expiry is on Thursday
        days_until_thursday = (3 - today.weekday()) % 7
        if days_until_thursday == 0:
            days_until_thursday = 7
        return today + timedelta(days=days_until_thursday)
    else:  # monthly
        # Monthly expiry is on last Thursday
        next_month = today.replace(day=1) + timedelta(days=32)
        last_day = next_month.replace(day=1) - timedelta(days=1)
        
        # Find last Thursday
        while last_day.weekday() != 3:
            last_day -= timedelta(days=1)
        
        return last_day


def round_to_nearest(value, precision):
    """
    Round value to nearest precision
    
    Args:
        value: Value to round
        precision: Rounding precision
        
    Returns:
        float: Rounded value
    """
    return round(value / precision) * precision


def calculate_percentage_change(old_value, new_value):
    """
    Calculate percentage change
    
    Args:
        old_value: Old value
        new_value: New value
        
    Returns:
        float: Percentage change
    """
    if old_value == 0:
        return 0
    return ((new_value - old_value) / abs(old_value)) * 100


def format_price(price, decimals=2):
    """Format price to readable format"""
    return f"₹{price:.{decimals}f}"


def format_percentage(value, decimals=2):
    """Format percentage"""
    sign = '+' if value >= 0 else ''
    return f"{sign}{value:.{decimals}f}%"


def format_quantity(qty):
    """Format quantity"""
    if qty >= 1000000:
        return f"{qty / 1000000:.2f}M"
    elif qty >= 1000:
        return f"{qty / 1000:.2f}K"
    return str(qty)


def sanitize_input(user_input, max_length=100):
    """
    Sanitize user input to prevent injection
    
    Args:
        user_input: User input string
        max_length: Maximum allowed length
        
    Returns:
        str: Sanitized input
    """
    if not isinstance(user_input, str):
        return ""
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '\\', '\x00']
    sanitized = user_input
    
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    # Limit length
    return sanitized[:max_length]


def cache_result(ttl_seconds=300):
    """
    Decorator to cache function results
    
    Args:
        ttl_seconds: Time to live in seconds
    """
    cache = {}
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}_{str(args)}_{str(kwargs)}"
            now = time.time()
            
            if cache_key in cache:
                result, timestamp = cache[cache_key]
                if now - timestamp < ttl_seconds:
                    return result
            
            result = func(*args, **kwargs)
            cache[cache_key] = (result, now)
            
            # Clean old entries
            if len(cache) > 1000:
                oldest_key = min(cache.keys(), key=lambda k: cache[k][1])
                del cache[oldest_key]
            
            return result
        
        return wrapper
    return decorator


def parse_json_safely(json_str, default=None):
    """
    Safely parse JSON string
    
    Args:
        json_str: JSON string to parse
        default: Default value if parsing fails
        
    Returns:
        Parsed JSON or default value
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def validate_price(price, min_price=0, max_price=1000000):
    """
    Validate stock price
    
    Args:
        price: Price to validate
        min_price: Minimum valid price
        max_price: Maximum valid price
        
    Returns:
        bool: True if valid
    """
    try:
        price = float(price)
        return min_price <= price <= max_price
    except (ValueError, TypeError):
        return False
