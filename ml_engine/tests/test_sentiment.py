"""
Unit tests for NewsFetcher and GroqSentimentAnalyzer.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from ml_engine.src.sentiment.news_fetcher import NewsFetcher
from ml_engine.src.sentiment.sentiment_analyzer import GroqSentimentAnalyzer
from ml_engine.src.utils.exceptions import InvalidTickerError


@pytest.fixture
def news_fetcher():
    return NewsFetcher()


@pytest.fixture
def analyzer():
    return GroqSentimentAnalyzer()


def test_fetch_stock_news_valid(news_fetcher):
    """Test news fetching returns a list of dictionaries with expected keys."""
    articles = news_fetcher.fetch_stock_news("AAPL", limit=5)
    assert isinstance(articles, list)
    assert len(articles) > 0
    for article in articles:
        assert "title" in article
        assert "publisher" in article
        assert "summary" in article


def test_fetch_stock_news_empty_symbol(news_fetcher):
    """Test empty symbol raises InvalidTickerError."""
    with pytest.raises(InvalidTickerError):
        news_fetcher.fetch_stock_news("   ")


def test_sentiment_analysis_structure(analyzer):
    """Test sentiment analysis payload format and score range."""
    sample_articles = [
        {"title": "Company reports record quarterly revenue growth", "summary": "Profits beat analyst expectations significantly.", "publisher": "Bloomberg"},
        {"title": "Stock rallies as market confidence rises", "summary": "Investor sentiment turns strongly positive.", "publisher": "Reuters"}
    ]
    result = analyzer.analyze_sentiment("AAPL", sample_articles)
    assert result["ticker"] == "AAPL"
    assert -1.0 <= result["composite_sentiment_score"] <= 1.0
    assert result["classification"] in ["Bullish", "Bearish", "Neutral"]
    assert 0.0 <= result["confidence"] <= 1.0
    assert isinstance(result["key_market_drivers"], list)
    assert result["articles_analyzed"] == 2
    assert result["classification"] == "Bullish"


def test_bearish_sentiment_classification(analyzer):
    """Test bearish text triggers Bearish classification."""
    bearish_articles = [
        {"title": "Company reports severe quarterly loss and sales decline", "summary": "Investigative probe launched into financial fraud.", "publisher": "WSJ"},
        {"title": "Stock crashes following credit rating downgrade", "summary": "Massive debt defaults threaten ongoing operations.", "publisher": "CNBC"}
    ]
    result = analyzer.analyze_sentiment("TSLA", bearish_articles)
    assert result["classification"] == "Bearish"
    assert result["composite_sentiment_score"] < -0.15
