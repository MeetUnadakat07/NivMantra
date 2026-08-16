"""
Groq API Sentiment Analyzer Module for NivMantra ML Engine.
Uses Groq (Llama-3 model) for low-latency sentiment scoring, with a heuristic fallback.
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional

from ml_engine.src.utils.exceptions import InvalidTickerError

logger = logging.getLogger(__name__)

# Try importing groq SDK
try:
    from groq import Groq
    GROQ_SDK_AVAILABLE = True
except ImportError:
    GROQ_SDK_AVAILABLE = False


class GroqSentimentAnalyzer:
    """
    Analyzes financial text feeds and computes normalized sentiment scores (-1.0 to +1.0).
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "openai/gpt-oss-120b"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model
        self.client = None

        if self.api_key and GROQ_SDK_AVAILABLE:
            try:
                self.client = Groq(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client: {str(e)}")

    def analyze_sentiment(self, ticker_symbol: str, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyzes news articles for a stock ticker and generates normalized sentiment payload.

        Args:
            ticker_symbol: Stock ticker (e.g. 'AAPL').
            articles: List of article dictionaries with 'title' and 'summary'.

        Returns:
            Dict[str, Any] containing:
            - ticker: str
            - composite_sentiment_score: float (-1.0 to +1.0)
            - classification: str ("Bullish" | "Bearish" | "Neutral")
            - confidence: float (0.0 to 1.0)
            - key_market_drivers: List[str]
            - articles_analyzed: int
            - headlines: List[Dict[str, Any]]
        """
        symbol = ticker_symbol.strip().upper()
        if not symbol:
            raise InvalidTickerError("Ticker symbol cannot be empty.")

        if not articles:
            return self._empty_sentiment_response(symbol)

        # Attempt Groq API analysis if client is available
        if self.client:
            try:
                return self._analyze_with_groq(symbol, articles)
            except Exception as e:
                logger.warning(f"Groq API call failed: {str(e)}. Falling back to lexicon analyzer.")

        # Fallback to heuristic lexicon analyzer
        return self._analyze_with_heuristic(symbol, articles)

    def _analyze_with_groq(self, symbol: str, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Uses Groq API LLM to extract JSON sentiment analysis."""
        headlines_text = "\n".join([
            f"- Title: {a.get('title')} | Summary: {a.get('summary')}"
            for a in articles[:8]
        ])

        system_prompt = (
            "You are an institutional financial sentiment analyst for NivMantra AI. "
            "Analyze the provided financial news headlines for a stock ticker and evaluate market sentiment. "
            "Respond ONLY with a valid JSON object strictly matching this format:\n"
            "{\n"
            '  "composite_sentiment_score": <float between -1.0 and +1.0>,\n'
            '  "classification": <"Bullish" | "Bearish" | "Neutral">,\n'
            '  "confidence": <float between 0.0 and 1.0>,\n'
            '  "key_market_drivers": [<list of 2 to 4 concise bullet strings>]\n'
            "}\n"
            "Do NOT include markdown formatting or extra text."
        )

        user_prompt = f"Stock Ticker: {symbol}\nFinancial News Headlines:\n{headlines_text}"

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            max_tokens=400,
            response_format={"type": "json_object"},
            reasoning_effort="low",
            include_reasoning=False
        )

        content = response.choices[0].message.content.strip()
        data = json.loads(content)

        score = float(data.get("composite_sentiment_score", 0.0))
        score = max(-1.0, min(1.0, score))  # Clamp between -1.0 and +1.0

        classification = data.get("classification")
        if classification not in ["Bullish", "Bearish", "Neutral"]:
            classification = self._determine_classification(score)

        return {
            "ticker": symbol,
            "composite_sentiment_score": round(score, 4),
            "classification": classification,
            "confidence": round(float(data.get("confidence", 0.85)), 2),
            "key_market_drivers": data.get("key_market_drivers", ["Strong news volume"]),
            "articles_analyzed": len(articles),
            "headlines": articles[:5],
            "engine": f"Groq ({self.model})"
        }

    def _analyze_with_heuristic(self, symbol: str, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Lexicon heuristic fallback when Groq API key is not supplied."""
        positive_keywords = {
            "growth", "surge", "gain", "profit", "record", "bullish", "jump",
            "upgrade", "beat", "rally", "outperform", "dividend", "revenue", "strong", "higher"
        }
        negative_keywords = {
            "drop", "fall", "loss", "decline", "bearish", "crash", "downgrade",
            "miss", "slash", "underperform", "risk", "debt", "investigation", "lawsuit", "weak", "lower"
        }

        total_pos = 0
        total_neg = 0

        for article in articles:
            text = f"{article.get('title', '')} {article.get('summary', '')}".lower()
            pos_count = sum(1 for kw in positive_keywords if kw in text)
            neg_count = sum(1 for kw in negative_keywords if kw in text)
            total_pos += pos_count
            total_neg += neg_count

        total_words = total_pos + total_neg
        if total_words == 0:
            score = 0.05  # Slight positive baseline bias for market continuity
        else:
            score = (total_pos - total_neg) / float(total_words)

        score = max(-1.0, min(1.0, round(score, 4)))
        classification = self._determine_classification(score)

        drivers = []
        if total_pos > total_neg:
            drivers.append(f"Positive momentum identified across {total_pos} news triggers.")
        elif total_neg > total_pos:
            drivers.append(f"Cautious headwinds identified across {total_neg} risk signals.")
        else:
            drivers.append("Balanced headlines with neutral market drivers.")
        drivers.append(f"Analyzed {len(articles)} headlines for asset {symbol}.")

        return {
            "ticker": symbol,
            "composite_sentiment_score": score,
            "classification": classification,
            "confidence": 0.75,
            "key_market_drivers": drivers,
            "articles_analyzed": len(articles),
            "headlines": articles[:5],
            "engine": "Lexicon Heuristic Fallback"
        }

    @staticmethod
    def _determine_classification(score: float) -> str:
        if score > 0.15:
            return "Bullish"
        elif score < -0.15:
            return "Bearish"
        return "Neutral"

    def _empty_sentiment_response(self, symbol: str) -> Dict[str, Any]:
        return {
            "ticker": symbol,
            "composite_sentiment_score": 0.0,
            "classification": "Neutral",
            "confidence": 0.50,
            "key_market_drivers": ["No current news headlines available for sentiment evaluation."],
            "articles_analyzed": 0,
            "headlines": [],
            "engine": "Default"
        }
