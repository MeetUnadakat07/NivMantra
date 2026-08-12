"""
Unit tests for Portfolio Analytics and AI Trading Mentor.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from ml_engine.src.portfolio.db import seed_demo_data, SessionLocal
from ml_engine.src.portfolio.analytics import PortfolioAnalytics
from ml_engine.src.portfolio.mentor import AITradingMentor


@pytest.fixture(scope="module")
def setup_db():
    seed_demo_data("test_user_777")
    yield "test_user_777"


def test_portfolio_analytics_overview(setup_db):
    user_id = setup_db
    db = SessionLocal()
    try:
        analytics = PortfolioAnalytics()
        data = analytics.get_portfolio_overview(db, user_id=user_id)
        assert data["user_id"] == user_id
        assert data["total_portfolio_value"] > 0
        assert "asset_allocation" in data
        assert "sector_exposure" in data
        assert 0.0 <= data["risk_index"] <= 100.0
        assert isinstance(data["holdings"], list)
    finally:
        db.close()


def test_ai_trading_mentor_coaching(setup_db):
    user_id = setup_db
    db = SessionLocal()
    try:
        mentor = AITradingMentor()
        result = mentor.evaluate_user_behavior(db, user_id=user_id)
        assert result["user_id"] == user_id
        assert 0.0 <= result["discipline_score"] <= 100.0
        assert len(result["flagged_behavioral_flaws"]) > 0
        assert "ai_mentor_coaching" in result
        assert "actionable_coaching_tips" in result["ai_mentor_coaching"]
    finally:
        db.close()
