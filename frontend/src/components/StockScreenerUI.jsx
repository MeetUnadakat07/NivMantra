/**
 * Stock Screener Component
 */
import React, { useState } from 'react';
import { screenStocks } from '../services/api.js';
import { LoadingSpinner } from './SkeletonLoader.jsx';

export default function StockScreenerUI({ recommendations, setRecommendations }) {
    const [tickersInput, setTickersInput] = useState("RELIANCE.NS, TATASTEEL.NS, INFY.NS, HDFCBANK.NS, AAPL, TSLA");
    const [loading, setLoading] = useState(false);

    const handleRunScreener = async () => {
        const symbols = tickersInput.split(",").map(s => s.trim().toUpperCase()).filter(s => s.length > 0);
        if (!symbols.length) return;
        setLoading(true);
        try {
            const res = await screenStocks(symbols);
            if (res.success) {
                setRecommendations(res.recommendations);
            }
        } catch (err) {
            console.error("Error screening stocks:", err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="glass-panel p-6 space-y-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                        <i data-lucide="sliders" className="w-6 h-6 text-indigo-400"></i>
                        <span>Multi-Factor Stock Screener (NSE / US)</span>
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">Weighted scoring: Technical (40%) + Fundamental (30%) + Groq Sentiment (30%)</p>
                </div>

                <div className="flex items-center gap-3">
                    <input type="text"
                           value={tickersInput}
                           onChange={(e) => setTickersInput(e.target.value)}
                           className="w-full md:w-96 px-3.5 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-indigo-500" />
                    <button onClick={handleRunScreener} disabled={loading}
                            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs rounded-xl transition-colors shadow-lg shadow-indigo-600/30 shrink-0">
                        {loading ? "Screening..." : "Run Screener"}
                    </button>
                </div>
            </div>

            {loading ? (
                <LoadingSpinner text="Running multi-factor screening algorithm across technicals, fundamentals, and Groq sentiment..." />
            ) : (
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="border-b border-slate-800 text-xs text-slate-400 uppercase tracking-wider">
                                <th className="py-3 px-4">Rank</th>
                                <th className="py-3 px-4">Ticker</th>
                                <th className="py-3 px-4">Composite Score</th>
                                <th className="py-3 px-4">Risk Rating</th>
                                <th className="py-3 px-4">Technical (40%)</th>
                                <th className="py-3 px-4">Fundamental (30%)</th>
                                <th className="py-3 px-4">Sentiment (30%)</th>
                                <th className="py-3 px-4">Conviction Notes</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-800/60 text-sm">
                            {(recommendations || []).map(rec => {
                                const riskClass = rec.risk_rating === 'Low' ? 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30' : (rec.risk_rating === 'High' ? 'text-rose-400 bg-rose-500/10 border-rose-500/30' : 'text-amber-400 bg-amber-500/10 border-amber-500/30');
                                return (
                                    <tr key={rec.symbol} className="hover:bg-slate-900/40 transition-colors border-b border-slate-800/40">
                                        <td className="py-3.5 px-4 font-bold text-slate-400">#{rec.rank}</td>
                                        <td className="py-3.5 px-4 font-bold text-white">{rec.symbol} <span className="block text-xs font-normal text-slate-500">{rec.company_name}</span></td>
                                        <td className="py-3.5 px-4 font-extrabold text-indigo-400 text-base">{rec.composite_score} / 100</td>
                                        <td className="py-3.5 px-4"><span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${riskClass}`}>{rec.risk_rating} Risk</span></td>
                                        <td className="py-3.5 px-4 text-slate-300">{rec.sub_scores.technical}</td>
                                        <td className="py-3.5 px-4 text-slate-300">{rec.sub_scores.fundamental}</td>
                                        <td className="py-3.5 px-4 text-slate-300">{rec.sub_scores.sentiment}</td>
                                        <td className="py-3.5 px-4 text-xs text-slate-400 leading-relaxed">
                                            {rec.conviction_notes.map((note, idx) => <div key={idx}>• {note}</div>)}
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}
