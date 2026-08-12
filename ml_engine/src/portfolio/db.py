"""
SQLite Database connection and session management for NivMantra.
"""
import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from ml_engine.src.portfolio.models import Base, User, Portfolio, Position, TradeLog

DB_PATH = os.getenv("NIVMANTRA_DB_PATH", "sqlite:///./nivmantra.db")
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initializes database tables."""
    Base.metadata.create_all(bind=engine)


def seed_demo_data(user_id: str = "demo_user_101"):
    """
    Seeds a realistic demo user portfolio with positions and trade history for testing & demo.
    """
    init_db()
    db: Session = SessionLocal()
    try:
        user_email = f"{user_id}@nivmantra.ai"
        existing_user = db.query(User).filter((User.id == user_id) | (User.email == user_email)).first()
        if existing_user:
            return  # Demo user already exists

        # 1. Create User
        user = User(
            id=user_id,
            email=user_email,
            name="Rahul Sharma"
        )
        db.add(user)


        # 2. Create Portfolio
        portfolio = Portfolio(
            id=f"port_{user_id}",
            user_id=user_id,
            name="Primary Growth Portfolio",
            cash_balance=15000.0
        )
        db.add(portfolio)

        # 3. Add Positions (Multi-Asset: Equities & Crypto)
        positions = [
            Position(id=f"pos_{user_id}_1", portfolio_id=portfolio.id, symbol="AAPL", asset_type="Stock", quantity=25, avg_buy_price=180.0, sector="Technology"),
            Position(id=f"pos_{user_id}_2", portfolio_id=portfolio.id, symbol="TSLA", asset_type="Stock", quantity=15, avg_buy_price=240.0, sector="Consumer Cyclical"),
            Position(id=f"pos_{user_id}_3", portfolio_id=portfolio.id, symbol="MSFT", asset_type="Stock", quantity=10, avg_buy_price=390.0, sector="Technology"),
            Position(id=f"pos_{user_id}_4", portfolio_id=portfolio.id, symbol="RELIANCE.NS", asset_type="Stock", quantity=50, avg_buy_price=1250.0, sector="Energy"),
        ]
        db.add_all(positions)

        # 4. Add Trade Logs (Simulating behavioral patterns: Panic sell, FOMO buy)
        now = datetime.utcnow()
        trade_logs = [
            TradeLog(
                id=f"trade_{user_id}_1",
                user_id=user_id,
                symbol="TSLA",
                action="BUY",
                quantity=15,
                price=240.0,
                timestamp=now - timedelta(days=12),
                trade_note="FOMO buy after seeing 3-day rally news headline"
            ),
            TradeLog(
                id=f"trade_{user_id}_2",
                user_id=user_id,
                symbol="NVDA",
                action="SELL",
                quantity=10,
                price=110.0,
                timestamp=now - timedelta(days=4),
                trade_note="Panic sell after stock dropped 4% in morning session"
            ),
            TradeLog(
                id=f"trade_{user_id}_3",
                user_id=user_id,
                symbol="NVDA",
                action="SELL",
                quantity=10,
                price=105.0,
                timestamp=now - timedelta(days=3),
                trade_note="Liquidated remaining NVDA position on panic down-day"
            ),
            TradeLog(
                id=f"trade_{user_id}_4",
                user_id=user_id,
                symbol="AAPL",
                action="BUY",
                quantity=25,
                price=180.0,
                timestamp=now - timedelta(days=2),
                trade_note="Standard accumulation buy"
            ),
        ]
        db.add_all(trade_logs)

        db.commit()
    finally:
        db.close()
