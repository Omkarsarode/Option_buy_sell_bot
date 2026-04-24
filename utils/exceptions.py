"""
Custom exceptions for the Options Trading Bot
"""


class BotException(Exception):
    """Base exception for the bot"""
    pass


class DataFetchException(BotException):
    """Exception raised when data fetching fails"""
    pass


class OptionChainException(BotException):
    """Exception raised when option chain data is unavailable"""
    pass


class GreeksCalculationException(BotException):
    """Exception raised when Greeks calculation fails"""
    pass


class TechnicalAnalysisException(BotException):
    """Exception raised when technical analysis fails"""
    pass


class StrategyGenerationException(BotException):
    """Exception raised when strategy generation fails"""
    pass


class TelegramException(BotException):
    """Exception raised when Telegram operations fail"""
    pass


class DatabaseException(BotException):
    """Exception raised when database operations fail"""
    pass


class ValidationException(BotException):
    """Exception raised when data validation fails"""
    pass


class MarketClosedException(BotException):
    """Exception raised when market is closed"""
    pass


class APIRateLimitException(BotException):
    """Exception raised when API rate limit is reached"""
    pass
