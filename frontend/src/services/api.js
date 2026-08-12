/**
 * NivMantra API Client Service
 * Connects React Application to FastAPI backend REST & Auth endpoints.
 */

const API_BASE_URL = window.location.origin.includes("localhost") || window.location.origin.includes("127.0.0.1")
    ? `${window.location.origin}/api/v1`
    : "http://localhost:8000/api/v1";

function getAuthHeaders() {
    const token = localStorage.getItem("nivmantra_token");
    const headers = { "Content-Type": "application/json" };
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }
    return headers;
}

// Authentication API
export async function signupUser(email, password, fullName) {
    const res = await fetch(`${API_BASE_URL}/auth/signup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, full_name: fullName })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Registration failed.");
    return data;
}

export async function loginUser(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed.");
    return data;
}

export async function fetchMe() {
    const res = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch user profile.");
    return data;
}

// Market Data API
export async function fetchHealth() {
    const res = await fetch(`${API_BASE_URL}/health`);
    if (!res.ok) throw new Error("Backend server unavailable.");
    return await res.json();
}

export async function fetchLiveQuote(symbol) {
    const res = await fetch(`${API_BASE_URL}/market/quote/${encodeURIComponent(symbol)}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch live quote.");
    return data;
}

export async function fetchOHLCV(symbol, period = "1y", interval = "1d") {
    const res = await fetch(`${API_BASE_URL}/market/ohlcv/${encodeURIComponent(symbol)}?period=${period}&interval=${interval}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch OHLCV data.");
    return data;
}

export async function fetchTechnicalIndicators(symbol, period = "1y", interval = "1d") {
    const res = await fetch(`${API_BASE_URL}/market/indicators/${encodeURIComponent(symbol)}?period=${period}&interval=${interval}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch technical indicators.");
    return data;
}

export async function fetchStockSentiment(symbol, limit = 8) {
    const res = await fetch(`${API_BASE_URL}/sentiment/${encodeURIComponent(symbol)}?limit=${limit}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch sentiment.");
    return data;
}

export async function screenStocks(symbols, topN = null) {
    const payload = { symbols, top_n: topN };
    const res = await fetch(`${API_BASE_URL}/recommendations/screen`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to screen stocks.");
    return data;
}

export async function fetchPortfolio(userId = "demo_user_101") {
    const res = await fetch(`${API_BASE_URL}/portfolio/${encodeURIComponent(userId)}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch portfolio analytics.");
    return data;
}

export async function fetchMentorCoaching(userId = "demo_user_101") {
    const res = await fetch(`${API_BASE_URL}/mentor/coaching/${encodeURIComponent(userId)}`, {
        headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to fetch AI Mentor coaching.");
    return data;
}

export async function runBacktest(symbol, period = "1y", initialCapital = 10000.0, entryRules = [], exitRules = []) {
    const payload = {
        symbol,
        period,
        initial_capital: initialCapital,
        entry_rules: entryRules,
        exit_rules: exitRules
    };
    const res = await fetch(`${API_BASE_URL}/backtest/run`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to run backtest.");
    return data;
}
