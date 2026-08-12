/**
 * Groq LLM Real-Time Sentiment Widget Component
 */
import React from 'react';
import { LoadingSpinner } from './SkeletonLoader.jsx';

export default function SentimentWidget({ sentiment, loading }) {
    if (loading) return <LoadingSpinner text="Analyzing real-time financial headlines via Groq NLP..." />;
    if (!sentiment) return null;

    const score = sentiment.composite_sentiment_score;
    const posPct = ((score + 1.0) / 2.0) * 100.0;
    const badgeClass = sentiment.classification === 'Bullish' ? 'badge-bullish' : (sentiment.classification === 'Bearish' ? 'badge-bearish' : 'badge-neutral');

    return (
        <div className="space-y-6">
            <div className="glass-panel p-6">
                <div className="flex flex-col lg:flex-row items-center justify-between gap-6">
                    
                    {/* Sentiment Score Gauge Widget */}
                    <div className="w-full lg:w-1/3 text-center p-4 glass-card">
                        <span className="text-xs uppercase tracking-wider text-slate-400 font-semibold">Groq NLP Sentiment Index</span>
                        
                        <div className="my-4">
                            <span className="text-5xl font-extrabold text-emerald-400">{score >= 0 ? `+${score.toFixed(2)}` : score.toFixed(2)}</span>
                            <span className="text-xs text-slate-500 block mt-1">Scale: -1.0 (Bearish) to +1.0 (Bullish)</span>
                        </div>

                        {/* Gauge Visual Bar */}
                        <div className="sentiment-meter-bar my-4">
                            <div className="sentiment-pointer" style={{ left: `${posPct}%` }}></div>
                        </div>

                        <div className="flex justify-between text-[11px] text-slate-500">
                            <span>-1.0 Bearish</span>
                            <span>0.0 Neutral</span>
                            <span>+1.0 Bullish</span>
                        </div>

                        <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center justify-center gap-3">
                            <span className={`px-3 py-1 rounded-full text-xs font-bold ${badgeClass}`}>{sentiment.classification} Sentiment</span>
                            <span className="text-xs text-slate-400">{(sentiment.confidence * 100).toFixed(0)}% Confidence</span>
                        </div>
                    </div>

                    {/* Key Market Drivers Bullet Notes */}
                    <div className="w-full lg:w-2/3 space-y-4">
                        <div className="flex items-center justify-between">
                            <h3 className="font-bold text-lg text-white flex items-center gap-2">
                                <i data-lucide="sparkles" className="w-5 h-5 text-amber-400"></i>
                                <span>AI Key Market Drivers & Sentiment Triggers</span>
                            </h3>
                            <span className="text-xs px-2.5 py-1 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">{sentiment.engine}</span>
                        </div>

                        <div className="space-y-2.5">
                            {(sentiment.key_market_drivers || []).map((driver, idx) => (
                                <div key={idx} className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-sm text-slate-200 flex items-start gap-3">
                                    <i data-lucide="check-circle-2" className="w-4 h-4 text-emerald-400 mt-0.5 shrink-0"></i>
                                    <span>{driver}</span>
                                </div>
                            ))}
                        </div>
                    </div>

                </div>
            </div>

            {/* Ingested Headlines Feed */}
            <div className="glass-panel p-6">
                <h3 className="font-bold text-lg text-white mb-4 flex items-center gap-2">
                    <i data-lucide="newspaper" className="w-5 h-5 text-cyan-400"></i>
                    <span>Analyzed Financial Headlines & Media Items</span>
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {(sentiment.headlines || []).map((art, idx) => (
                        <div key={idx} className="glass-card p-4 hover:border-indigo-500/40 transition-colors">
                            <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
                                <span className="font-medium text-indigo-400">{art.publisher}</span>
                                <span>{art.published_at}</span>
                            </div>
                            <h4 className="font-semibold text-sm text-white line-clamp-2">{art.title}</h4>
                            <p className="text-xs text-slate-400 mt-2 line-clamp-2">{art.summary}</p>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
