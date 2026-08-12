"""
Unit tests for MarketDataFetcher.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
import pandas as pd

from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.utils.exceptions import InvalidTickerError, MarketDataFetchError



@pytest.fixture
def fetcher():
    return MarketDataFetcher()


def test_fetch_historical_ohlcv_valid(fetcher):
    """Test fetching valid historical OHLCV data for AAPL."""
    df = fetcher.fetch_historical_ohlcv("AAPL", period="1mo", interval="1d")
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert list(df.columns) == ['Open', 'High', 'Low', 'Close', 'Volume']
    assert len(df) >= 15


def test_fetch_historical_ohlcv_invalid_symbol(fetcher):
    """Test fetching historical data with an invalid ticker raises InvalidTickerError."""
    with pytest.raises((InvalidTickerError, MarketDataFetchError)):
        fetcher.fetch_historical_ohlcv("INVALID_TICKER_12345_XYZ", period="1mo")


def test_fetch_live_quote_valid(fetcher):
    """Test fetching live quote summary for AAPL."""
    quote = fetcher.fetch_live_quote("AAPL")
    assert isinstance(quote, dict)
    assert quote["symbol"] == "AAPL"
    assert quote["currentPrice"] is not None
    assert quote["currentPrice"] > 0


def test_fetch_live_quote_empty_symbol(fetcher):
    """Test empty symbol raises InvalidTickerError."""
    with pytest.raises(InvalidTickerError):
        fetcher.fetch_live_quote("   ")
