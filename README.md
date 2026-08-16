# NivMantra

**AI-powered multi-asset portfolio intelligence and stock market analyzer for retail investors.**

NivMantra turns raw market data into decision-ready insight: it screens stocks using a blend of technical indicators, company fundamentals, and LLM-driven news sentiment, tracks a user's live portfolio risk and diversification, coaches users on their own trading behavior, and lets them backtest a strategy before risking real capital.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Backend & ML Engine Setup](#2-backend--ml-engine-setup)
  - [3. Environment Variables](#3-environment-variables)
  - [4. Frontend Setup](#4-frontend-setup)
  - [5. Run the App](#5-run-the-app)
- [Running Tests](#running-tests)
- [API Reference](#api-reference)
- [Roadmap](#roadmap)
- [License](#license)

## Features

- **Market Data Ingestion** — Live quotes, fundamental metrics (P/E, Debt-to-Equity, ROE, 52-week High/Low), and historical OHLCV candles via `yfinance`, with exponential backoff retries for rate limits and invalid symbols.
- **Technical Analysis Engine** — SMA (20/50/200), RSI (14, Wilder's smoothing), MACD (12/26/9), and Bollinger Bands (20-period, ±2σ).
- **Real-Time Sentiment Engine** — Aggregates news headlines per ticker and scores sentiment with the Groq LLM (`openai/gpt-oss-120b`), falling back to a lexicon-based scorer if the API is unavailable.
- **Multi-Factor Recommendation Engine** — Screens and ranks tickers by weighting technicals (40%), fundamentals (30%), and sentiment (30%) into a single risk-rated, human-readable conviction note.
- **Portfolio Analytics** — Per-user valuation, P/L, sector exposure, asset correlation matrix, and a composite risk index.
- **AI Trading Mentor** — Reviews a user's trade history for behavioral/emotional patterns (overtrading, revenge trading, poor risk sizing) and delivers LLM-generated coaching.
- **Strategy Backtester** — Simulates rule-based entry/exit strategies against historical data and reports Win Rate, Max Drawdown, Total Return, and Sharpe Ratio.
- **Authentication** — JWT-based signup/login with hashed passwords (bcrypt) and protected routes.
- **React Dashboard** — Market Dashboard, Portfolio Hub, Stock Screener, Strategy Backtester, and Sentiment Widget, built with React, Vite, Tailwind CSS, and Chart.js.

## Architecture

```
┌─────────────────┐        REST (JWT)        ┌──────────────────────┐
│  React Frontend  │  ─────────────────────▶  │   FastAPI Backend     │
│  (Vite + Tailwind)│  ◀─────────────────────  │  /api/v1/*            │
└─────────────────┘                           └──────────┬───────────┘
                                                          │
                                                          ▼
                                              ┌────────────────────────┐
                                              │      ML Engine          │
                                              │  ─ Data Ingestion (yfinance)
                                              │  ─ Technical Indicators
                                              │  ─ Sentiment (Groq LLM)
                                              │  ─ Recommendation Screener
                                              │  ─ Portfolio Analytics
                                              │  ─ AI Trading Mentor
                                              │  ─ Backtester
                                              └───────────┬────────────┘
                                                          ▼
                                              ┌────────────────────────┐
                                              │   SQLite (SQLAlchemy)   │
                                              │ Users · Portfolios ·    │
                                              │ Positions · Trade Logs  │
                                              └────────────────────────┘
```

The backend is a thin FastAPI layer over a standalone `ml_engine` package — every quantitative and AI component (indicators, screener, sentiment, mentor, backtester) is a plain Python module that can be tested, imported, and reused independently of the API.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS, Chart.js, Axios, Lucide Icons |
| Backend API | FastAPI, Uvicorn, Pydantic |
| ML / Data Engine | Python, pandas, NumPy, yfinance |
| AI / LLM | Groq API (`openai/gpt-oss-120b`) |
| Auth | JWT (`python-jose`), bcrypt (`passlib`) |
| Database | SQLite via SQLAlchemy ORM |
| Testing | Pytest |

## Project Structure

```
NivMantra/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── auth.py         # Signup, login, JWT session endpoints
│   │   │   └── endpoints.py    # Market, sentiment, screener, portfolio, mentor, backtest endpoints
│   │   ├── core/
│   │   │   ├── config.py       # App settings & CORS
│   │   │   └── security.py     # Password hashing & JWT helpers
│   │   └── main.py             # FastAPI entry point
│   └── tests/                  # API integration tests
├── ml_engine/
│   ├── src/
│   │   ├── data_ingestion/     # MarketDataFetcher (yfinance)
│   │   ├── technical_analysis/ # SMA, RSI, MACD, Bollinger Bands
│   │   ├── sentiment/          # News fetcher + Groq sentiment analyzer
│   │   ├── recommendation/     # Multi-factor stock screener
│   │   ├── portfolio/          # DB models, analytics, AI mentor
│   │   ├── backtest/           # Strategy parser & backtesting engine
│   │   └── utils/               # Shared exceptions & retry logic
│   └── tests/                  # ML engine unit tests
├── frontend/
│   └── src/
│       ├── components/         # MarketDashboard, PortfolioHub, StockScreenerUI, StrategyBacktesterUI, SentimentWidget
│       ├── pages/               # Login, SignUp
│       └── services/            # API client
├── docs/                       # Project report & handover notes
├── .env.example
└── conftest.py
```

## Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **Git**
- A free [Groq API key](https://console.groq.com) (used for sentiment analysis & the AI mentor — the app runs without one, using the lexicon fallback for sentiment)

### 1. Clone the Repository

```bash
git clone https://github.com/MeetUnadakat07/NivMantra.git
cd NivMantra
```

### 2. Backend & ML Engine Setup

Create and activate a virtual environment, then install dependencies for both the backend and the ML engine.

```bash
# Create a virtual environment
python -m venv venv

# Activate it
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
pip install -r ml_engine/requirements.txt
```

### 3. Environment Variables

Copy the example env file and fill in your own values.

```bash
cp .env.example .env
```

```env
# --- Groq API (LLM sentiment analysis & AI portfolio mentor) ---
GROQ_API_KEY=your_groq_api_key_here

# --- Auth / JWT ---
JWT_SECRET_KEY=generate_a_strong_random_value

# --- Database (defaults to local SQLite if omitted) ---
NIVMANTRA_DB_PATH=sqlite:///./nivmantra.db
```

Generate a strong `JWT_SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Frontend Setup

In a separate terminal:

```bash
cd frontend
npm install
```

### 5. Run the App

**Start the backend API** (from the project root, with the virtual environment activated):

```bash
uvicorn backend.app.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs`.

**Start the frontend dev server** (in the `frontend/` directory):

```bash
npm run dev
```

The app will be available at `http://localhost:5173`.

> To serve the frontend from the backend instead of running two servers, build it first with `npm run build` inside `frontend/` — FastAPI will automatically serve the production build from `frontend/dist` at `http://localhost:8000`.

## Running Tests

```bash
# ML engine unit tests
pytest ml_engine/tests

# Backend API integration tests
pytest backend/tests

# Full suite from the project root
pytest
```

## API Reference

Full interactive documentation (Swagger UI) is available at `/docs` once the backend is running. Core endpoints:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/signup` | Register a new user |
| POST | `/api/v1/auth/login` | Authenticate and receive a JWT |
| GET | `/api/v1/auth/me` | Get the current authenticated user's profile |
| GET | `/api/v1/health` | System health check |
| GET | `/api/v1/market/quote/{symbol}` | Live quote & fundamental metrics |
| GET | `/api/v1/market/ohlcv/{symbol}` | Historical OHLCV candles |
| GET | `/api/v1/market/indicators/{symbol}` | Calculated technical indicators |
| GET | `/api/v1/sentiment/{symbol}` | Real-time news + LLM sentiment analysis |
| POST | `/api/v1/recommendations/screen` | Multi-factor stock screening & ranking |
| GET | `/api/v1/portfolio/{user_id}` | Portfolio analytics & risk breakdown |
| GET | `/api/v1/mentor/coaching/{user_id}` | AI trading mentor behavioral coaching |
| POST | `/api/v1/backtest/run` | Run a historical strategy backtest |

## Roadmap

- **Payment gateway integration** for live buy/sell trade execution, moving beyond simulated/paper positions.
- **Multi-asset diversification** — expanding coverage beyond equities to mutual funds, ETFs, commodities, and the IPO market.
- Deeper portfolio-level risk analytics as the multi-asset surface grows.

## License

Distributed under the MIT License. See [`LICENSE`](./LICENSE) for details.