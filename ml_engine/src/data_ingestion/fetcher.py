"""
Market Data Fetcher Module for NivMantra ML Engine.
Uses yfinance to fetch real-time quotes, fundamental metrics, and historical OHLCV records.
"""
import logging
from typing import Dict, Any, Optional
import pandas as pd
import yfinance as yf

from ml_engine.src.utils.exceptions import (
    MarketDataFetchError,
    InvalidTickerError,
    InsufficientDataError,
    retry_with_backoff,
)

logger = logging.getLogger(__name__)


class MarketDataFetcher:
    """
    Ingests live stock quotes, fundamental data, and historical OHLCV data.
    Supports automatic resolution for Indian Stock Exchange (NSE) tickers (.NS).
    """

    INDIAN_NSE_TICKERS = {
        "RELIANCE", "TATASTEEL", "INFY", "HDFCBANK", "TCS", "WIPRO", "ICICIBANK",
        "SBIN", "BHARTIARTL", "LT", "ITC", "AXISBANK", "KOTAKBANK", "MARUTI",
        "SUNPHARMA", "ASIANPAINT", "TITAN", "BAJFINANCE", "BAJAJFINSV", "ULTRACEMCO",
        "TATAMOTORS", "NTPC", "POWERGRID", "ONGC", "COALINDIA", "HINDUNILVR", "ADANIENT"
    }

    US_TECH_TICKERS = {
        "AAPL", "MSFT", "TSLA", "NVDA", "GOOGL", "GOOG", "AMZN", "META", "AMD",
        "NFLX", "INTC", "QCOM", "AVGO", "CSCO", "PYPL", "DIS", "BA", "IBM"
    }

    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    @classmethod
    def resolve_ticker_symbol(cls, symbol: str) -> str:
        """
        Formats asset symbol for market querying. Auto-appends '.NS' for Indian tickers.
        """
        sym = symbol.strip().upper()
        if not sym:
            return sym

        if "." in sym or "-" in sym:
            return sym

        if sym in cls.INDIAN_NSE_TICKERS:
            return f"{sym}.NS"

        if sym in cls.US_TECH_TICKERS:
            return sym

        # Fallback: if single word ticker without dot, try NSE suffix default for Indian user context
        return f"{sym}.NS"

    @retry_with_backoff(max_retries=3, initial_delay=1.0)
    def fetch_historical_ohlcv(
        self,
        ticker_symbol: str,
        period: str = "1y",
        interval: str = "1d",
        start: Optional[str] = None,
        end: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Fetches historical OHLCV data for a given ticker symbol.
        """
        raw_symbol = ticker_symbol.strip().upper()
        if not raw_symbol:
            raise InvalidTickerError("Ticker symbol cannot be empty.")

        symbol = self.resolve_ticker_symbol(raw_symbol)

        try:
            ticker = yf.Ticker(symbol)
            if start and end:
                df = ticker.history(start=start, end=end, interval=interval)
            else:
                df = ticker.history(period=period, interval=interval)

            if df.empty and symbol != raw_symbol:
                # Retry with original raw symbol if .NS suffix failed
                symbol = raw_symbol
                ticker = yf.Ticker(symbol)
                df = ticker.history(period=period, interval=interval)

            if df.empty:
                raise InvalidTickerError(f"No historical data returned for ticker '{raw_symbol}'. Invalid symbol or delisted asset.")


            # Standardize columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [c for c in required_cols if c not in df.columns]
            if missing_cols:
                raise MarketDataFetchError(f"Missing expected OHLCV columns {missing_cols} for '{symbol}'.")

            df = df[required_cols].copy()
            df.dropna(subset=['Close'], inplace=True)
            df.sort_index(inplace=True)

            if len(df) < 5:
                raise InsufficientDataError(f"Insufficient data points ({len(df)}) returned for '{symbol}'.")

            logger.info(f"Successfully fetched {len(df)} candles for {symbol} (period={period}, interval={interval})")
            return df

        except (InvalidTickerError, InsufficientDataError):
            raise
        except Exception as e:
            raise MarketDataFetchError(f"Failed to fetch market data for symbol '{symbol}': {str(e)}") from e

    @retry_with_backoff(max_retries=3, initial_delay=1.0)
    def fetch_live_quote(self, ticker_symbol: str) -> Dict[str, Any]:
        """
        Fetches fundamental metrics and current quote summary for a given ticker.
        """
        raw_symbol = ticker_symbol.strip().upper()
        if not raw_symbol:
            raise InvalidTickerError("Ticker symbol cannot be empty.")

        symbol = self.resolve_ticker_symbol(raw_symbol)

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info or {}
            fast_info = getattr(ticker, 'fast_info', {})

            current_price = (
                info.get('currentPrice')
                or info.get('regularMarketPrice')
                or fast_info.get('last_price')
                or fast_info.get('previous_close')
            )

            # Check if yfinance fast_info returned empty for .NS suffix
            if current_price is None and symbol != raw_symbol:
                symbol = raw_symbol
                ticker = yf.Ticker(symbol)
                info = ticker.info or {}
                fast_info = getattr(ticker, 'fast_info', {})
                current_price = (
                    info.get('currentPrice')
                    or info.get('regularMarketPrice')
                    or fast_info.get('last_price')
                    or fast_info.get('previous_close')
                )

            currency = info.get("currency")
            if not currency or symbol.endswith(".NS"):
                currency = "INR" if symbol.endswith(".NS") or raw_symbol in self.INDIAN_NSE_TICKERS else "USD"

            quote_data = {
                "symbol": raw_symbol,
                "resolved_symbol": symbol,
                "shortName": info.get("shortName") or info.get("longName") or raw_symbol,
                "currency": currency,
                "currentPrice": current_price,
                "previousClose": info.get("previousClose") or fast_info.get("previous_close"),
                "open": info.get("open") or fast_info.get("open"),
                "dayLow": info.get("dayLow") or fast_info.get("day_low"),
                "dayHigh": info.get("dayHigh") or fast_info.get("day_high"),
                "volume": info.get("volume") or fast_info.get("last_volume"),
                "marketCap": info.get("marketCap") or fast_info.get("market_cap"),
                "trailingPE": info.get("trailingPE"),
                "forwardPE": info.get("forwardPE"),
                "priceToBook": info.get("priceToBook"),
                "debtToEquity": info.get("debtToEquity"),
                "returnOnEquity": info.get("returnOnEquity"),
                "fiftyTwoWeekHigh": info.get("fiftyTwoWeekHigh") or fast_info.get("year_high"),
                "fiftyTwoWeekLow": info.get("fiftyTwoWeekLow") or fast_info.get("year_low"),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
            }


            if current_price is None:
                # If currentPrice is still None, try fetching recent 1-day history
                hist = ticker.history(period="5d")
                if not hist.empty:
                    latest_close = float(hist['Close'].iloc[-1])
                    quote_data["currentPrice"] = latest_close
                    quote_data["previousClose"] = float(hist['Close'].iloc[-2]) if len(hist) > 1 else latest_close
                else:
                    raise MarketDataFetchError(f"Unable to resolve current price for ticker '{symbol}'.")

            return quote_data

        except MarketDataFetchError:
            raise
        except Exception as e:
            raise MarketDataFetchError(f"Failed to fetch live quote for '{symbol}': {str(e)}") from e
