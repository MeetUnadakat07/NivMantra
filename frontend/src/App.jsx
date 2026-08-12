/**
 * Core React App Module: State Provider, View Router & Auth Modal Logic
 */
import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar.jsx';
import MarketDashboard from './components/MarketDashboard.jsx';
import SentimentWidget from './components/SentimentWidget.jsx';
import StockScreenerUI from './components/StockScreenerUI.jsx';
import PortfolioHub from './components/PortfolioHub.jsx';
import StrategyBacktesterUI from './components/StrategyBacktesterUI.jsx';
import Login from './pages/Login.jsx';
import SignUp from './pages/SignUp.jsx';

import {
    fetchLiveQuote,
    fetchOHLCV,
    fetchTechnicalIndicators,
    fetchStockSentiment,
    fetchPortfolio,
    fetchMentorCoaching,
    fetchMe
} from './services/api.js';

export default function App() {
    const [activeTab, setActiveTab] = useState("tab-market");
    const [selectedSymbol, setSelectedSymbol] = useState("RELIANCE");
    const [currentUser, setCurrentUser] = useState(null);
    const [authModal, setAuthModal] = useState(null); // 'login' | 'signup' | null

    // State for dashboard data
    const [quote, setQuote] = useState(null);
    const [ohlcvData, setOhlcvData] = useState([]);
    const [latestSummary, setLatestSummary] = useState(null);
    const [sentiment, setSentiment] = useState(null);
    const [recommendations, setRecommendations] = useState([]);
    const [portfolio, setPortfolio] = useState(null);
    const [mentor, setMentor] = useState(null);
    const [backtestResults, setBacktestResults] = useState(null);
    const [marketLoading, setMarketLoading] = useState(false);
    const [sentimentLoading, setSentimentLoading] = useState(false);

    // Initial auth check
    useEffect(() => {
        const storedToken = localStorage.getItem("nivmantra_token");
        const storedUser = localStorage.getItem("nivmantra_user");
        if (storedToken && storedUser) {
            try {
                setCurrentUser(JSON.parse(storedUser));
                fetchMe().then(res => {
                    if (res.success) setCurrentUser(res.user);
                }).catch(() => {});
            } catch (e) {}
        }
    }, []);

    // Fetch data for selected symbol
    useEffect(() => {
        if (!selectedSymbol) return;

        setMarketLoading(true);
        setSentimentLoading(true);

        // Fetch quote & technicals
        Promise.all([
            fetchLiveQuote(selectedSymbol),
            fetchOHLCV(selectedSymbol, "1y", "1d"),
            fetchTechnicalIndicators(selectedSymbol, "1y", "1d")
        ]).then(([qRes, oRes, tRes]) => {
            if (qRes.success) setQuote(qRes.data);
            if (oRes.success) setOhlcvData(oRes.data);
            if (tRes.success) setLatestSummary(tRes.latest_summary);
        }).catch(err => {
            console.error("Market data fetch error:", err);
        }).finally(() => setMarketLoading(false));

        // Fetch sentiment
        fetchStockSentiment(selectedSymbol).then(sRes => {
            if (sRes.success) setSentiment(sRes.data);
        }).catch(err => {
            console.error("Sentiment fetch error:", err);
        }).finally(() => setSentimentLoading(false));

    }, [selectedSymbol]);

    // Initial portfolio & mentor load
    useEffect(() => {
        const userId = currentUser ? currentUser.id : "demo_user_101";
        Promise.all([
            fetchPortfolio(userId),
            fetchMentorCoaching(userId)
        ]).then(([pRes, mRes]) => {
            if (pRes.success) setPortfolio(pRes.data);
            if (mRes.success) setMentor(mRes.data);
        }).catch(err => console.error("Portfolio load error:", err));
    }, [currentUser]);

    // Re-initialize Lucide Icons after render
    useEffect(() => {
        if (window.lucide) {
            window.lucide.createIcons();
        }
    });

    const handleLogout = () => {
        localStorage.removeItem("nivmantra_token");
        localStorage.removeItem("nivmantra_user");
        setCurrentUser(null);
    };

    return (
        <div className="min-h-screen bg-slate-950 text-slate-100 font-sans">
            {/* Top Navbar */}
            <Navbar activeTab={activeTab}
                    setActiveTab={setActiveTab}
                    onSearch={(sym) => setSelectedSymbol(sym)}
                    currentUser={currentUser}
                    onLogout={handleLogout}
                    onOpenAuth={(mode) => setAuthModal(mode)} />

            {/* Main Content Section */}
            <main className="max-w-7xl mx-auto px-4 lg:px-8 py-6">
                {activeTab === 'tab-market' && (
                    <MarketDashboard quote={quote}
                                     ohlcvData={ohlcvData}
                                     latestSummary={latestSummary}
                                     loading={marketLoading} />
                )}

                {activeTab === 'tab-sentiment' && (
                    <SentimentWidget sentiment={sentiment} loading={sentimentLoading} />
                )}

                {activeTab === 'tab-screener' && (
                    <StockScreenerUI recommendations={recommendations} setRecommendations={setRecommendations} />
                )}

                {activeTab === 'tab-portfolio' && (
                    <PortfolioHub portfolio={portfolio} mentor={mentor} />
                )}

                {activeTab === 'tab-backtest' && (
                    <StrategyBacktesterUI backtestResults={backtestResults} setBacktestResults={setBacktestResults} />
                )}
            </main>

            {/* Auth Modals */}
            {authModal === 'login' && (
                <Login onSuccess={(user) => { setCurrentUser(user); setAuthModal(null); }}
                       onSwitchToSignUp={() => setAuthModal('signup')}
                       onClose={() => setAuthModal(null)} />
            )}

            {authModal === 'signup' && (
                <SignUp onSuccess={(user) => { setCurrentUser(user); setAuthModal(null); }}
                        onSwitchToLogin={() => setAuthModal('login')}
                        onClose={() => setAuthModal(null)} />
            )}
        </div>
    );
}
