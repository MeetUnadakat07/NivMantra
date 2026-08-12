# NivMantra (FinGrowAI) - Project State & Architecture Handover

## Project Overview
NivMantra is an AI-powered multi-asset portfolio intelligence platform using FastAPI, Python ML services, yfinance, and Groq API (Llama-3/FinBERT)[cite: 1, 2].

## Completed & Verified Phases (22/22 Pytest Suite Passing)
1. Phase 1 (Data Ingestion & Market Technicals):
   - `ml_engine/src/data/fetcher.py`: Fetches quotes, fundamentals, and OHLCV data with backoff retries[cite: 1, 2].
   - `ml_engine/src/indicators/indicators.py`: Calculates SMA (20, 50, 200), RSI (14), MACD, and Bollinger Bands[cite: 1, 2].
   - `backend/app/api/v1/endpoints.py`: REST endpoints for market quotes, OHLCV, and technicals[cite: 1, 2].

2. Phase 2 (Real-Time Sentiment Engine):
   - `ml_engine/src/sentiment/news_fetcher.py`: News headline aggregator[cite: 1, 2].
   - `ml_engine/src/sentiment/sentiment_analyzer.py`: Groq API (llama-3.3-70b) sentiment analyzer returning composite scores (-1.0 to +1.0) with a lexicon fallback engine[cite: 1, 2].
   - Endpoint: `GET /api/v1/sentiment/{symbol}`[cite: 1, 2].

3. Phase 3 (Multi-Factor Recommendation Engine):
   - `ml_engine/src/recommendation/screener.py`: Multi-factor stock screener weighing Technicals (40%), Fundamentals (30%), and Groq Sentiment (30%)[cite: 2, 3].
   - Assigns Risk Ratings (Low, Moderate, High) and synthesizes human-readable conviction notes[cite: 2, 3].
   - Endpoint: `POST /api/v1/recommendations/screen`[cite: 2].

## Current Target Milestone
- Proceed directly to Phase 4: Portfolio Intelligence & AI Trading Mentor (Module D)[cite: 2].