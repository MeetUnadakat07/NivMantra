/**
 * Market Dashboard Component: Ticker Quote Metrics & Technical Indicator Charts
 */
import React, { useEffect, useRef } from 'react';
import { SkeletonCard, LoadingSpinner } from './SkeletonLoader.jsx';
import { calculateSMA, calculateRSI, calculateMACD } from '../utils/chartHelpers.js';

export default function MarketDashboard({ quote, ohlcvData, latestSummary, loading }) {
    const chartPriceRef = useRef(null);
    const chartRsiRef = useRef(null);
    const chartMacdRef = useRef(null);

    const priceCanvasRef = useRef(null);
    const rsiCanvasRef = useRef(null);
    const macdCanvasRef = useRef(null);

    const currencySymbol = quote?.currency === 'INR' ? '₹' : '$';

    useEffect(() => {
        if (!ohlcvData || ohlcvData.length === 0) return;

        const dates = ohlcvData.map(c => c.Date ? c.Date.slice(0, 10) : "");
        const closes = ohlcvData.map(c => c.Close);
        const sma20 = calculateSMA(closes, 20);
        const sma50 = calculateSMA(closes, 50);

        // 1. Price Chart
        if (priceCanvasRef.current) {
            if (chartPriceRef.current) chartPriceRef.current.destroy();
            chartPriceRef.current = new window.Chart(priceCanvasRef.current, {
                type: 'line',
                data: {
                    labels: dates,
                    datasets: [
                        { label: 'Close Price', data: closes, borderColor: '#38bdf8', borderWidth: 2, tension: 0.1, pointRadius: 0 },
                        { label: 'SMA 20', data: sma20, borderColor: '#818cf8', borderWidth: 1.5, pointRadius: 0 },
                        { label: 'SMA 50', data: sma50, borderColor: '#f59e0b', borderWidth: 1.5, pointRadius: 0 }
                    ]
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
        }

        // 2. RSI Chart
        if (rsiCanvasRef.current) {
            if (chartRsiRef.current) chartRsiRef.current.destroy();
            const rsiValues = calculateRSI(closes, 14);
            chartRsiRef.current = new window.Chart(rsiCanvasRef.current, {
                type: 'line',
                data: {
                    labels: dates,
                    datasets: [{ label: 'RSI 14', data: rsiValues, borderColor: '#c084fc', borderWidth: 1.5, pointRadius: 0 }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { display: false },
                        y: { min: 0, max: 100, ticks: { color: '#64748b', stepSize: 30 }, grid: { color: 'rgba(30,41,59,0.5)' } }
                    }
                }
            });
        }

        // 3. MACD Chart
        if (macdCanvasRef.current) {
            if (chartMacdRef.current) chartMacdRef.current.destroy();
            const macdData = calculateMACD(closes);
            chartMacdRef.current = new window.Chart(macdCanvasRef.current, {
                type: 'bar',
                data: {
                    labels: dates,
                    datasets: [{
                        label: 'Histogram',
                        data: macdData.histogram,
                        backgroundColor: macdData.histogram.map(v => v >= 0 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(244, 63, 94, 0.7)'),
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { display: false },
                        y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(30,41,59,0.5)' } }
                    }
                }
            });
        }

    }, [ohlcvData, latestSummary]);

    if (loading) return <LoadingSpinner text="Fetching market quotes & historical OHLCV candles..." />;
    if (!quote) return <SkeletonCard />;

    return (
        <div className="space-y-6">
            {/* Asset Header Quote Summary */}
            <div className="glass-panel p-6">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div>
                        <div className="flex items-center gap-3">
                            <h2 className="text-3xl font-extrabold text-white">{quote.symbol}</h2>
                            <span className="text-lg text-slate-400 font-normal">{quote.shortName || quote.symbol}</span>
                            <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-800 text-indigo-400 border border-slate-700">{quote.sector || "Equity"}</span>
                        </div>
                        <p className="text-xs text-slate-500 mt-1">Real-time market feeds via yfinance engine</p>
                    </div>

                    <div className="flex items-baseline gap-4">
                        <div>
                            <span className="text-4xl font-extrabold text-white">{currencySymbol}{quote.currentPrice ? quote.currentPrice.toFixed(2) : "N/A"}</span>
                            <span className="text-xs text-slate-400 ml-1">{quote.currency || "INR"}</span>
                        </div>
                    </div>
                </div>

                {/* Fundamental Valuation Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mt-6 pt-6 border-t border-slate-800">
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">Trailing P/E</span>
                        <p className="text-lg font-bold text-slate-100 mt-0.5">{quote.trailingPE ? quote.trailingPE.toFixed(2) : "N/A"}</p>
                    </div>
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">Debt to Equity</span>
                        <p className="text-lg font-bold text-slate-100 mt-0.5">{quote.debtToEquity ? `${quote.debtToEquity.toFixed(1)}%` : "N/A"}</p>
                    </div>
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">Return on Equity</span>
                        <p className="text-lg font-bold text-slate-100 mt-0.5">{quote.returnOnEquity ? `${(quote.returnOnEquity * 100).toFixed(1)}%` : "N/A"}</p>
                    </div>
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">52-Wk High</span>
                        <p className="text-lg font-bold text-emerald-400 mt-0.5">{currencySymbol}{quote.fiftyTwoWeekHigh ? quote.fiftyTwoWeekHigh.toFixed(2) : "N/A"}</p>
                    </div>
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">52-Wk Low</span>
                        <p className="text-lg font-bold text-rose-400 mt-0.5">{currencySymbol}{quote.fiftyTwoWeekLow ? quote.fiftyTwoWeekLow.toFixed(2) : "N/A"}</p>
                    </div>
                    <div className="glass-card p-3">
                        <span className="text-xs text-slate-400">Market Cap</span>
                        <p className="text-lg font-bold text-slate-100 mt-0.5">{quote.marketCap ? `${currencySymbol}${(quote.marketCap / 1e9).toFixed(1)}B` : "N/A"}</p>
                    </div>
                </div>
            </div>

            {/* Technical Charts Section */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Main Price & SMA Chart */}
                <div className="glass-panel p-5 lg:col-span-2">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="font-bold text-lg text-white flex items-center gap-2">
                            <i data-lucide="candlestick-chart" className="w-5 h-5 text-indigo-400"></i>
                            <span>Price Trend & Moving Averages (SMA 20/50)</span>
                        </h3>
                    </div>
                    <div className="h-[320px] w-full">
                        <canvas ref={priceCanvasRef}></canvas>
                    </div>
                </div>

                {/* Technical Oscillators (RSI & MACD) */}
                <div className="glass-panel p-5 space-y-4">
                    <h3 className="font-bold text-lg text-white flex items-center gap-2">
                        <i data-lucide="activity" className="w-5 h-5 text-cyan-400"></i>
                        <span>Momentum Oscillators</span>
                    </h3>
                    
                    <div>
                        <div className="flex justify-between text-xs mb-1">
                            <span className="text-slate-400">RSI (14 Period)</span>
                            <span className="font-bold text-indigo-400">{latestSummary?.rsi_14 ? `${latestSummary.rsi_14.toFixed(1)}` : "N/A"}</span>
                        </div>
                        <div className="h-[120px] w-full">
                            <canvas ref={rsiCanvasRef}></canvas>
                        </div>
                    </div>

                    <div className="pt-2 border-t border-slate-800">
                        <div className="flex justify-between text-xs mb-1">
                            <span className="text-slate-400">MACD (12, 26, 9)</span>
                            <span className="font-bold text-emerald-400">Histogram</span>
                        </div>
                        <div className="h-[120px] w-full">
                            <canvas ref={macdCanvasRef}></canvas>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
