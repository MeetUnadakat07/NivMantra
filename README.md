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