/**
 * NivMantra Web Application Core Logic Module
 * Binds REST API responses to interactive Dashboard UI components and Chart.js instances.
 */

import {
    fetchLiveQuote,
    fetchOHLCV,
    fetchTechnicalIndicators,
    fetchStockSentiment,
    screenStocks,
    fetchPortfolio,
    fetchMentorCoaching,
    runBacktest
} from '/src/services/api.js';

// Chart Instance References
let chartPrice = null;
let chartRsi = null;
let chartMacd = null;
let chartAllocation = null;
let chartEquity = null;

// Application State
let currentSymbol = "AAPL";

document.addEventListener("DOMContentLoaded", () => {
    // 1. Initialize Lucide Icons
    if (window.lucide) {
        window.lucide.createIcons();
    }

    // 2. Setup Tab Switching Navigation
    setupTabs();

    // 3. Setup Event Listeners
    document.getElementById("btn-search-ticker").addEventListener("click", () => {
        const input = document.getElementById("global-ticker-search").value.trim();
        if (input) {
            currentSymbol = input.toUpperCase();
            analyzeSymbol(currentSymbol);
        }
    });

    document.getElementById("global-ticker-search").addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            const input = e.target.value.trim();
            if (input) {
                currentSymbol = input.toUpperCase();
                analyzeSymbol(currentSymbol);
            }
        }
    });

    document.getElementById("btn-run-screener").addEventListener("click", handleRunScreener);
    document.getElementById("btn-run-backtest").addEventListener("click", handleRunBacktest);

    // 4. Initial Load
    analyzeSymbol("AAPL");
    loadPortfolioData();
    handleRunScreener();
    handleRunBacktest();
});

function setupTabs() {
    const tabs = document.querySelectorAll(".nav-tab");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");

            const targetId = tab.getAttribute("data-tab");
            document.querySelectorAll(".tab-content").forEach(content => {
                content.classList.add("hidden");
            });

            const targetContent = document.getElementById(targetId);
            if (targetContent) {
                targetContent.classList.remove("hidden");
            }
        });
    });
}

// ==========================================
// TAB 1 & 2: Market Data, Technicals & Sentiment
// ==========================================
async function analyzeSymbol(symbol) {
    try {
        // 1. Fetch Quote & Fundamentals
        const quoteRes = await fetchLiveQuote(symbol);
        if (quoteRes.success) {
            updateQuoteUI(quoteRes.data);
        }

        // 2. Fetch OHLCV & Technical Indicators
        const ohlcvRes = await fetchOHLCV(symbol, "1y", "1d");
        const indRes = await fetchTechnicalIndicators(symbol, "1y", "1d");
        if (ohlcvRes.success && indRes.success) {
            renderTechnicalCharts(ohlcvRes.data, indRes.latest_summary);
        }

        // 3. Fetch Groq Sentiment Analysis
        const sentRes = await fetchStockSentiment(symbol);
        if (sentRes.success) {
            updateSentimentUI(sentRes.data);
        }

    } catch (err) {
        console.error("Error analyzing symbol:", err);
    }
}

function updateQuoteUI(quote) {
    document.getElementById("quote-symbol").innerText = quote.symbol;
    document.getElementById("quote-name").innerText = quote.shortName || quote.symbol;
    document.getElementById("quote-sector-badge").innerText = quote.sector || "Equity";
    document.getElementById("quote-price").innerText = quote.currentPrice ? `$${quote.currentPrice.toFixed(2)}` : "N/A";
    document.getElementById("quote-currency").innerText = quote.currency || "USD";

    document.getElementById("fund-pe").innerText = quote.trailingPE ? quote.trailingPE.toFixed(2) : "N/A";
    document.getElementById("fund-de").innerText = quote.debtToEquity ? `${(quote.debtToEquity).toFixed(1)}%` : "N/A";
    document.getElementById("fund-roe").innerText = quote.returnOnEquity ? `${(quote.returnOnEquity * 100).toFixed(1)}%` : "N/A";
    document.getElementById("fund-high").innerText = quote.fiftyTwoWeekHigh ? `$${quote.fiftyTwoWeekHigh.toFixed(2)}` : "N/A";
    document.getElementById("fund-low").innerText = quote.fiftyTwoWeekLow ? `$${quote.fiftyTwoWeekLow.toFixed(2)}` : "N/A";
    
    if (quote.marketCap) {
        const mcapB = (quote.marketCap / 1e9).toFixed(2);
        document.getElementById("fund-mcap").innerText = `$${mcapB}B`;
    } else {
        document.getElementById("fund-mcap").innerText = "N/A";
    }
}

