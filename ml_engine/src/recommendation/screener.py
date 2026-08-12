"""
Multi-Factor Recommendation Engine and Stock Screener for NivMantra ML Engine.
"""
import logging
from typing import List, Dict, Any, Optional

from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.technical_analysis.indicators import TechnicalIndicators
from ml_engine.src.sentiment.news_fetcher import NewsFetcher
from ml_engine.src.sentiment.sentiment_analyzer import GroqSentimentAnalyzer

logger = logging.getLogger(__name__)


class StockScreener:
    """
    Ranks stock opportunities using Technical (40%), Fundamental (30%), and Sentiment (30%) scores.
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

    def evaluate_stock(self, symbol: str) -> Dict[str, Any]:
        """
        Evaluates a single stock symbol across technicals, fundamentals, and sentiment.
        """
        symbol = symbol.strip().upper()

        # 1. Fetch quote & historical data
        quote = self.fetcher.fetch_live_quote(symbol)
        df_ohlcv = self.fetcher.fetch_historical_ohlcv(symbol, period="1y", interval="1d")
        df_indicators = TechnicalIndicators.compute_all_indicators(df_ohlcv)
        tech_summary = TechnicalIndicators.extract_latest_summary(df_indicators)

        # 2. Fetch sentiment
        articles = self.news_fetcher.fetch_stock_news(symbol, limit=6)
        sentiment = self.sentiment_analyzer.analyze_sentiment(symbol, articles)

        # 3. Calculate Sub-Scores
        tech_score, tech_notes = self._calculate_technical_score(tech_summary)
        fund_score, fund_notes = self._calculate_fundamental_score(quote)
        sent_score, sent_notes = self._calculate_sentiment_score(sentiment)

        # 4. Compute Weighted Composite Score
        composite_score = round(
            (0.40 * tech_score) + (0.30 * fund_score) + (0.30 * sent_score),
            2
        )

        # 5. Risk Rating & Conviction Notes
        risk_rating = self._determine_risk_rating(quote, tech_summary, composite_score)
        conviction_notes = tech_notes + fund_notes + sent_notes

        return {
            "symbol": symbol,
            "company_name": quote.get("shortName", symbol),
            "sector": quote.get("sector", "N/A"),
            "current_price": quote.get("currentPrice"),
            "composite_score": composite_score,
            "risk_rating": risk_rating,
            "sub_scores": {
                "technical": round(tech_score, 2),
                "fundamental": round(fund_score, 2),
                "sentiment": round(sent_score, 2),
            },
            "sentiment_summary": {
                "classification": sentiment.get("classification"),
                "raw_score": sentiment.get("composite_sentiment_score"),
                "confidence": sentiment.get("confidence")
            },
            "conviction_notes": conviction_notes[:4]
        }

    def rank_stocks(self, symbols: List[str], top_n: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Screens and ranks multiple stock symbols by composite score descending.
        """
        results = []
        for symbol in symbols:
            try:
                eval_data = self.evaluate_stock(symbol)
                results.append(eval_data)
            except Exception as e:
                logger.warning(f"Error screening ticker '{symbol}': {str(e)}")

        # Sort descending by composite score
        results.sort(key=lambda x: x["composite_score"], reverse=True)

        # Add rank integer
        for idx, item in enumerate(results, start=1):
            item["rank"] = idx

        if top_n and top_n > 0:
            return results[:top_n]
        return results

    @staticmethod
    def _calculate_technical_score(tech: Dict[str, Any]) -> (float, List[str]):
        score = 0.0
        notes = []

        close = tech.get("close")
        sma20 = tech.get("sma_20")
        sma50 = tech.get("sma_50")
        sma200 = tech.get("sma_200")
        rsi = tech.get("rsi_14")
        macd = tech.get("macd", {})

        # Trend Alignment (55 points max)
        if close and sma20 and close > sma20:
            score += 15
        if sma20 and sma50 and sma20 > sma50:
            score += 15
        if sma50 and sma200 and sma50 > sma200:
            score += 15
        if close and sma200 and close > sma200:
            score += 10
            notes.append("Trading above 200-day SMA bullish trend boundary.")

        # RSI Momentum (25 points max)
        if rsi is not None:
            if 45 <= rsi <= 65:
                score += 25
                notes.append(f"RSI ({rsi:.1f}) in healthy bullish momentum zone.")
            elif 30 <= rsi < 45 or 65 < rsi <= 70:
                score += 15
            elif rsi < 30:
                score += 20
                notes.append(f"RSI ({rsi:.1f}) oversold — potential reversal opportunity.")
            else:  # RSI > 70
                score += 5
                notes.append(f"RSI ({rsi:.1f}) overbought — short-term pullback risk.")

        # MACD Crossover (20 points max)
        macd_line = macd.get("line")
        macd_sig = macd.get("signal")
        macd_hist = macd.get("histogram")

        if macd_line is not None and macd_sig is not None and macd_line > macd_sig:
            score += 12
        if macd_hist is not None and macd_hist > 0:
            score += 8
            notes.append("Positive MACD histogram expansion.")

        return min(100.0, score), notes

    @staticmethod
    def _calculate_fundamental_score(quote: Dict[str, Any]) -> (float, List[str]):
        score = 0.0
        notes = []

        pe = quote.get("trailingPE")
        de = quote.get("debtToEquity")
        roe = quote.get("returnOnEquity")

        # P/E Ratio (35 points max)
        if pe is not None and pe > 0:
            if 10 <= pe <= 28:
                score += 35
                notes.append(f"Healthy P/E ratio of {pe:.1f}.")
            elif (0 < pe < 10) or (28 < pe <= 45):
                score += 20
            else:
                score += 10
        else:
            score += 20  # Default neutral score if P/E unlisted

        # Debt-to-Equity (35 points max)
        if de is not None:
            de_val = float(de)
            # Handle percentage format (e.g. 78.4% vs 0.78)
            de_ratio = de_val / 100.0 if de_val > 5.0 else de_val
            if de_ratio <= 0.6:
                score += 35
                notes.append("Conservative balance sheet with low debt exposure.")
            elif de_ratio <= 1.5:
                score += 25
            else:
                score += 10
                notes.append(f"High debt-to-equity leverage ({de_val:.1f}%).")
        else:
            score += 25

        # Return on Equity (30 points max)
        if roe is not None:
            roe_val = float(roe)
            roe_pct = roe_val * 100.0 if roe_val <= 1.0 else roe_val
            if roe_pct >= 15.0:
                score += 30
                notes.append(f"Strong profitability with ROE of {roe_pct:.1f}%.")
            elif roe_pct >= 8.0:
                score += 20
            else:
                score += 10
        else:
            score += 15

        return min(100.0, score), notes

    @staticmethod
    def _calculate_sentiment_score(sentiment: Dict[str, Any]) -> (float, List[str]):
        raw_score = sentiment.get("composite_sentiment_score", 0.0)
        # Map (-1.0 ... +1.0) to (0 ... 100)
        normalized_score = max(0.0, min(100.0, ((raw_score + 1.0) / 2.0) * 100.0))

        notes = []
        classification = sentiment.get("classification", "Neutral")
        if classification == "Bullish":
            notes.append(f"Bullish news sentiment (+{raw_score:.2f}).")
        elif classification == "Bearish":
            notes.append(f"Bearish news sentiment ({raw_score:.2f}).")
        else:
            notes.append("Neutral news sentiment profile.")

        return normalized_score, notes

    @staticmethod
    def _determine_risk_rating(quote: Dict[str, Any], tech: Dict[str, Any], composite_score: float) -> str:
        de = quote.get("debtToEquity")
        pe = quote.get("trailingPE")
        rsi = tech.get("rsi_14")

        de_ratio = (float(de) / 100.0 if float(de) > 5.0 else float(de)) if de is not None else 0.5

        if (de_ratio > 2.0) or (rsi is not None and rsi > 78) or (composite_score < 35.0) or (pe is not None and pe > 85):
            return "High"
        elif (composite_score < 65.0) or (de_ratio > 1.0) or (rsi is not None and rsi > 70):
            return "Moderate"
        return "Low"
