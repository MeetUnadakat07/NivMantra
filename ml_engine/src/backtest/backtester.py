"""
Historical Backtesting Engine for NivMantra.
Simulates rule-based trade execution and calculates Win Rate, Max Drawdown, Total Return, and Sharpe Ratio.
"""
import logging
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd

from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.technical_analysis.indicators import TechnicalIndicators
from ml_engine.src.sentiment.news_fetcher import NewsFetcher
from ml_engine.src.sentiment.sentiment_analyzer import GroqSentimentAnalyzer
from ml_engine.src.backtest.strategy import StrategyRuleParser
from ml_engine.src.utils.exceptions import NivMantraEngineError, InsufficientDataError

logger = logging.getLogger(__name__)


class Backtester:
    """
    Simulates rule-based trading strategy performance against historical market data.
    """

    def __init__(
        self,
        fetcher: Optional[MarketDataFetcher] = None,
        news_fetcher: Optional[NewsFetcher] = None,
        sentiment_analyzer: Optional[GroqSentimentAnalyzer] = None
    ):
        self.fetcher = fetcher or MarketDataFetcher()
        self.news_fetcher = news_fetcher or NewsFetcher()
        self.sentiment_analyzer = sentiment_analyzer or GroqSentimentAnalyzer()

    def run_backtest(
        self,
        symbol: str,
        period: str = "1y",
        initial_capital: float = 10000.0,
        entry_rules: Optional[List[str]] = None,
        exit_rules: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Executes a historical backtest for a given stock ticker and rule configuration.
        """
        ticker = symbol.strip().upper()
        if not entry_rules:
            entry_rules = ["RSI_14 < 35"]
        if not exit_rules:
            exit_rules = ["RSI_14 > 65"]

        # 1. Fetch historical candles & compute technical indicators
        df_ohlcv = self.fetcher.fetch_historical_ohlcv(ticker, period=period, interval="1d")
        df_indicators = TechnicalIndicators.compute_all_indicators(df_ohlcv)

        # 2. Get baseline news sentiment score
        try:
            articles = self.news_fetcher.fetch_stock_news(ticker, limit=5)
            sentiment_payload = self.sentiment_analyzer.analyze_sentiment(ticker, articles)
            sentiment_score = sentiment_payload.get("composite_sentiment_score", 0.0)
        except Exception:
            sentiment_score = 0.05

        # 3. Instantiate Rule Evaluator
        rule_parser = StrategyRuleParser(entry_rules, exit_rules)

        # 4. Simulation state variables
        cash = float(initial_capital)
        position_shares = 0.0
        entry_price = 0.0
        entry_date = ""

        trades: List[Dict[str, Any]] = []
        equity_curve: List[Dict[str, Any]] = []

        peak_equity = float(initial_capital)
        max_drawdown_pct = 0.0

        daily_equities = []

        # Bar-by-bar simulation loop
        for idx, (timestamp, row) in enumerate(df_indicators.iterrows()):
            date_str = str(timestamp)[:10]
            close_price = float(row["Close"])

            row_dict = row.to_dict()

            # Signal Evaluation
            enter_signal = rule_parser.should_enter(row_dict, sentiment_score)
            exit_signal = rule_parser.should_exit(row_dict, sentiment_score)

            # Trade Execution Logic
            if position_shares == 0.0 and enter_signal:
                # BUY: Allocate 95% of cash
                allocation = cash * 0.95
                position_shares = allocation / close_price
                entry_price = close_price
                entry_date = date_str
                cash -= allocation
                logger.debug(f"BUY {ticker} on {date_str} @ ${close_price:.2f}")

            elif position_shares > 0.0 and exit_signal:
                # SELL: Liquidate position
                sale_proceeds = position_shares * close_price
                cash += sale_proceeds
                trade_return_dollars = sale_proceeds - (position_shares * entry_price)
                trade_return_pct = (trade_return_dollars / (position_shares * entry_price)) * 100.0

                trades.append({
                    "trade_number": len(trades) + 1,
                    "symbol": ticker,
                    "entry_date": entry_date,
                    "entry_price": round(entry_price, 2),
                    "exit_date": date_str,
                    "exit_price": round(close_price, 2),
                    "shares": round(position_shares, 4),
                    "pnl_dollars": round(trade_return_dollars, 2),
                    "pnl_pct": round(trade_return_pct, 2),
                    "outcome": "WIN" if trade_return_dollars > 0 else "LOSS"
                })

                position_shares = 0.0
                entry_price = 0.0
                entry_date = ""

            # Calculate current total portfolio equity
            current_equity = cash + (position_shares * close_price)
            daily_equities.append(current_equity)

            # Track peak equity & max drawdown
            if current_equity > peak_equity:
                peak_equity = current_equity

            drawdown_pct = ((peak_equity - current_equity) / peak_equity) * 100.0 if peak_equity > 0 else 0.0
            if drawdown_pct > max_drawdown_pct:
                max_drawdown_pct = drawdown_pct

            # Record equity curve point (sampled periodically to limit JSON size)
            if idx % max(1, len(df_indicators) // 30) == 0 or idx == len(df_indicators) - 1:
                equity_curve.append({
                    "date": date_str,
                    "equity": round(current_equity, 2),
                    "drawdown_pct": round(drawdown_pct, 2)
                })

        final_equity = cash + (position_shares * float(df_indicators["Close"].iloc[-1]))
        total_return_dollars = final_equity - initial_capital
        total_return_pct = (total_return_dollars / initial_capital) * 100.0

        # Calculate Win Rate
        winning_trades = sum(1 for t in trades if t["outcome"] == "WIN")
        total_trades = len(trades)
        win_rate_pct = (winning_trades / total_trades * 100.0) if total_trades > 0 else 0.0

        # Calculate Sharpe Ratio
        sharpe_ratio = self._calculate_sharpe_ratio(daily_equities)

        return {
            "symbol": ticker,
            "period": period,
            "initial_capital": round(initial_capital, 2),
            "final_equity": round(final_equity, 2),
            "total_return_dollars": round(total_return_dollars, 2),
            "total_return_pct": round(total_return_pct, 2),
            "win_rate_pct": round(win_rate_pct, 2),
            "max_drawdown_pct": round(max_drawdown_pct, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": total_trades - winning_trades,
            "strategy_rules": {
                "entry_rules": entry_rules,
                "exit_rules": exit_rules
            },
            "trades": trades,
            "equity_curve": equity_curve
        }

    @staticmethod
    def _calculate_sharpe_ratio(daily_equities: List[float], risk_free_rate: float = 0.04) -> float:
        """
        Calculates annualized Sharpe Ratio from daily equity series.
        """
        if not daily_equities or len(daily_equities) < 10:
            return 0.0

        returns = pd.Series(daily_equities).pct_change().dropna()
        if returns.std() == 0 or pd.isna(returns.std()):
            return 0.0

        daily_rf = risk_free_rate / 252.0
        excess_returns = returns - daily_rf
        sharpe = (excess_returns.mean() / returns.std()) * np.sqrt(252)

        return float(round(sharpe, 2)) if not pd.isna(sharpe) else 0.0