function renderTechnicalCharts(candles, latestSummary) {
    const dates = candles.map(c => c.Date ? c.Date.slice(0, 10) : "");
    const closes = candles.map(c => c.Close);

    // Synthetic moving averages calculation for chart visualization
    const sma20 = calculateSMA(closes, 20);
    const sma50 = calculateSMA(closes, 50);

    // 1. Price Chart
    const ctxPrice = document.getElementById("chart-price").getContext("2d");
    if (chartPrice) chartPrice.destroy();

    chartPrice = new Chart(ctxPrice, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [
                {
                    label: 'Close Price',
                    data: closes,
                    borderColor: '#38bdf8',
                    borderWidth: 2,
                    tension: 0.1,
                    pointRadius: 0
                },
                {
                    label: 'SMA 20',
                    data: sma20,
                    borderColor: '#818cf8',
                    borderWidth: 1.5,
                    pointRadius: 0
                },
                {
                    label: 'SMA 50',
                    data: sma50,
                    borderColor: '#f59e0b',
                    borderWidth: 1.5,
                    pointRadius: 0
                }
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

    // 2. RSI Chart
    const ctxRsi = document.getElementById("chart-rsi").getContext("2d");
    if (chartRsi) chartRsi.destroy();

    const rsiValues = calculateRSI(closes, 14);
    const lastRsi = latestSummary ? latestSummary.rsi_14 : rsiValues[rsiValues.length - 1];
    document.getElementById("label-rsi").innerText = lastRsi ? `${lastRsi.toFixed(1)} (${lastRsi > 70 ? 'Overbought' : (lastRsi < 30 ? 'Oversold' : 'Neutral')})` : "N/A";

    chartRsi = new Chart(ctxRsi, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'RSI 14',
                data: rsiValues,
                borderColor: '#c084fc',
                borderWidth: 1.5,
                pointRadius: 0
            }]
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

    // 3. MACD Chart
    const ctxMacd = document.getElementById("chart-macd").getContext("2d");
    if (chartMacd) chartMacd.destroy();

    const macdData = calculateMACD(closes);
    if (latestSummary && latestSummary.macd) {
        document.getElementById("label-macd").innerText = `Hist: ${latestSummary.macd.histogram ? (latestSummary.macd.histogram > 0 ? '+' : '') + latestSummary.macd.histogram.toFixed(2) : '0.00'}`;
    }

    chartMacd = new Chart(ctxMacd, {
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

function updateSentimentUI(sentiment) {
    const score = sentiment.composite_sentiment_score;
    document.getElementById("sentiment-score-value").innerText = (score >= 0 ? `+${score.toFixed(2)}` : score.toFixed(2));
    
    // Map score (-1.0 to +1.0) to percentage position (0% to 100%)
    const posPct = ((score + 1.0) / 2.0) * 100.0;
    document.getElementById("sentiment-pointer").style.left = `${posPct}%`;

    const badge = document.getElementById("sentiment-badge");
    badge.innerText = `${sentiment.classification} Sentiment`;
    badge.className = `px-3 py-1 rounded-full text-xs font-bold badge-${sentiment.classification.toLowerCase()}`;

    document.getElementById("sentiment-confidence").innerText = `${(sentiment.confidence * 100).toFixed(0)}% Confidence`;
    document.getElementById("sentiment-engine-tag").innerText = sentiment.engine;

    // Render Drivers
    const driversList = document.getElementById("sentiment-drivers-list");
    driversList.innerHTML = "";
    (sentiment.key_market_drivers || []).forEach(driver => {
        const div = document.createElement("div");
        div.className = "p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-sm text-slate-200 flex items-start gap-3";
        div.innerHTML = `<i data-lucide="check-circle-2" class="w-4 h-4 text-emerald-400 mt-0.5 shrink-0"></i><span>${driver}</span>`;
        driversList.appendChild(div);
    });

    // Render Headlines
    const headlinesContainer = document.getElementById("sentiment-headlines-container");
    headlinesContainer.innerHTML = "";
    (sentiment.headlines || []).forEach(art => {
        const div = document.createElement("div");
        div.className = "glass-card p-4 hover:border-indigo-500/40 transition-colors";
        div.innerHTML = `
            <div class="flex items-center justify-between text-xs text-slate-400 mb-1">
                <span class="font-medium text-indigo-400">${art.publisher}</span>
                <span>${art.published_at}</span>
            </div>
            <h4 class="font-semibold text-sm text-white line-clamp-2">${art.title}</h4>
            <p class="text-xs text-slate-400 mt-2 line-clamp-2">${art.summary}</p>
        `;
        headlinesContainer.appendChild(div);
    });

    if (window.lucide) window.lucide.createIcons();
}

// ==========================================
// TAB 3: Multi-Factor Stock Screener
// ==========================================
async function handleRunScreener() {
    const input = document.getElementById("screener-tickers-input").value;
    const symbols = input.split(",").map(s => s.trim().toUpperCase()).filter(s => s.length > 0);

    try {
        const res = await screenStocks(symbols);
        if (res.success) {
            renderScreenerTable(res.recommendations);
        }
    } catch (err) {
        console.error("Error running screener:", err);
    }
}

function renderScreenerTable(recommendations) {
    const tbody = document.getElementById("screener-table-body");
    tbody.innerHTML = "";

    recommendations.forEach(rec => {
        const tr = document.createElement("tr");
        tr.className = "hover:bg-slate-900/40 transition-colors border-b border-slate-800/40";
        
        const riskClass = rec.risk_rating === 'Low' ? 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30' : (rec.risk_rating === 'High' ? 'text-rose-400 bg-rose-500/10 border-rose-500/30' : 'text-amber-400 bg-amber-500/10 border-amber-500/30');

        const notesList = rec.conviction_notes.map(n => `• ${n}`).join("<br>");

        tr.innerHTML = `
            <td class="py-3.5 px-4 font-bold text-slate-400">#${rec.rank}</td>
            <td class="py-3.5 px-4 font-bold text-white">${rec.symbol} <span class="block text-xs font-normal text-slate-500">${rec.company_name}</span></td>
            <td class="py-3.5 px-4 font-extrabold text-indigo-400 text-base">${rec.composite_score} / 100</td>
            <td class="py-3.5 px-4"><span class="px-2.5 py-0.5 rounded-full text-xs font-semibold border ${riskClass}">${rec.risk_rating} Risk</span></td>
            <td class="py-3.5 px-4 text-slate-300">${rec.sub_scores.technical}</td>
            <td class="py-3.5 px-4 text-slate-300">${rec.sub_scores.fundamental}</td>
            <td class="py-3.5 px-4 text-slate-300">${rec.sub_scores.sentiment}</td>
            <td class="py-3.5 px-4 text-xs text-slate-400 leading-relaxed">${notesList}</td>
        `;
        tbody.appendChild(tr);
    });
}

// ==========================================
// TAB 4: Portfolio Intelligence & AI Mentor
// ==========================================
async function loadPortfolioData() {
    try {
        const portRes = await fetchPortfolio("demo_user_101");
        const mentorRes = await fetchMentorCoaching("demo_user_101");

        if (portRes.success) {
            updatePortfolioUI(portRes.data);
        }

        if (mentorRes.success) {
            updateMentorUI(mentorRes.data);
        }
    } catch (err) {
        console.error("Error loading portfolio data:", err);
    }
}

function updatePortfolioUI(pdata) {
    document.getElementById("port-total-val").innerText = `$${pdata.total_portfolio_value.toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
    document.getElementById("port-unrealized-pl").innerText = `${pdata.total_unrealized_pl >= 0 ? '+' : ''}$${pdata.total_unrealized_pl.toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
    document.getElementById("port-unrealized-pct").innerText = `${pdata.total_pl_pct >= 0 ? '+' : ''}${pdata.total_pl_pct.toFixed(2)}% Total Return`;

    document.getElementById("port-risk-index").innerText = `${pdata.risk_index} / 100`;

    // Render Allocation Chart
    const ctxAlloc = document.getElementById("chart-allocation").getContext("2d");
    if (chartAllocation) chartAllocation.destroy();

    const labels = Object.keys(pdata.sector_exposure);
    const dataVals = Object.values(pdata.sector_exposure);

    chartAllocation = new Chart(ctxAlloc, {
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
}

function updateMentorUI(mdata) {
    document.getElementById("mentor-discipline-score").innerText = `${mdata.discipline_score} / 100`;
    
    const coaching = mdata.ai_mentor_coaching || {};
    document.getElementById("mentor-diagnosis").innerText = `"${coaching.summary_diagnosis || 'Personalized AI coaching insights.'}"`;

    // Render Flaws
    const flawsContainer = document.getElementById("mentor-flaws-list");
    flawsContainer.innerHTML = "";
    (mdata.flagged_behavioral_flaws || []).forEach(flaw => {
        const div = document.createElement("div");
        div.className = "p-3 rounded-xl bg-rose-950/30 border border-rose-800/40 text-xs text-rose-200 flex items-start gap-2.5";
        div.innerHTML = `<i data-lucide="alert-triangle" class="w-4 h-4 text-rose-400 shrink-0 mt-0.5"></i><div><span class="font-bold text-rose-300">[${flaw.type}]</span> ${flaw.description}</div>`;
        flawsContainer.appendChild(div);
    });

    // Render Tips
    const tipsContainer = document.getElementById("mentor-tips-list");
    tipsContainer.innerHTML = "";
    (coaching.actionable_coaching_tips || []).forEach(tip => {
        const div = document.createElement("div");
        div.className = "p-2.5 rounded-lg bg-slate-900/60 border border-slate-800 text-xs text-slate-200 flex items-start gap-2";
        div.innerHTML = `<i data-lucide="arrow-right-circle" class="w-4 h-4 text-indigo-400 shrink-0 mt-0.5"></i><span>${tip}</span>`;
        tipsContainer.appendChild(div);
    });

    if (window.lucide) window.lucide.createIcons();
}

// ==========================================
// TAB 5: Strategy Builder & Backtest Engine
// ==========================================
async function handleRunBacktest() {
    const symbol = document.getElementById("bt-symbol").value.trim().toUpperCase();
    const period = document.getElementById("bt-period").value;
    const capital = parseFloat(document.getElementById("bt-capital").value) || 10000.0;
    const entryRules = document.getElementById("bt-entry-rules").value.split(",").map(r => r.trim()).filter(r => r.length > 0);
    const exitRules = document.getElementById("bt-exit-rules").value.split(",").map(r => r.trim()).filter(r => r.length > 0);

    try {
        const res = await runBacktest(symbol, period, capital, entryRules, exitRules);
        if (res.success) {
            updateBacktestUI(res.data);
        }
    } catch (err) {
        console.error("Error executing backtest:", err);
    }
}

function updateBacktestUI(data) {
    document.getElementById("bt-metric-return").innerText = `${data.total_return_pct >= 0 ? '+' : ''}${data.total_return_pct.toFixed(2)}%`;
    document.getElementById("bt-metric-return-dollars").innerText = `${data.total_return_dollars >= 0 ? '+' : ''}$${data.total_return_dollars.toFixed(2)}`;
    document.getElementById("bt-metric-winrate").innerText = `${data.win_rate_pct.toFixed(1)}%`;
    document.getElementById("bt-metric-trades-count").innerText = `${data.winning_trades} of ${data.total_trades} trades won`;
    document.getElementById("bt-metric-drawdown").innerText = `${data.max_drawdown_pct.toFixed(2)}%`;
    document.getElementById("bt-metric-sharpe").innerText = `${data.sharpe_ratio.toFixed(2)}`;

    // Render Equity Curve Chart
    const dates = data.equity_curve.map(e => e.date);
    const equities = data.equity_curve.map(e => e.equity);

    const ctxEq = document.getElementById("chart-equity-curve").getContext("2d");
    if (chartEquity) chartEquity.destroy();

    chartEquity = new Chart(ctxEq, {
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
}

// Math Helpers
function calculateSMA(data, windowSize) {
    const sma = [];
    for (let i = 0; i < data.length; i++) {
        if (i < windowSize - 1) {
            sma.push(null);
        } else {
            const sum = data.slice(i - windowSize + 1, i + 1).reduce((a, b) => a + b, 0);
            sma.push(sum / windowSize);
        }
    }
    return sma;
}

function calculateRSI(data, period = 14) {
    const rsi = new Array(data.length).fill(null);
    let gains = 0;
    let losses = 0;

    for (let i = 1; i <= period; i++) {
        const diff = data[i] - data[i - 1];
        if (diff >= 0) gains += diff;
        else losses -= diff;
    }

    let avgGain = gains / period;
    let avgLoss = losses / period;
    let rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
    rsi[period] = 100 - (100 / (1 + rs));

    for (let i = period + 1; i < data.length; i++) {
        const diff = data[i] - data[i - 1];
        const gain = diff >= 0 ? diff : 0;
        const loss = diff < 0 ? -diff : 0;

        avgGain = (avgGain * (period - 1) + gain) / period;
        avgLoss = (avgLoss * (period - 1) + loss) / period;
        rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
        rsi[i] = 100 - (100 / (1 + rs));
    }
    return rsi;
}

function calculateMACD(data) {
    const ema12 = calculateEMA(data, 12);
    const ema26 = calculateEMA(data, 26);
    const macdLine = [];
    for (let i = 0; i < data.length; i++) {
        macdLine.push(ema12[i] !== null && ema26[i] !== null ? ema12[i] - ema26[i] : 0);
    }
    const signalLine = calculateEMA(macdLine, 9);
    const histogram = macdLine.map((m, i) => m - (signalLine[i] || 0));

    return { macdLine, signalLine, histogram };
}

function calculateEMA(data, period) {
    const k = 2 / (period + 1);
    const ema = new Array(data.length).fill(null);
    let sum = 0;
    for (let i = 0; i < period; i++) {
        sum += data[i] || 0;
    }
    ema[period - 1] = sum / period;
    for (let i = period; i < data.length; i++) {
        ema[i] = (data[i] * k) + (ema[i - 1] * (1 - k));
    }
    return ema;
}
