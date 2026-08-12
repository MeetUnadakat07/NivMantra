"""
Integration tests for Backend FastAPI endpoints.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)



def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "NivMantra" in response.text



def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_live_quote():
    response = client.get("/api/v1/market/quote/AAPL")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["symbol"] == "AAPL"


def test_get_technical_indicators():
    response = client.get("/api/v1/market/indicators/AAPL")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["symbol"] == "AAPL"
    assert "latest_summary" in data
    assert data["latest_summary"]["rsi_14"] is not None


def test_get_stock_sentiment():
    response = client.get("/api/v1/sentiment/AAPL")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["ticker"] == "AAPL"
    assert -1.0 <= data["data"]["composite_sentiment_score"] <= 1.0
    assert data["data"]["classification"] in ["Bullish", "Bearish", "Neutral"]
    assert "key_market_drivers" in data["data"]


def test_screen_stocks_endpoint():
    payload = {"symbols": ["AAPL", "MSFT"], "top_n": 2}
    response = client.post("/api/v1/recommendations/screen", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["recommendations"]) == 2
    assert data["recommendations"][0]["composite_score"] >= data["recommendations"][1]["composite_score"]


def test_get_user_portfolio_endpoint():
    response = client.get("/api/v1/portfolio/demo_user_101")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["total_portfolio_value"] > 0
    assert "sector_exposure" in data["data"]
    assert "risk_index" in data["data"]


def test_get_mentor_coaching_endpoint():
    response = client.get("/api/v1/mentor/coaching/demo_user_101")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["discipline_score"] > 0
    assert "ai_mentor_coaching" in data["data"]


def test_run_strategy_backtest_endpoint():
    payload = {
        "symbol": "AAPL",
        "period": "1y",
        "initial_capital": 10000.0,
        "entry_rules": ["RSI_14 < 45"],
        "exit_rules": ["RSI_14 > 60"]
    }
    response = client.post("/api/v1/backtest/run", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["symbol"] == "AAPL"
    assert "total_return_pct" in data["data"]
    assert "sharpe_ratio" in data["data"]




