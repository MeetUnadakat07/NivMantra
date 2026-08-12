"""
FastAPI Endpoints for Market Data & Technical Indicators (NivMantra Phase 1).
"""
import sys
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field



# Add root directory to sys.path so ml_engine modules are importable
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.technical_analysis.indicators import TechnicalIndicators
from ml_engine.src.sentiment.news_fetcher import NewsFetcher
from ml_engine.src.sentiment.sentiment_analyzer import GroqSentimentAnalyzer
from ml_engine.src.recommendation.screener import StockScreener
from ml_engine.src.portfolio.db import SessionLocal, seed_demo_data
from ml_engine.src.portfolio.analytics import PortfolioAnalytics
from ml_engine.src.portfolio.mentor import AITradingMentor
from ml_engine.src.backtest.backtester import Backtester
from ml_engine.src.utils.exceptions import NivMantraEngineError, InvalidTickerError, InsufficientDataError

router = APIRouter()
fetcher = MarketDataFetcher()
news_fetcher = NewsFetcher()
sentiment_analyzer = GroqSentimentAnalyzer()
screener = StockScreener()
portfolio_analytics = PortfolioAnalytics()
ai_mentor = AITradingMentor()
backtester = Backtester()


class ScreeningRequest(BaseModel):
    symbols: List[str] = Field(..., example=["AAPL", "TSLA", "RELIANCE.NS", "NVDA"], description="List of tickers to screen")
    top_n: Optional[int] = Field(None, description="Optional limit of top ranked stocks to return")


class BacktestRequest(BaseModel):
    symbol: str = Field(..., example="AAPL", description="Stock ticker symbol")
    period: str = Field("1y", example="1y", description="Data timeframe (1y, 2y, 5y)")
    initial_capital: float = Field(10000.0, example=10000.0, description="Starting capital")
    entry_rules: List[str] = Field(default_factory=lambda: ["RSI_14 < 35"], description="Entry rule conditions")
    exit_rules: List[str] = Field(default_factory=lambda: ["RSI_14 > 65"], description="Exit rule conditions")





@router.get("/health", summary="Health Check")
def health_check():
    return {"status": "ok", "service": "NivMantra API", "version": "1.0.0"}


@router.get("/market/quote/{symbol}", summary="Fetch Live Quote & Fundamental Metrics")
def get_live_quote(symbol: str):
    """
    Returns real-time quote details, valuation ratios (P/E, D/E, ROE), and 52-week statistics.
    """
    try:
        quote = fetcher.fetch_live_quote(symbol)
        return {"success": True, "data": quote}
    except InvalidTickerError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Market Data Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@router.get("/market/ohlcv/{symbol}", summary="Fetch Historical OHLCV Candles")
def get_historical_ohlcv(
    symbol: str,
    period: str = Query("1y", description="Data period (1d, 1mo, 6mo, 1y, 5y)"),
    interval: str = Query("1d", description="Candle interval (1m, 5m, 1h, 1d, 1wk)")
):
    """
    Returns historical OHLCV candles formatted for financial charts.
    """
    try:
        df = fetcher.fetch_historical_ohlcv(symbol, period=period, interval=interval)
        df_reset = df.reset_index()
        # Convert timestamp index to string format ISO 8601
        date_col = 'Date' if 'Date' in df_reset.columns else df_reset.columns[0]
        df_reset[date_col] = df_reset[date_col].astype(str)
        
        candles = df_reset.to_dict(orient="records")
        return {
            "success": True,
            "symbol": symbol.upper(),
            "count": len(candles),
            "period": period,
            "interval": interval,
            "data": candles
        }
    except InvalidTickerError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InsufficientDataError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Market Data Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@router.get("/market/indicators/{symbol}", summary="Calculate Technical Indicators")
