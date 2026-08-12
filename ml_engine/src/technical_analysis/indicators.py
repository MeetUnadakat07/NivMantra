"""
Technical Indicators Engine for NivMantra ML Engine.
Calculates SMA (20, 50, 200), RSI (14), MACD (12, 26, 9), and Bollinger Bands.
"""
import logging
from typing import Dict, Any
import numpy as np
import pandas as pd

from ml_engine.src.utils.exceptions import InsufficientDataError

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """
    Computes technical analysis indicators on OHLCV price series.
    """

    @staticmethod
    def calculate_sma(series: pd.Series, period: int) -> pd.Series:
        """Calculates Simple Moving Average (SMA)."""
        return series.rolling(window=period, min_periods=1).mean()

    @staticmethod
    def calculate_ema(series: pd.Series, period: int) -> pd.Series:
        """Calculates Exponential Moving Average (EMA)."""
        return series.ewm(span=period, adjust=False).mean()

    @staticmethod
    def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculates Relative Strength Index (RSI).
        Uses Wilder's Exponential Smoothing technique.
        """
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -1 * delta.clip(upper=0)

        # Initial average gain/loss
        avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()

        # Handle zero loss case to prevent division by zero
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))

        # If avg_loss is 0 and avg_gain > 0, RSI is 100; if both 0, RSI is 50
        rsi = rsi.fillna(100.0)
        rsi.loc[(avg_gain == 0) & (avg_loss == 0)] = 50.0

        return rsi

    @staticmethod
    def calculate_macd(
        series: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Dict[str, pd.Series]:
        """
        Calculates Moving Average Convergence Divergence (MACD).

        Returns:
            Dict containing 'macd_line', 'signal_line', and 'histogram' pd.Series.
        """
        ema_fast = TechnicalIndicators.calculate_ema(series, fast_period)
        ema_slow = TechnicalIndicators.calculate_ema(series, slow_period)

        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.calculate_ema(macd_line, signal_period)
        histogram = macd_line - signal_line

        return {
            "macd_line": macd_line,
            "signal_line": signal_line,
            "histogram": histogram,
        }

    @staticmethod
    def calculate_bollinger_bands(
        series: pd.Series,
        period: int = 20,
        num_std: float = 2.0
    ) -> Dict[str, pd.Series]:
        """
        Calculates Bollinger Bands.

        Returns:
            Dict containing 'middle_band', 'upper_band', and 'lower_band'.
        """
        middle_band = TechnicalIndicators.calculate_sma(series, period)
        rolling_std = series.rolling(window=period, min_periods=1).std().fillna(0.0)
        upper_band = middle_band + (rolling_std * num_std)
        lower_band = middle_band - (rolling_std * num_std)

        return {
            "middle_band": middle_band,
            "upper_band": upper_band,
            "lower_band": lower_band,
        }


    @classmethod
    def compute_all_indicators(cls, df: pd.DataFrame) -> pd.DataFrame:
        """
        Appends technical indicators to an OHLCV DataFrame.

        Required input columns: ['Close']

        Appends columns:
        - SMA_20, SMA_50, SMA_200
        - RSI_14
        - MACD_Line, MACD_Signal, MACD_Hist
        - BB_Upper, BB_Middle, BB_Lower

        Returns:
            pd.DataFrame: Original DataFrame enriched with technical indicator series.
        """
        if df.empty or 'Close' not in df.columns:
            raise InsufficientDataError("DataFrame must contain a non-empty 'Close' price column.")

        if len(df) < 14:
            raise InsufficientDataError(f"Minimum 14 data points required for indicator calculation, got {len(df)}.")

        result_df = df.copy()
        close = result_df['Close']

        # SMAs
        result_df['SMA_20'] = cls.calculate_sma(close, 20)
        result_df['SMA_50'] = cls.calculate_sma(close, 50)
        result_df['SMA_200'] = cls.calculate_sma(close, 200)

        # RSI
        result_df['RSI_14'] = cls.calculate_rsi(close, 14)

        # MACD
        macd_dict = cls.calculate_macd(close, fast_period=12, slow_period=26, signal_period=9)
        result_df['MACD_Line'] = macd_dict['macd_line']
        result_df['MACD_Signal'] = macd_dict['signal_line']
        result_df['MACD_Hist'] = macd_dict['histogram']

        # Bollinger Bands
        bb_dict = cls.calculate_bollinger_bands(close, period=20, num_std=2.0)
        result_df['BB_Upper'] = bb_dict['upper_band']
        result_df['BB_Middle'] = bb_dict['middle_band']
        result_df['BB_Lower'] = bb_dict['lower_band']

        return result_df

    @classmethod
    def extract_latest_summary(cls, df_with_indicators: pd.DataFrame) -> Dict[str, Any]:
        """
        Extracts the most recent scalar values of indicators for API payloads.
        """
        if df_with_indicators.empty:
            raise InsufficientDataError("DataFrame is empty.")

        latest = df_with_indicators.iloc[-1]

        def sanitize(val):
            if pd.isna(val) or val is None:
                return None
            return float(round(val, 4))

        return {
            "as_of": str(latest.name),
            "close": sanitize(latest.get('Close')),
            "sma_20": sanitize(latest.get('SMA_20')),
            "sma_50": sanitize(latest.get('SMA_50')),
            "sma_200": sanitize(latest.get('SMA_200')),
            "rsi_14": sanitize(latest.get('RSI_14')),
            "macd": {
                "line": sanitize(latest.get('MACD_Line')),
                "signal": sanitize(latest.get('MACD_Signal')),
                "histogram": sanitize(latest.get('MACD_Hist')),
            },
            "bollinger_bands": {
                "upper": sanitize(latest.get('BB_Upper')),
                "middle": sanitize(latest.get('BB_Middle')),
                "lower": sanitize(latest.get('BB_Lower')),
            }
        }
