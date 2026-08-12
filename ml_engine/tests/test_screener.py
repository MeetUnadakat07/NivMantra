"""
Unit tests for StockScreener multi-factor recommendation engine.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from ml_engine.src.recommendation.screener import StockScreener


@pytest.fixture
def screener():
    return StockScreener()


def test_evaluate_single_stock(screener):
    """Test stock evaluation produces expected fields and score bounds."""
    result = screener.evaluate_stock("AAPL")
    assert result["symbol"] == "AAPL"
    assert 0.0 <= result["composite_score"] <= 100.0
    assert result["risk_rating"] in ["Low", "Moderate", "High"]
    assert "sub_scores" in result
    assert 0.0 <= result["sub_scores"]["technical"] <= 100.0
    assert 0.0 <= result["sub_scores"]["fundamental"] <= 100.0
    assert 0.0 <= result["sub_scores"]["sentiment"] <= 100.0
    assert isinstance(result["conviction_notes"], list)


def test_rank_multiple_stocks(screener):
    """Test ranking sorts stock recommendations by composite score descending."""
    symbols = ["AAPL", "MSFT"]
    ranked = screener.rank_stocks(symbols)
    assert len(ranked) == 2
    assert ranked[0]["rank"] == 1
    assert ranked[1]["rank"] == 2
    assert ranked[0]["composite_score"] >= ranked[1]["composite_score"]
