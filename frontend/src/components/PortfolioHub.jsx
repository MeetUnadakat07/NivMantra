/**
 * Portfolio Hub & AI Mentor Component
 */
import React, { useEffect, useRef } from 'react';

export default function PortfolioHub({ portfolio, mentor }) {
    const allocCanvasRef = useRef(null);
    const allocChartRef = useRef(null);

    useEffect(() => {
        if (!portfolio || !portfolio.sector_exposure || !allocCanvasRef.current) return;

        if (allocChartRef.current) allocChartRef.current.destroy();

        const labels = Object.keys(portfolio.sector_exposure);
        const dataVals = Object.values(portfolio.sector_exposure);

        allocChartRef.current = new window.Chart(allocCanvasRef.current, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: dataVals,
                    backgroundColor: ['#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#94a3b8', font: { size: 11 } } }
                }
            }
        });
    }, [portfolio]);

    if (!portfolio || !mentor) return null;

    const coaching = mentor.ai_mentor_coaching || {};

    return (
        <div className="space-y-6">
            {/* Valuation & Risk Cards Header */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="glass-panel p-5">
                    <span className="text-xs text-slate-400">Total Portfolio Value</span>
                    <h3 className="text-3xl font-extrabold text-white mt-1">₹{portfolio.total_portfolio_value.toLocaleString('en-US', { minimumFractionDigits: 2 })}</h3>
                    <span className="text-xs text-emerald-400 flex items-center gap-1 mt-1">
                        <i data-lucide="trending-up" className="w-3.5 h-3.5"></i> Cash: ₹{portfolio.cash_balance.toLocaleString()}
                    </span>
                </div>
                <div className="glass-panel p-5">
                    <span className="text-xs text-slate-400">Unrealized P/L</span>
                    <h3 className="text-3xl font-extrabold text-emerald-400 mt-1">
                        {portfolio.total_unrealized_pl >= 0 ? '+' : ''}₹{portfolio.total_unrealized_pl.toLocaleString('en-US', { minimumFractionDigits: 2 })}
                    </h3>
                    <span className="text-xs text-emerald-400 font-semibold">{portfolio.total_pl_pct >= 0 ? '+' : ''}{portfolio.total_pl_pct.toFixed(2)}% Return</span>
                </div>
                <div className="glass-panel p-5">
                    <span className="text-xs text-slate-400">Portfolio Risk Index</span>
                    <h3 className="text-3xl font-extrabold text-amber-400 mt-1">{portfolio.risk_index} / 100</h3>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">{portfolio.risk_level} Risk</span>
                </div>
                <div className="glass-panel p-5">
                    <span className="text-xs text-slate-400">AI Discipline Score</span>
                    <h3 className="text-3xl font-extrabold text-rose-400 mt-1">{mentor.discipline_score} / 100</h3>
                    <span className="text-xs text-rose-400">{(mentor.flagged_behavioral_flaws || []).length} Emotional Flags</span>
                </div>
            </div>

            {/* Allocation & AI Mentor Section */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Sector Allocation Doughnut */}
                <div className="glass-panel p-5">
                    <h3 className="font-bold text-lg text-white mb-4 flex items-center gap-2">
                        <i data-lucide="pie-chart" className="w-5 h-5 text-indigo-400"></i>
                        <span>Sector Exposure Concentration</span>
                    </h3>
                    <div className="h-[260px] w-full flex items-center justify-center">
                        <canvas ref={allocCanvasRef}></canvas>
                    </div>
                </div>

                {/* AI Mentor Coaching Feedback */}
                <div className="glass-panel p-5 lg:col-span-2 space-y-4">
                    <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                        <h3 className="font-bold text-lg text-white flex items-center gap-2">
                            <i data-lucide="bot" className="w-6 h-6 text-cyan-400"></i>
                            <span>AI Trading Mentor Behavioral Coaching</span>
                        </h3>
                        <span className="text-xs px-2.5 py-1 rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">{coaching.engine || "Groq AI"}</span>
                    </div>

                    {/* Diagnosis Box */}
                    <div className="p-4 rounded-xl bg-indigo-950/40 border border-indigo-800/50 text-sm text-indigo-200">
                        <p className="italic">"{coaching.summary_diagnosis || 'Personalized AI coaching insights.'}"</p>
                    </div>

                    {/* Flagged Mistakes List */}
                    <div>
                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Flagged Emotional Mistakes</span>
                        <div className="space-y-2 mt-2">
                            {(mentor.flagged_behavioral_flaws || []).map((flaw, idx) => (
                                <div key={idx} className="p-3 rounded-xl bg-rose-950/30 border border-rose-800/40 text-xs text-rose-200 flex items-start gap-2.5">
                                    <i data-lucide="alert-triangle" className="w-4 h-4 text-rose-400 shrink-0 mt-0.5"></i>
                                    <div><span className="font-bold text-rose-300">[{flaw.type}]</span> {flaw.description}</div>
                                </div>
                            ))}
                        </div>
                    </div>

                    {/* Actionable Rules */}
                    <div className="pt-2 border-t border-slate-800">
                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Actionable Coaching Rules</span>
                        <div className="space-y-2 mt-2">
                            {(coaching.actionable_coaching_tips || []).map((tip, idx) => (
                                <div key={idx} className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800 text-xs text-slate-200 flex items-start gap-2">
                                    <i data-lucide="arrow-right-circle" className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5"></i>
                                    <span>{tip}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
