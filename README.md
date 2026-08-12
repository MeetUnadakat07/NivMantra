# NivMantra (FinGrowAI)

**AI-powered multi-asset portfolio intelligence and stock market analyzer for retail investors.**

NivMantra combines live market data, technical analysis, LLM-driven news sentiment, and a multi-factor recommendation engine into a single platform — backed by a FastAPI service and a React dashboard.

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.14x-009688)
![React](https://img.shields.io/badge/React-18-61DAFB)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Clone the repository](#1-clone-the-repository)
  - [2. Configure environment variables](#2-configure-environment-variables)
  - [3. Backend & ML engine setup](#3-backend--ml-engine-setup)
  - [4. Frontend setup](#4-frontend-setup)
- [Running Tests](#running-tests)
- [API Reference](#api-reference)
- [Environment Variables](#environment-variables)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

NivMantra ingests live and historical market data, computes standard technical indicators, scores real-time news sentiment with an LLM (Groq / Llama-3), and blends all three signals into a ranked stock screener. A portfolio module tracks user positions and trade history, and an AI "trading mentor" generates behavioral coaching notes from that history. A strategy backtester lets users validate rule-based trading strategies against historical data.

The system is organized as three independently runnable components in a single repository:

| Component | Description |
|---|---|
| `ml_engine/` | Core Python engine — data ingestion, technical indicators, sentiment analysis, recommendation/screener, portfolio analytics, and backtesting. |
| `backend/` | FastAPI application that exposes the ML engine over a REST API, plus authentication (JWT) and user/portfolio persistence. |
| `frontend/` | React (Vite + Tailwind) dashboard that consumes the backend API. |

## Features

- **Market Data Ingestion** — live quotes, fundamentals (P/E, ROE, Debt-to-Equity, 52-week range), and historical OHLCV candles via `yfinance`, with retry/backoff on rate limits.
- **Technical Indicators** — SMA (20/50/200), RSI (14, Wilder's smoothing), MACD (12/26/9), Bollinger Bands (20, ±2σ).
- **Sentiment Engine** — aggregates recent news headlines and scores sentiment using the Groq API (Llama-3), with a rule-based lexicon fallback when no API key is configured.
- **Multi-Factor Stock Screener** — ranks symbols using a weighted blend of technicals (40%), fundamentals (30%), and sentiment (30%), with risk ratings and human-readable conviction notes.
- **Portfolio Intelligence** — tracks positions, trade history, and computes portfolio-level analytics.
- **AI Trading Mentor** — generates behavioral coaching feedback based on a user's trading history.
- **Strategy Backtester** — runs rule-based strategies against historical price data.
- **JWT Authentication** — signup/login with bcrypt password hashing (SHA-256 pre-digest to avoid the 72-byte bcrypt truncation limit).
- **React Dashboard** — market view, portfolio hub, sentiment widget, stock screener, and strategy backtester UI.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, SQLite, PyJWT, bcrypt, Pydantic
- **ML Engine:** pandas, numpy, yfinance, Groq SDK, pytest
- **Frontend:** React 18, Vite, Tailwind CSS, Chart.js, Axios
- **Testing:** pytest (backend + ml_engine)

## Project Structure

```
IPD/
├── backend/                          # FastAPI application server
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── endpoints.py          # Market, sentiment, screener, portfolio, mentor, backtest routes
│   │   │   └── auth.py               # Signup / login / current-user routes
│   │   ├── core/
│   │   │   ├── config.py             # App settings & CORS origins
│   │   │   └── security.py           # Password hashing & JWT utilities
│   │   └── main.py                   # FastAPI entry point
│   ├── tests/                        # API integration tests
│   └── requirements.txt
├── ml_engine/                        # Core Python ML & data engine
│   ├── src/
│   │   ├── data_ingestion/fetcher.py         # Live quotes & OHLCV via yfinance
│   │   ├── technical_analysis/indicators.py  # SMA, RSI, MACD, Bollinger Bands
│   │   ├── sentiment/                        # News fetcher + Groq/lexicon sentiment analyzer
│   │   ├── recommendation/screener.py        # Multi-factor stock screener
│   │   ├── portfolio/                        # DB models, analytics, AI trading mentor
│   │   ├── backtest/                         # Strategy backtester
│   │   └── utils/exceptions.py
│   ├── tests/                        # Unit tests for each module
│   ├── run_demo.py                   # CLI demo script
│   └── requirements.txt
├── frontend/                         # React + Vite dashboard
│   ├── src/
│   │   ├── components/               # MarketDashboard, PortfolioHub, SentimentWidget, etc.
│   │   ├── pages/                    # Login, SignUp
│   │   ├── services/api.js           # API client
│   │   └── App.jsx / main.jsx
│   ├── package.json
│   └── vite.config.js
├── docs/                             # Project report, presentation, and handover notes
├── conftest.py                       # Shared pytest config (test env defaults)
├── .env.example                      # Template for required environment variables
├── .gitignore
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- A [Groq API key](https://console.groq.com) (optional — the sentiment engine falls back to a lexicon-based analyzer if omitted)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Then edit `.env` and set:
- `GROQ_API_KEY` — your Groq API key (optional, enables LLM sentiment/mentor features)
- `JWT_SECRET_KEY` — a strong random secret, e.g. generate one with:
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```

> The backend will refuse to start if `JWT_SECRET_KEY` is not set — this is intentional so a real deployment never falls back to a shared default secret.

### 3. Backend & ML engine setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r ml_engine/requirements.txt
pip install -r backend/requirements.txt

# Launch the API server (from the project root)
uvicorn backend.app.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs`.

Optional — run the CLI demo of the ML engine directly:
```bash
python ml_engine/run_demo.py AAPL RELIANCE.NS TSLA
```

### 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173` and is pre-configured to proxy API calls to `http://localhost:8000`.

For a production build:
```bash
npm run build
```
The FastAPI server automatically serves `frontend/dist` if it exists.

## Running Tests

From the project root (with the virtual environment active):

```bash
pytest ml_engine/tests
pytest backend/tests
```

`conftest.py` at the repository root sets safe default environment variables for the test session, so tests run without needing a real `.env` file.

## API Reference

All routes are prefixed with `/api/v1`. Full interactive documentation (Swagger UI) is available at `/docs` once the server is running.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/auth/signup` | Register a new user |
| `POST` | `/auth/login` | Log in and receive a JWT |
| `GET` | `/auth/me` | Get the current authenticated user |
| `GET` | `/market/quote/{symbol}` | Live quote & fundamental metrics |
| `GET` | `/market/ohlcv/{symbol}` | Historical OHLCV candles |
| `GET` | `/market/indicators/{symbol}` | Calculated technical indicators |
| `GET` | `/sentiment/{symbol}` | Real-time news + LLM sentiment analysis |
| `POST` | `/recommendations/screen` | Multi-factor stock screener |
| `GET` | `/portfolio/{user_id}` | Portfolio analytics & risk breakdown |
| `GET` | `/mentor/coaching/{user_id}` | AI trading mentor coaching notes |
| `POST` | `/backtest/run` | Run a historical strategy backtest |

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | No | Enables LLM-based sentiment analysis and the AI trading mentor. Falls back to a rule-based lexicon if unset. |
| `JWT_SECRET_KEY` | **Yes** | Secret used to sign JWT auth tokens. The app will not start without it. |
| `NIVMANTRA_DB_PATH` | No | SQLAlchemy database URL. Defaults to a local SQLite file (`sqlite:///./nivmantra.db`). |

## Roadmap

- [x] Phase 1 — Market data ingestion & technical indicators
- [x] Phase 2 — Real-time news sentiment engine
- [x] Phase 3 — Multi-factor stock screener & recommendations
- [x] Phase 4 — Portfolio intelligence & AI trading mentor
- [ ] Deployment guide (Docker / cloud hosting)
- [ ] CI pipeline (GitHub Actions) for automated tests on push

See [`docs/PROJECT_HANDOVER.md`](docs/PROJECT_HANDOVER.md) for detailed phase-by-phase implementation notes, and [`docs/`](docs/) for the full project report and presentation.

## Contributing

1. Fork the repository and create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and add/update tests where relevant
3. Run the test suite (`pytest ml_engine/tests backend/tests`) before opening a PR
4. Open a pull request describing the change

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.
#   N i v M a n t r a  
 