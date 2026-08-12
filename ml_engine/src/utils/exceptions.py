"""
Custom exceptions and error handling utilities for NivMantra ML Engine.
"""
import time
import functools
import logging

logger = logging.getLogger(__name__)


class NivMantraEngineError(Exception):
    """Base exception for NivMantra ML Engine errors."""
    pass


class MarketDataFetchError(NivMantraEngineError):
    """Raised when market data cannot be retrieved."""
    pass


class InvalidTickerError(NivMantraEngineError):
    """Raised when an invalid ticker symbol is provided."""
    pass


class RateLimitError(MarketDataFetchError):
    """Raised when yfinance / upstream API rate limits are hit."""
    pass


class InsufficientDataError(NivMantraEngineError):
    """Raised when there is insufficient historical data for calculation."""
    pass


def retry_with_backoff(max_retries: int = 3, initial_delay: float = 1.0, backoff_factor: float = 2.0):
    """
    Decorator for retrying a function with exponential backoff.
    Does not retry user input validation errors such as InvalidTickerError or InsufficientDataError.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except (InvalidTickerError, InsufficientDataError):
                    # Immediately re-raise validation/user input errors
                    raise
                except Exception as e:
                    last_exception = e
                    logger.warning(
                        f"Attempt {attempt}/{max_retries} failed for {func.__name__}: {str(e)}. Retrying in {delay:.1f}s..."
                    )
                    if attempt == max_retries:
                        break
                    time.sleep(delay)
                    delay *= backoff_factor
            raise MarketDataFetchError(f"Function {func.__name__} failed after {max_retries} attempts. Last error: {str(last_exception)}") from last_exception
        return wrapper
    return decorator

