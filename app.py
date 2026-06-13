"""
Real-Time Stock Market Dashboard
Streamlit app with live stock data, interactive charts, and financial indicators.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import yfinance as yf
from datetime import datetime, timedelta
import time

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StockPulse — Real-Time Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #12121a 50%, #0d0d18 100%);
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stSidebar"] {
        background: rgba(15, 15, 25, 0.95) !important;
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #f0f0f5 !important;
    }

    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #8b5cf6, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
        letter-spacing: -1px;
    }

    .subtitle {
        color: #9ca3af;
        font-size: 1rem;
        margin-top: 4px;
    }

    .metric-card {
        background: rgba(20, 20, 35, 0.6);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 20px;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        border-color: rgba(139, 92, 246, 0.3);
        box-shadow: 0 0 30px rgba(139, 92, 246, 0.1);
    }

    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #f0f0f5;
    }

    .metric-label {
        font-size: 0.8rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .positive { color: #10b981 !important; }
    .negative { color: #ef4444 !important; }

    .info-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 12px;
        margin-top: 16px;
    }

    .info-item {
        background: rgba(0,0,0,0.2);
        padding: 12px 16px;
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.04);
    }

    .info-item .label {
        font-size: 0.75rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .info-item .value {
        font-size: 1.05rem;
        font-weight: 600;
        color: #f0f0f5;
        margin-top: 2px;
    }

    div[data-testid="stMetric"] {
        background: rgba(20, 20, 35, 0.6);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 16px 20px;
    }

    div[data-testid="stMetric"] label {
        color: #9ca3af !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #f0f0f5 !important;
        font-weight: 700;
    }

    .stSelectbox label, .stMultiSelect label, .stDateInput label, .stRadio label {
        color: #d1d5db !important;
        font-weight: 500;
    }

    hr {
        border-color: rgba(255,255,255,0.06) !important;
    }

    .stock-header {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 8px;
    }

    .stock-ticker {
        font-size: 1.4rem;
        font-weight: 800;
        color: #8b5cf6;
    }

    .stock-name {
        font-size: 0.95rem;
        color: #9ca3af;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("# 📊 StockPulse")
    st.markdown("*Real-Time Market Dashboard*")
    st.divider()

    # Popular stocks
    POPULAR_STOCKS = {
        "Apple": "AAPL", "Microsoft": "MSFT", "Google": "GOOGL",
        "Amazon": "AMZN", "Tesla": "TSLA", "NVIDIA": "NVDA",
        "Meta": "META", "Netflix": "NFLX", "AMD": "AMD",
        "Reliance (India)": "RELIANCE.NS", "TCS (India)": "TCS.NS",
        "Infosys (India)": "INFY.NS", "HDFC Bank (India)": "HDFCBANK.NS",
        "Wipro (India)": "WIPRO.NS",
    }

    selected_stocks = st.multiselect(
        "📌 Select Stocks",
        options=list(POPULAR_STOCKS.keys()),
        default=["Apple", "Microsoft", "Tesla"],
        help="Choose stocks to track"
    )

    st.divider()

    period_options = {
        "1 Day": "1d", "5 Days": "5d", "1 Month": "1mo",
        "3 Months": "3mo", "6 Months": "6mo", "1 Year": "1y",
        "2 Years": "2y", "5 Years": "5y"
    }
    selected_period = st.selectbox("📅 Time Period", list(period_options.keys()), index=4)

    st.divider()
    chart_type = st.radio("📈 Chart Type", ["Candlestick", "Line", "Area"], index=0)

    st.divider()
    show_volume = st.checkbox("📊 Show Volume", value=True)
    show_ma = st.checkbox("📉 Moving Averages", value=True)
    show_bollinger = st.checkbox("📐 Bollinger Bands", value=False)

    st.divider()
    auto_refresh = st.checkbox("🔄 Auto-refresh (60s)", value=False)

    st.divider()
    st.markdown("---")
    st.caption("Built with ❤️ by Shayu")
    st.caption("Powered by Yahoo Finance API")


# ─── Data Functions ───────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def fetch_stock_data(ticker, period):
    """Fetch stock data from Yahoo Finance."""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        info = stock.info
        return hist, info
    except Exception as e:
        st.error(f"Error fetching {ticker}: {e}")
        return None, None


def calculate_indicators(df):
    """Calculate technical indicators."""
    if df is None or df.empty:
        return df

    # Moving Averages
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA50'] = df['Close'].rolling(window=50).mean()

    # Bollinger Bands
    df['BB_mid'] = df['Close'].rolling(window=20).mean()
    bb_std = df['Close'].rolling(window=20).std()
    df['BB_upper'] = df['BB_mid'] + (bb_std * 2)
    df['BB_lower'] = df['BB_mid'] - (bb_std * 2)

    # RSI
    delta = df['Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # MACD
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = exp1 - exp2
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()

    return df


def format_large_number(num):
    """Format large numbers with suffixes."""
    if num is None:
        return "N/A"
    if num >= 1e12:
        return f"${num/1e12:.2f}T"
    elif num >= 1e9:
        return f"${num/1e9:.2f}B"
    elif num >= 1e6:
        return f"${num/1e6:.2f}M"
    return f"${num:,.2f}"


# ─── Main Content ────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">📊 StockPulse Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Real-time stock market tracking with advanced technical analysis</p>', unsafe_allow_html=True)
st.markdown("")

if not selected_stocks:
    st.warning("👈 Please select at least one stock from the sidebar.")
    st.stop()

period = period_options[selected_period]

# ─── Overview Metrics Row ─────────────────────────────────────────────────────
tickers = [POPULAR_STOCKS[name] for name in selected_stocks]

# Quick overview cards
overview_cols = st.columns(len(selected_stocks))

stock_data_cache = {}

for i, (name, ticker) in enumerate(zip(selected_stocks, tickers)):
    hist, info = fetch_stock_data(ticker, period)

    if hist is not None and not hist.empty:
        stock_data_cache[ticker] = (hist, info, name)
        current = hist['Close'].iloc[-1]
        prev = hist['Close'].iloc[-2] if len(hist) > 1 else current
        change = current - prev
        change_pct = (change / prev) * 100

        with overview_cols[i]:
            st.metric(
                label=f"{name} ({ticker})",
                value=f"${current:.2f}",
                delta=f"{change_pct:+.2f}%"
            )

st.markdown("")

# ─── Detailed Stock Charts ────────────────────────────────────────────────────
for ticker in tickers:
    if ticker not in stock_data_cache:
        continue

    hist, info, name = stock_data_cache[ticker]
    hist = calculate_indicators(hist)

    st.divider()

    # Stock Header
    col_header, col_info = st.columns([2, 1])

    with col_header:
        st.markdown(f'<span class="stock-ticker">{ticker}</span> <span class="stock-name">{name}</span>', unsafe_allow_html=True)

        current_price = hist['Close'].iloc[-1]
        prev_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        daily_change = current_price - prev_price
        daily_pct = (daily_change / prev_price) * 100

        period_start = hist['Close'].iloc[0]
        period_change = current_price - period_start
        period_pct = (period_change / period_start) * 100

        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric("Current Price", f"${current_price:.2f}")
        mc2.metric("Daily Change", f"${daily_change:+.2f}", f"{daily_pct:+.2f}%")
        mc3.metric("Period Change", f"${period_change:+.2f}", f"{period_pct:+.2f}%")
        mc4.metric("Period High", f"${hist['High'].max():.2f}")

    with col_info:
        market_cap = info.get('marketCap', None)
        pe_ratio = info.get('trailingPE', None)
        dividend = info.get('dividendYield', None)
        volume = info.get('volume', None)

        st.markdown(f"""
        <div class="info-grid">
            <div class="info-item"><div class="label">Market Cap</div><div class="value">{format_large_number(market_cap)}</div></div>
            <div class="info-item"><div class="label">P/E Ratio</div><div class="value">{f'{pe_ratio:.2f}' if pe_ratio else 'N/A'}</div></div>
            <div class="info-item"><div class="label">Div Yield</div><div class="value">{f'{dividend*100:.2f}%' if dividend else 'N/A'}</div></div>
            <div class="info-item"><div class="label">Volume</div><div class="value">{f'{volume:,.0f}' if volume else 'N/A'}</div></div>
        </div>
        """, unsafe_allow_html=True)

    # ─── Price Chart ──────────────────────────────────────────────────────────
    fig = go.Figure()

    if chart_type == "Candlestick":
        fig.add_trace(go.Candlestick(
            x=hist.index, open=hist['Open'], high=hist['High'],
            low=hist['Low'], close=hist['Close'], name='OHLC',
            increasing_line_color='#10b981', decreasing_line_color='#ef4444',
            increasing_fillcolor='rgba(16,185,129,0.3)',
            decreasing_fillcolor='rgba(239,68,68,0.3)'
        ))
    elif chart_type == "Line":
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist['Close'], mode='lines', name='Close',
            line=dict(color='#8b5cf6', width=2)
        ))
    else:  # Area
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist['Close'], mode='lines', name='Close',
            fill='tozeroy', line=dict(color='#8b5cf6', width=2),
            fillcolor='rgba(139,92,246,0.1)'
        ))

    if show_ma and 'MA20' in hist.columns:
        fig.add_trace(go.Scatter(x=hist.index, y=hist['MA20'], name='MA20',
                                  line=dict(color='#f59e0b', width=1, dash='dot')))
        fig.add_trace(go.Scatter(x=hist.index, y=hist['MA50'], name='MA50',
                                  line=dict(color='#3b82f6', width=1, dash='dot')))

    if show_bollinger and 'BB_upper' in hist.columns:
        fig.add_trace(go.Scatter(x=hist.index, y=hist['BB_upper'], name='BB Upper',
                                  line=dict(color='rgba(139,92,246,0.4)', width=1)))
        fig.add_trace(go.Scatter(x=hist.index, y=hist['BB_lower'], name='BB Lower',
                                  line=dict(color='rgba(139,92,246,0.4)', width=1),
                                  fill='tonexty', fillcolor='rgba(139,92,246,0.05)'))

    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(gridcolor='rgba(255,255,255,0.04)', rangeslider=dict(visible=False)),
        yaxis=dict(gridcolor='rgba(255,255,255,0.04)', title='Price (USD)'),
        height=450,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        font=dict(family='Inter')
    )

    st.plotly_chart(fig, use_container_width=True)

    # ─── Volume & RSI ─────────────────────────────────────────────────────────
    if show_volume:
        sub_cols = st.columns(2)

        with sub_cols[0]:
            colors = ['#10b981' if hist['Close'].iloc[j] >= hist['Open'].iloc[j] else '#ef4444'
                      for j in range(len(hist))]
            vol_fig = go.Figure(go.Bar(x=hist.index, y=hist['Volume'], marker_color=colors, name='Volume'))
            vol_fig.update_layout(
                template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)', height=200,
                margin=dict(l=0, r=0, t=30, b=0), title='Volume',
                xaxis=dict(gridcolor='rgba(255,255,255,0.04)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.04)'),
                font=dict(family='Inter')
            )
            st.plotly_chart(vol_fig, use_container_width=True)

        with sub_cols[1]:
            if 'RSI' in hist.columns:
                rsi_fig = go.Figure()
                rsi_fig.add_trace(go.Scatter(x=hist.index, y=hist['RSI'], name='RSI',
                                              line=dict(color='#8b5cf6', width=2)))
                rsi_fig.add_hline(y=70, line_dash="dash", line_color="rgba(239,68,68,0.5)")
                rsi_fig.add_hline(y=30, line_dash="dash", line_color="rgba(16,185,129,0.5)")
                rsi_fig.add_hrect(y0=30, y1=70, fillcolor="rgba(139,92,246,0.05)", line_width=0)
                rsi_fig.update_layout(
                    template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)', height=200,
                    margin=dict(l=0, r=0, t=30, b=0), title='RSI (14)',
                    yaxis=dict(range=[0, 100], gridcolor='rgba(255,255,255,0.04)'),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.04)'),
                    font=dict(family='Inter')
                )
                st.plotly_chart(rsi_fig, use_container_width=True)

# ─── Comparison Chart ─────────────────────────────────────────────────────────
if len(tickers) > 1:
    st.divider()
    st.markdown("### 📊 Performance Comparison (Normalized)")

    comp_fig = go.Figure()
    colors = ['#8b5cf6', '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#ec4899', '#06b6d4']

    for i, ticker in enumerate(tickers):
        if ticker in stock_data_cache:
            hist = stock_data_cache[ticker][0]
            name = stock_data_cache[ticker][2]
            normalized = (hist['Close'] / hist['Close'].iloc[0] - 1) * 100
            comp_fig.add_trace(go.Scatter(
                x=hist.index, y=normalized, name=name,
                line=dict(color=colors[i % len(colors)], width=2)
            ))

    comp_fig.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)', height=400,
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis=dict(title='Return (%)', gridcolor='rgba(255,255,255,0.04)'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.04)'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        font=dict(family='Inter')
    )
    st.plotly_chart(comp_fig, use_container_width=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.caption(f"📡 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Data from Yahoo Finance")

# ─── Auto Refresh ─────────────────────────────────────────────────────────────
if auto_refresh:
    time.sleep(60)
    st.rerun()