def get_technical_indicators(
    symbol: str,
    period: str = Query("1y", description="Data period for indicator calculation"),
    interval: str = Query("1d", description="Data interval")
):
    """
    Computes SMA (20, 50, 200), RSI (14), MACD (12, 26, 9), and Bollinger Bands for the specified ticker.
    """
    try:
        df = fetcher.fetch_historical_ohlcv(symbol, period=period, interval=interval)
        df_with_indicators = TechnicalIndicators.compute_all_indicators(df)
        latest_summary = TechnicalIndicators.extract_latest_summary(df_with_indicators)
        
        return {
            "success": True,
            "symbol": symbol.upper(),
            "latest_summary": latest_summary,
            "total_candles": len(df_with_indicators)
        }
    except InvalidTickerError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InsufficientDataError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Market Data Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@router.get("/sentiment/{symbol}", summary="Perform Real-Time News & LLM Sentiment Analysis")
def get_stock_sentiment(
    symbol: str,
    limit: int = Query(8, description="Maximum number of news headlines to analyze")
):
    """
    Retrieves live headlines for a ticker and evaluates real-time market sentiment (-1.0 to +1.0) using Groq NLP.
    """
    try:
        articles = news_fetcher.fetch_stock_news(symbol, limit=limit)
        result = sentiment_analyzer.analyze_sentiment(symbol, articles)
        return {
            "success": True,
            "data": result
        }
    except InvalidTickerError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Sentiment Engine Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@router.post("/recommendations/screen", summary="Screen and Rank Stock Opportunities")
def screen_stocks(payload: ScreeningRequest):
    """
    Ingests multiple tickers, evaluates technicals (40%), fundamentals (30%), and Groq sentiment (30%),
    and returns a ranked recommendation list with risk classifications and conviction notes.
    """
    if not payload.symbols:
        raise HTTPException(status_code=400, detail="The 'symbols' list cannot be empty.")

    try:
        ranked_results = screener.rank_stocks(payload.symbols, top_n=payload.top_n)
        return {
            "success": True,
            "total_analyzed": len(ranked_results),
            "recommendations": ranked_results
        }
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Recommendation Engine Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@router.get("/portfolio/{user_id}", summary="Get User Portfolio Analytics & Risk Breakdown")
def get_user_portfolio(user_id: str):
    """
    Returns total portfolio valuation, unrealized P/L, asset allocation, sector exposure, asset correlation matrix, and risk index.
    """
    # Seed demo data if user is requesting demo account
    if user_id in ["demo_user_101", "default"]:
        seed_demo_data("demo_user_101")
        user_id = "demo_user_101"

    db = SessionLocal()
    try:
        data = portfolio_analytics.get_portfolio_overview(db, user_id=user_id)
        return {
            "success": True,
            "data": data
        }
    except NivMantraEngineError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
    finally:
        db.close()


@router.get("/mentor/coaching/{user_id}", summary="Get AI Trading Mentor Behavioral Coaching")
def get_mentor_coaching(user_id: str):
    """
    Scans user trade logs for emotional trading mistakes (panic selling, FOMO buying, overtrading) and returns Groq LLM coaching tips.
    """
    if user_id in ["demo_user_101", "default"]:
        seed_demo_data("demo_user_101")
        user_id = "demo_user_101"

    db = SessionLocal()
    try:
        data = ai_mentor.evaluate_user_behavior(db, user_id=user_id)
        return {
            "success": True,
            "data": data
        }
    except NivMantraEngineError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
    finally:
        db.close()


@router.post("/backtest/run", summary="Run Historical Strategy Backtest")
def run_strategy_backtest(payload: BacktestRequest):
    """
    Executes trade simulation on historical market data using custom entry/exit rules and returns Win Rate, Max Drawdown, Total Return, Sharpe Ratio, and Equity Curve.
    """
    try:
        results = backtester.run_backtest(
            symbol=payload.symbol,
            period=payload.period,
            initial_capital=payload.initial_capital,
            entry_rules=payload.entry_rules,
            exit_rules=payload.exit_rules
        )
        return {
            "success": True,
            "data": results
        }
    except InvalidTickerError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InsufficientDataError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except NivMantraEngineError as e:
        raise HTTPException(status_code=502, detail=f"Backtesting Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")




