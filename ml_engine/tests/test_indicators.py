"""
Unit tests for TechnicalIndicators module.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
import numpy as np
import pandas as pd

from ml_engine.src.technical_analysis.indicators import TechnicalIndicators
from ml_engine.src.utils.exceptions import InsufficientDataError



@pytest.fixture
def sample_ohlcv_data():
    """Generates synthetic 100-day price data for deterministic testing."""
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")
    np.random.seed(42)
    close_prices = 100.0 + np.cumsum(np.random.randn(100))
    return pd.DataFrame({
        "Open": close_prices - 0.5,
        "High": close_prices + 1.0,
        "Low": close_prices - 1.0,
        "Close": close_prices,
        "Volume": np.random.randint(1000, 50000, size=100)
    }, index=dates)


def test_calculate_sma(sample_ohlcv_data):
    """Test SMA calculation."""
    sma20 = TechnicalIndicators.calculate_sma(sample_ohlcv_data["Close"], 20)
    assert len(sma20) == 100
    assert not sma20.isna().all()
    # Mathematical check: last value should equal mean of last 20 close prices
    expected_last_sma = sample_ohlcv_data["Close"].iloc[-20:].mean()
    assert pytest.approx(sma20.iloc[-1], rel=1e-4) == expected_last_sma


def test_calculate_rsi(sample_ohlcv_data):
    """Test RSI calculation."""
    rsi14 = TechnicalIndicators.calculate_rsi(sample_ohlcv_data["Close"], 14)
    assert len(rsi14) == 100
    # RSI values must be bounded between 0 and 100
    assert (rsi14 >= 0.0).all() and (rsi14 <= 100.0).all()


def test_calculate_macd(sample_ohlcv_data):
    """Test MACD calculation."""
    macd_dict = TechnicalIndicators.calculate_macd(sample_ohlcv_data["Close"])
    assert "macd_line" in macd_dict
    assert "signal_line" in macd_dict
    assert "histogram" in macd_dict

    # Check histogram relationship
    diff = macd_dict["macd_line"] - macd_dict["signal_line"]
    pd.testing.assert_series_equal(macd_dict["histogram"], diff, check_names=False)


def test_calculate_bollinger_bands(sample_ohlcv_data):
    """Test Bollinger Bands calculation."""
    bb = TechnicalIndicators.calculate_bollinger_bands(sample_ohlcv_data["Close"], 20, 2.0)
    assert (bb["upper_band"] >= bb["middle_band"]).all()
    assert (bb["middle_band"] >= bb["lower_band"]).all()


def test_compute_all_indicators(sample_ohlcv_data):
    """Test compute_all_indicators appends expected columns."""
    result_df = TechnicalIndicators.compute_all_indicators(sample_ohlcv_data)
    expected_cols = [
        "SMA_20", "SMA_50", "SMA_200",
        "RSI_14", "MACD_Line", "MACD_Signal", "MACD_Hist",
        "BB_Upper", "BB_Middle", "BB_Lower"
    ]
    for col in expected_cols:
        assert col in result_df.columns

    summary = TechnicalIndicators.extract_latest_summary(result_df)
    assert summary["close"] is not None
    assert summary["rsi_14"] is not None
    assert "macd" in summary
    assert "bollinger_bands" in summary


def test_insufficient_data_handling():
    """Test InsufficientDataError raised when data length < 14."""
    small_df = pd.DataFrame({"Close": [10.0] * 5})
    with pytest.raises(InsufficientDataError):
        TechnicalIndicators.compute_all_indicators(small_df)
