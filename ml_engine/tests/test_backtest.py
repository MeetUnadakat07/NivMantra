"""
Unit tests for StrategyRuleParser and Backtester engine.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from ml_engine.src.backtest.strategy import StrategyRuleParser
from ml_engine.src.backtest.backtester import Backtester


@pytest.fixture
def backtester():
    return Backtester()


def test_strategy_rule_parser():
    """Test rule parsing logic."""
    parser = StrategyRuleParser(
        entry_rules=["RSI_14 < 30", "SENTIMENT > 0.1"],
        exit_rules=["RSI_14 > 70"]
    )
    row_bullish = {"RSI_14": 25.0, "Close": 150.0}
    row_neutral = {"RSI_14": 50.0, "Close": 150.0}

    assert parser.should_enter(row_bullish, sentiment_score=0.3) is True
    assert parser.should_enter(row_neutral, sentiment_score=0.3) is False

    row_exit = {"RSI_14": 75.0}
    assert parser.should_exit(row_exit) is True


def test_run_backtest_execution(backtester):
    """Test backtesting simulation over 1y historical AAPL data."""
    results = backtester.run_backtest(
        symbol="AAPL",
        period="1y",
        initial_capital=10000.0,
        entry_rules=["RSI_14 < 45"],
        exit_rules=["RSI_14 > 60"]
    )
    assert results["symbol"] == "AAPL"
    assert results["initial_capital"] == 10000.0
    assert "total_return_pct" in results
    assert "win_rate_pct" in results
    assert "max_drawdown_pct" in results
    assert "sharpe_ratio" in results
    assert isinstance(results["trades"], list)
    assert isinstance(results["equity_curve"], list)
    assert len(results["equity_curve"]) > 0
