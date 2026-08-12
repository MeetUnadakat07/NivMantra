/**
 * Strategy Builder & Auto-Backtesting Component
 */
import React, { useState, useEffect, useRef } from 'react';
import { runBacktest } from '../services/api.js';
import { LoadingSpinner } from './SkeletonLoader.jsx';

export default function StrategyBacktesterUI({ backtestResults, setBacktestResults }) {
    const [symbol, setSymbol] = useState("AAPL");
    const [period, setPeriod] = useState("1y");
    const [capital, setCapital] = useState(10000);
    const [entryRules, setEntryRules] = useState("RSI_14 < 45, SENTIMENT > 0.0");
    const [exitRules, setExitRules] = useState("RSI_14 > 65");
    const [loading, setLoading] = useState(false);

    const equityCanvasRef = useRef(null);
    const equityChartRef = useRef(null);

    const handleExecuteBacktest = async () => {
        const entryArr = entryRules.split(",").map(r => r.trim()).filter(r => r.length > 0);
        const exitArr = exitRules.split(",").map(r => r.trim()).filter(r => r.length > 0);

        setLoading(true);
        try {
            const res = await runBacktest(symbol.toUpperCase(), period, capital, entryArr, exitArr);
            if (res.success) {
                setBacktestResults(res.data);
            }
        } catch (err) {
            console.error("Error executing backtest:", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (!backtestResults || !backtestResults.equity_curve || !equityCanvasRef.current) return;

        if (equityChartRef.current) equityChartRef.current.destroy();

        const dates = backtestResults.equity_curve.map(e => e.date);
        const equities = backtestResults.equity_curve.map(e => e.equity);

        equityChartRef.current = new window.Chart(equityCanvasRef.current, {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Portfolio Equity ($)',
                    data: equities,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.1,
                    pointRadius: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { labels: { color: '#94a3b8' } } },
                scales: {
                    x: { ticks: { color: '#64748b', maxTicksLimit: 8 }, grid: { color: 'rgba(30,41,59,0.5)' } },
                    y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(30,41,59,0.5)' } }
                }
            }
        });
    }, [backtestResults]);

    return (
        <div className="space-y-6">
            {/* Strategy Config Form */}
            <div className="glass-panel p-6">
                <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                    <i data-lucide="terminal" className="w-5 h-5 text-indigo-400"></i>
                    <span>Strategy Builder Rule Definition</span>
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                    <div>
                        <label className="text-xs text-slate-400 block mb-1">Target Symbol</label>
                        <input type="text"
                               value={symbol}
                               onChange={(e) => setSymbol(e.target.value)}
                               className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white" />
                    </div>
                    <div>
                        <label className="text-xs text-slate-400 block mb-1">Historical Window</label>
                        <select value={period} onChange={(e) => setPeriod(e.target.value)}
                                className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white">
                            <option value="1y">1 Year Historical</option>
                            <option value="2y">2 Years Historical</option>
                            <option value="5y">5 Years Historical</option>
                        </select>
                    </div>
                    <div>
                        <label className="text-xs text-slate-400 block mb-1">Initial Capital ($)</label>
                        <input type="number"
                               value={capital}
                               onChange={(e) => setCapital(parseFloat(e.target.value) || 10000)}
                               className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white" />
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    <div>
                        <label className="text-xs text-emerald-400 font-semibold block mb-1">Entry Strategy Rules (ALL evaluate True)</label>
                        <input type="text"
                               value={entryRules}
                               onChange={(e) => setEntryRules(e.target.value)}
                               className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200" />
                    </div>
                    <div>
                        <label className="text-xs text-rose-400 font-semibold block mb-1">Exit Strategy Rules (ANY evaluates True)</label>
                        <input type="text"
                               value={exitRules}
                               onChange={(e) => setExitRules(e.target.value)}
                               className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200" />
                    </div>
                </div>

                <button onClick={handleExecuteBacktest} disabled={loading}
                        className="w-full py-3 bg-gradient-to-r from-indigo-600 via-blue-600 to-cyan-500 hover:from-indigo-500 hover:to-cyan-400 text-white font-bold rounded-xl shadow-lg shadow-indigo-600/30 transition-all flex items-center justify-center gap-2">
                    <i data-lucide="play" className="w-4 h-4 fill-white"></i>
                    <span>{loading ? "Simulating Strategy Execution..." : "Execute Strategy Backtest Simulation"}</span>
                </button>
            </div>

            {loading && <LoadingSpinner text="Simulating trade execution over historical candles..." />}

            {backtestResults && (
                <div className="space-y-6">
                    {/* Metrics Row */}
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                        <div className="glass-panel p-4 text-center">
                            <span className="text-xs text-slate-400">Total Return</span>
                            <h3 className="text-2xl font-bold text-emerald-400 mt-1">{backtestResults.total_return_pct >= 0 ? '+' : ''}{backtestResults.total_return_pct.toFixed(2)}%</h3>
                            <span className="text-[11px] text-slate-400">{backtestResults.total_return_dollars >= 0 ? '+' : ''}${backtestResults.total_return_dollars.toFixed(2)}</span>
                        </div>
                        <div className="glass-panel p-4 text-center">
                            <span className="text-xs text-slate-400">Win Rate</span>
                            <h3 className="text-2xl font-bold text-indigo-400 mt-1">{backtestResults.win_rate_pct.toFixed(1)}%</h3>
                            <span className="text-[11px] text-slate-400">{backtestResults.winning_trades} of {backtestResults.total_trades} trades won</span>
                        </div>
                        <div className="glass-panel p-4 text-center">
                            <span className="text-xs text-slate-400">Max Drawdown</span>
                            <h3 className="text-2xl font-bold text-rose-400 mt-1">{backtestResults.max_drawdown_pct.toFixed(2)}%</h3>
                            <span className="text-[11px] text-slate-400">Peak-to-trough risk</span>
                        </div>
                        <div className="glass-panel p-4 text-center">
                            <span className="text-xs text-slate-400">Sharpe Ratio</span>
                            <h3 className="text-2xl font-bold text-cyan-400 mt-1">{backtestResults.sharpe_ratio.toFixed(2)}</h3>
                            <span className="text-[11px] text-slate-400">Risk-adjusted return</span>
                        </div>
                    </div>

                    {/* Equity Curve Timeline */}
                    <div className="glass-panel p-5">
                        <h3 className="font-bold text-lg text-white mb-4 flex items-center gap-2">
                            <i data-lucide="line-chart" className="w-5 h-5 text-emerald-400"></i>
                            <span>Portfolio Equity Growth & Drawdown Timeline</span>
                        </h3>
                        <div className="h-[300px] w-full">
                            <canvas ref={equityCanvasRef}></canvas>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
