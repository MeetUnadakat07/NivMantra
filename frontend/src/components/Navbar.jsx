/**
 * Navbar Component with Symbol Search and Authentication state
 */
import React, { useState } from 'react';

export default function Navbar({ activeTab, setActiveTab, onSearch, currentUser, onLogout, onOpenAuth }) {
    const [searchInput, setSearchInput] = useState("RELIANCE");

    const handleSearchSubmit = (e) => {
        e.preventDefault();
        if (searchInput.trim()) {
            onSearch(searchInput.trim().toUpperCase());
        }
    };

    return (
        <header className="sticky top-0 z-50 backdrop-blur-xl bg-slate-950/85 border-b border-slate-800/80 px-4 lg:px-8 py-3">
            <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
                
                {/* Logo & Brand */}
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-blue-500 to-cyan-400 p-0.5 shadow-lg shadow-indigo-500/20">
                        <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                            <i data-lucide="trending-up" className="w-5 h-5 text-cyan-400"></i>
                        </div>
                    </div>
                    <div>
                        <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
                            NivMantra <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 font-semibold">FinGrowAI</span>
                        </h1>
                        <p className="text-xs text-slate-400">Indian Market Intelligence & AI Mentor Platform</p>
                    </div>
                </div>

                {/* Ticker Quick Search Bar */}
                <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 w-full md:w-auto">
                    <div className="relative w-full md:w-80">
                        <input type="text"
                               placeholder="Search NSE/US Ticker (e.g. RELIANCE, INFY, AAPL)..."
                               value={searchInput}
                               onChange={(e) => setSearchInput(e.target.value)}
                               className="w-full pl-9 pr-4 py-2 bg-slate-900/80 border border-slate-800 rounded-xl text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors" />
                        <i data-lucide="search" className="w-4 h-4 text-slate-500 absolute left-3 top-2.5"></i>
                    </div>
                    <button type="submit" className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-sm rounded-xl transition-colors shadow-lg shadow-indigo-600/30 flex items-center gap-1.5 shrink-0">
                        <span>Analyze</span>
                    </button>
                </form>

                {/* Auth & Live Status */}
                <div className="flex items-center gap-3">
                    {currentUser ? (
                        <div className="flex items-center gap-3">
                            <div className="text-right hidden sm:block">
                                <span className="text-xs font-bold text-slate-200 block">{currentUser.name || currentUser.email}</span>
                                <span className="text-[10px] text-emerald-400">Verified Trader Account</span>
                            </div>
                            <button onClick={onLogout} className="px-3 py-1.5 rounded-xl text-xs font-medium bg-slate-900 text-slate-300 hover:text-white border border-slate-800 hover:border-slate-700 transition-all">
                                Logout
                            </button>
                        </div>
                    ) : (
                        <div className="flex items-center gap-2">
                            <button onClick={() => onOpenAuth('login')} className="px-3 py-1.5 rounded-xl text-xs font-medium bg-slate-900 text-slate-200 hover:text-white border border-slate-800 hover:border-slate-700 transition-all">
                                Sign In
                            </button>
                            <button onClick={() => onOpenAuth('signup')} className="px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-md shadow-indigo-600/30 transition-all">
                                Register
                            </button>
                        </div>
                    )}
                </div>

            </div>

            {/* Tab Navigation Strip */}
            <div className="max-w-7xl mx-auto mt-4">
                <div className="flex items-center gap-2 overflow-x-auto pb-1 border-t border-slate-800/60 pt-3 no-scrollbar">
                    <button onClick={() => setActiveTab('tab-market')} className={`nav-tab ${activeTab === 'tab-market' ? 'active' : ''}`}>
                        <i data-lucide="line-chart" className="w-4 h-4"></i>
                        <span>Market & Technicals</span>
                    </button>
                    <button onClick={() => setActiveTab('tab-sentiment')} className={`nav-tab ${activeTab === 'tab-sentiment' ? 'active' : ''}`}>
                        <i data-lucide="brain-circuit" className="w-4 h-4"></i>
                        <span>Groq Sentiment</span>
                    </button>
                    <button onClick={() => setActiveTab('tab-screener')} className={`nav-tab ${activeTab === 'tab-screener' ? 'active' : ''}`}>
                        <i data-lucide="sliders" className="w-4 h-4"></i>
                        <span>Stock Screener</span>
                    </button>
                    <button onClick={() => setActiveTab('tab-portfolio')} className={`nav-tab ${activeTab === 'tab-portfolio' ? 'active' : ''}`}>
                        <i data-lucide="shield-alert" className="w-4 h-4"></i>
                        <span>Portfolio & AI Mentor</span>
                    </button>
                    <button onClick={() => setActiveTab('tab-backtest')} className={`nav-tab ${activeTab === 'tab-backtest' ? 'active' : ''}`}>
                        <i data-lucide="activity" className="w-4 h-4"></i>
                        <span>Strategy Backtester</span>
                    </button>
                </div>
            </div>
        </header>
    );
}
