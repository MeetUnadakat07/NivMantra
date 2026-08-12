"""
CLI Demonstration Script for NivMantra ML Engine (Phase 1).
Demonstrates real-time market data ingestion and technical indicator calculations.
"""
import sys
import logging
from pprint import pprint

# Ensure current workspace directory is on Python path
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.technical_analysis.indicators import TechnicalIndicators
from ml_engine.src.sentiment.news_fetcher import NewsFetcher
from ml_engine.src.sentiment.sentiment_analyzer import GroqSentimentAnalyzer
from ml_engine.src.recommendation.screener import StockScreener
from ml_engine.src.portfolio.db import SessionLocal, seed_demo_data
from ml_engine.src.portfolio.analytics import PortfolioAnalytics
from ml_engine.src.portfolio.mentor import AITradingMentor
from ml_engine.src.backtest.backtester import Backtester

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def run_demo(symbols=None):
    if symbols is None:
        symbols = ["AAPL", "RELIANCE.NS", "TSLA"]

    fetcher = MarketDataFetcher()
    news_fetcher = NewsFetcher()
    sentiment_analyzer = GroqSentimentAnalyzer()
    screener = StockScreener()
    portfolio_analytics = PortfolioAnalytics()
    ai_mentor = AITradingMentor()
    backtester = Backtester()

    print("=" * 70)
    print(" NivMantra Engine - Complete System Demo (Phases 1 - 5)")
    print("=" * 70)

    for symbol in symbols:
        print(f"\n Processing Asset: [{symbol}]")
        print("-" * 50)
        try:
            quote = fetcher.fetch_live_quote(symbol)
            print(f"   Name          : {quote.get('shortName')}")
            print(f"   Current Price : {quote.get('currentPrice')} {quote.get('currency')}")

            df = fetcher.fetch_historical_ohlcv(symbol, period="1y", interval="1d")
            df_with_indicators = TechnicalIndicators.compute_all_indicators(df)
            summary = TechnicalIndicators.extract_latest_summary(df_with_indicators)
            print(f"   SMA 20        : {summary['sma_20']} | RSI (14): {summary['rsi_14']}")

            articles = news_fetcher.fetch_stock_news(symbol, limit=4)
            sentiment = sentiment_analyzer.analyze_sentiment(symbol, articles)
            print(f"   Sentiment     : {sentiment['classification']} ({sentiment['composite_sentiment_score']})")

        except Exception as e:
            print(f"   ERROR processing [{symbol}]: {str(e)}")

    print("\n" + "=" * 70)
    print(" Phase 3 Stock Screening & Recommendation Ranking")
    print("=" * 70)
    try:
        ranked = screener.rank_stocks(symbols)
        for stock in ranked:
            print(f" Rank #{stock['rank']} | {stock['symbol']} | Score: {stock['composite_score']} | Risk: {stock['risk_rating']}")
    except Exception as e:
        print(f"   ERROR in Stock Screener: {str(e)}")

    print("\n" + "=" * 70)
    print(" Phase 4 Portfolio Intelligence & AI Trading Mentor")
    print("=" * 70)
    try:
        seed_demo_data("demo_user_101")
        db = SessionLocal()
        
        pdata = portfolio_analytics.get_portfolio_overview(db, "demo_user_101")
        print("\n Portfolio Valuation & Risk Overview:")
        print(f"   Trader        : {pdata['portfolio_name']}")
        print(f"   Total Value   : ${pdata['total_portfolio_value']:,.2f}")
        print(f"   Risk Index    : {pdata['risk_index']} / 100 ({pdata['risk_level']} Risk)")

        mdata = ai_mentor.evaluate_user_behavior(db, "demo_user_101")
        print("\n AI Trading Mentor Behavioral Analysis:")
        print(f"   Discipline Score : {mdata['discipline_score']} / 100")
        for flaw in mdata['flagged_behavioral_flaws']:
            print(f"     • [{flaw['type']}]: {flaw['description']}")
        db.close()
    except Exception as e:
        print(f"   ERROR in Portfolio/Mentor: {str(e)}")

    print("\n" + "=" * 70)
    print(" Phase 5 One-Click Strategy Builder & Auto-Backtest Engine")
    print("=" * 70)
    try:
        bt_results = backtester.run_backtest(
            symbol="AAPL",
            period="1y",
            initial_capital=10000.0,
            entry_rules=["RSI_14 < 45", "SENTIMENT > 0.0"],
            exit_rules=["RSI_14 > 65"]
        )
        print(f" Strategy Simulation Target : {bt_results['symbol']} (1Y Historical Period)")
        print(f" Entry Strategy Rules       : {bt_results['strategy_rules']['entry_rules']}")
        print(f" Exit Strategy Rules        : {bt_results['strategy_rules']['exit_rules']}")
        print("\n Performance Metrics:")
        print(f"   Initial Capital : ${bt_results['initial_capital']:,.2f}")
        print(f"   Final Equity    : ${bt_results['final_equity']:,.2f}")
        print(f"   Total Return    : {bt_results['total_return_pct']}% (${bt_results['total_return_dollars']:,.2f})")
        print(f"   Win Rate        : {bt_results['win_rate_pct']}% ({bt_results['winning_trades']}/{bt_results['total_trades']} trades)")
        print(f"   Max Drawdown    : {bt_results['max_drawdown_pct']}%")
        print(f"   Sharpe Ratio    : {bt_results['sharpe_ratio']}")
    except Exception as e:
        print(f"   ERROR in Backtesting Engine: {str(e)}")

    print("\n" + "=" * 70)
    print(" NivMantra Full Engine Execution Completed Successfully.")
    print("=" * 70)






if __name__ == "__main__":
    test_symbols = sys.argv[1:] if len(sys.argv) > 1 else ["AAPL", "RELIANCE.NS", "TSLA"]
    run_demo(test_symbols)
