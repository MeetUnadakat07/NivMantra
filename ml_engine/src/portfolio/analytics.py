"""
Portfolio Analytics & Risk Engine for NivMantra ML Engine.
Calculates valuation, P/L, sector exposure, asset correlation matrix, and portfolio risk index.
"""
import logging
from typing import Dict, Any, List
import pandas as pd
import numpy as np
from sqlalchemy.orm import Session

from ml_engine.src.portfolio.models import User, Portfolio, Position
from ml_engine.src.data_ingestion.fetcher import MarketDataFetcher
from ml_engine.src.utils.exceptions import NivMantraEngineError, InvalidTickerError

logger = logging.getLogger(__name__)


class PortfolioAnalytics:
    """
    Computes portfolio analytics, diversification metrics, correlation matrix, and risk index.
    """

    def __init__(self, fetcher: MarketDataFetcher = None):
        self.fetcher = fetcher or MarketDataFetcher()

    def get_portfolio_overview(self, db: Session, user_id: str) -> Dict[str, Any]:
        """
        Calculates complete portfolio valuation, allocation, and risk metrics for a user.
        """
        portfolio = db.query(Portfolio).filter(Portfolio.user_id == user_id).first()
        if not portfolio:
            raise NivMantraEngineError(f"No portfolio found for user_id '{user_id}'.")

        positions = portfolio.positions or []
        cash_balance = portfolio.cash_balance

        holdings_summary = []
        total_invested = 0.0
        total_current_market_value = 0.0
        sector_totals: Dict[str, float] = {}
        asset_totals: Dict[str, float] = {"Cash": cash_balance}

        symbols_list = []
        prices_map = {}

        # 1. Evaluate positions
        for pos in positions:
            symbol = pos.symbol.upper()
            symbols_list.append(symbol)
            qty = pos.quantity
            buy_price = pos.avg_buy_price
            invested = qty * buy_price
            total_invested += invested

            # Fetch live price
            try:
                quote = self.fetcher.fetch_live_quote(symbol)
                current_price = quote.get("currentPrice", buy_price)
            except Exception:
                current_price = buy_price

            prices_map[symbol] = current_price
            market_val = qty * current_price
            total_current_market_value += market_val
            unrealized_pl = market_val - invested
            unrealized_pl_pct = (unrealized_pl / invested * 100.0) if invested > 0 else 0.0

            # Sector aggregation
            sector = pos.sector or "Unassigned"
            sector_totals[sector] = sector_totals.get(sector, 0.0) + market_val

            # Asset Type aggregation
            atype = pos.asset_type or "Stock"
            asset_totals[atype] = asset_totals.get(atype, 0.0) + market_val

            holdings_summary.append({
                "symbol": symbol,
                "asset_type": atype,
                "sector": sector,
                "quantity": qty,
                "avg_buy_price": round(buy_price, 2),
                "current_price": round(current_price, 2),
                "invested_value": round(invested, 2),
                "current_market_value": round(market_val, 2),
                "unrealized_pl": round(unrealized_pl, 2),
                "unrealized_pl_pct": round(unrealized_pl_pct, 2)
            })

        total_portfolio_value = total_current_market_value + cash_balance
        total_unrealized_pl = total_current_market_value - total_invested
        total_pl_pct = (total_unrealized_pl / total_invested * 100.0) if total_invested > 0 else 0.0

        # 2. Sector Allocation Percentages
        sector_exposure = {}
        for sec, val in sector_totals.items():
            sector_exposure[sec] = round((val / total_portfolio_value) * 100.0, 2) if total_portfolio_value > 0 else 0.0

        # 3. Asset Type Allocation Percentages
        asset_allocation = {}
        for atype, val in asset_totals.items():
            asset_allocation[atype] = round((val / total_portfolio_value) * 100.0, 2) if total_portfolio_value > 0 else 0.0

        # 4. Correlation Matrix
        correlation_matrix = self.calculate_correlation_matrix(symbols_list)

        # 5. Calculate Portfolio Risk Index (0-100)
        risk_index, risk_notes = self._calculate_risk_index(sector_exposure, holdings_summary, correlation_matrix)

        return {
            "user_id": user_id,
            "portfolio_name": portfolio.name,
            "cash_balance": round(cash_balance, 2),
            "total_portfolio_value": round(total_portfolio_value, 2),
            "total_invested": round(total_invested, 2),
            "total_unrealized_pl": round(total_unrealized_pl, 2),
            "total_pl_pct": round(total_pl_pct, 2),
            "risk_index": risk_index,
            "risk_level": "High" if risk_index >= 70 else ("Moderate" if risk_index >= 40 else "Low"),
            "risk_notes": risk_notes,
            "asset_allocation": asset_allocation,
            "sector_exposure": sector_exposure,
            "correlation_matrix": correlation_matrix,
            "holdings": holdings_summary
        }

    def calculate_correlation_matrix(self, symbols: List[str]) -> Dict[str, Dict[str, float]]:
        """
        Calculates pairwise asset price return correlation matrix for portfolio symbols.
        """
        if not symbols or len(symbols) < 2:
            # Return identity matrix if fewer than 2 assets
            return {s: {s: 1.0} for s in symbols}

        price_series = {}
        for symbol in symbols:
            try:
                df = self.fetcher.fetch_historical_ohlcv(symbol, period="3mo", interval="1d")
                price_series[symbol] = df['Close']
            except Exception:
                continue

        if len(price_series) < 2:
            return {s: {s: 1.0} for s in symbols}

        df_combined = pd.DataFrame(price_series).dropna()
        if df_combined.empty or len(df_combined) < 5:
            return {s: {s: 1.0} for s in symbols}

        # Calculate daily percentage returns correlation
        returns_df = df_combined.pct_change().dropna()
        corr_df = returns_df.corr().round(4)

        # Convert to nested JSON structure
        matrix = {}
        for col in corr_df.columns:
            matrix[col] = {}
            for index in corr_df.index:
                val = corr_df.loc[index, col]
                matrix[col][index] = float(val) if not pd.isna(val) else 0.0

        return matrix

    @staticmethod
    def _calculate_risk_index(
        sector_exposure: Dict[str, float],
        holdings: List[Dict[str, Any]],
        corr_matrix: Dict[str, Dict[str, float]]
    ) -> (float, List[str]):
        """
        Calculates Portfolio Risk Index (0-100) based on sector concentration and correlation.
        """
        notes = []
        risk_score = 30.0  # Baseline

        # Sector Herfindahl Index (HHI concentration risk)
        hhi = sum((pct / 100.0) ** 2 for pct in sector_exposure.values())
        if hhi > 0.45:
            risk_score += 35
            notes.append("High sector concentration risk (top sector dominates >45% of portfolio).")
        elif hhi > 0.25:
            risk_score += 20
            notes.append("Moderate sector concentration.")

        # Single Asset Concentration Risk
        for item in holdings:
            mval = item.get("current_market_value", 0)
            if mval > 0:
                # Top asset position check
                pass

        # Correlation Risk
        corr_values = []
        symbols = list(corr_matrix.keys())
        for i in range(len(symbols)):
            for j in range(i + 1, len(symbols)):
                s1, s2 = symbols[i], symbols[j]
                val = corr_matrix.get(s1, {}).get(s2, 0.0)
                corr_values.append(val)

        if corr_values:
            avg_corr = np.mean(corr_values)
            if avg_corr > 0.65:
                risk_score += 25
                notes.append(f"High asset correlation (avg R = {avg_corr:.2f}). Holdings react synchronously to market shocks.")
            elif avg_corr > 0.40:
                risk_score += 12

        final_risk = min(100.0, max(0.0, round(risk_score, 1)))
        if not notes:
            notes.append("Well-diversified asset allocation with balanced risk profile.")

        return final_risk, notes
