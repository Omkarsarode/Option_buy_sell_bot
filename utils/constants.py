"""
Constants used across the Options Trading Bot
"""

from enum import Enum

# Trend Constants
class Trend(Enum):
    """Market trend types"""
    UPTREND = "UPTREND"
    DOWNTREND = "DOWNTREND"
    SIDEWAYS = "SIDEWAYS"
    CONSOLIDATING = "CONSOLIDATING"


class OptionType(Enum):
    """Option types"""
    CALL = "CALL"
    PUT = "PUT"


class Strategy(Enum):
    """Trading strategies"""
    LONG_CALL = "LONG_CALL"
    LONG_PUT = "LONG_PUT"
    SHORT_CALL = "SHORT_CALL"
    SHORT_PUT = "SHORT_PUT"
    BULL_CALL_SPREAD = "BULL_CALL_SPREAD"
    BEAR_CALL_SPREAD = "BEAR_CALL_SPREAD"
    BULL_PUT_SPREAD = "BULL_PUT_SPREAD"
    BEAR_PUT_SPREAD = "BEAR_PUT_SPREAD"
    STRADDLE = "STRADDLE"
    STRANGLE = "STRANGLE"
    BUTTERFLY = "BUTTERFLY"
    IRON_CONDOR = "IRON_CONDOR"


class SignalStrength(Enum):
    """Signal strength levels"""
    VERY_WEAK = "VERY_WEAK"
    WEAK = "WEAK"
    MODERATE = "MODERATE"
    STRONG = "STRONG"
    VERY_STRONG = "VERY_STRONG"


# Greeks Impact Constants
GREEKS_IMPACT = {
    'delta': {
        'description': 'Directional movement',
        'range': (-1, 1)
    },
    'gamma': {
        'description': 'Delta acceleration',
        'range': (0, 0.1)
    },
    'theta': {
        'description': 'Time decay (daily)',
        'range': (-0.1, 0.1)
    },
    'vega': {
        'description': 'Volatility sensitivity',
        'range': (-1, 1)
    },
    'rho': {
        'description': 'Interest rate sensitivity',
        'range': (-1, 1)
    }
}

# Technical Indicator Thresholds
TECHNICAL_THRESHOLDS = {
    'rsi': {
        'oversold': 30,
        'overbought': 70,
        'extreme_oversold': 20,
        'extreme_overbought': 80
    },
    'macd': {
        'signal_crossing': 'centerline_cross'
    },
    'bollinger_bands': {
        'volatility_low': 1.0,
        'volatility_high': 3.0
    }
}

# Market Status
class MarketStatus(Enum):
    """Market status"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PRE_MARKET = "PRE_MARKET"
    AFTER_HOURS = "AFTER_HOURS"


# Message Templates
MESSAGE_TEMPLATES = {
    'header': '🤖 Options Trading Strategy Alert',
    'no_signal': '⚠️ No clear trading signal at the moment',
    'bullish': '📈 Bullish Signal Detected',
    'bearish': '📉 Bearish Signal Detected',
    'neutral': '➡️ Neutral Market Condition',
    'error': '❌ Error fetching data',
    'success': '✅ Analysis Complete'
}

# Emoji Constants
EMOJIS = {
    'bull': '📈',
    'bear': '📉',
    'alert': '⚠️',
    'success': '✅',
    'error': '❌',
    'info': 'ℹ️',
    'chart': '📊',
    'money': '💰',
    'target': '🎯',
    'risk': '⚠️',
    'trend': '📈',
}

# Default Values
DEFAULTS = {
    'min_price': 50,
    'max_price': 100000,
    'min_lot_size': 1,
    'max_lot_size': 1000,
    'cache_ttl': 300,  # 5 minutes
}
