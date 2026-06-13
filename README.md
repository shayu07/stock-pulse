# 📊 StockPulse — Real-Time Stock Market Dashboard

StockPulse is a high-performance, real-time financial tracking and visualization dashboard built using Streamlit. It allows users to track and analyze multiple global stocks simultaneously, compute critical technical indicators, and view interactive price charts in real-time.

## 🚀 Features

- 📈 **Interactive Price Charts**: Candlestick, Line, and Area charts using Plotly.
- 📐 **Technical Analysis Indicators**:
  - Simple Moving Averages (MA20 & MA50)
  - Relative Strength Index (RSI-14) with overbought/oversold boundaries
  - Bollinger Bands (20-day SMA + 2x standard deviation envelopes)
- 📊 **Normalized Performance Comparison**: Overlay returns of multiple selected stocks starting from a base index to compare historical growth.
- 📡 **Real-time Live Data**: Integrates directly with the Yahoo Finance API (`yfinance`) for high-fidelity market data.
- 🔄 **Auto-Refresh**: Live updates on a 60-second toggle intervals for tracking live price action.
- 🌍 **Multi-Market Support**: Seamless tracking for global companies (AAPL, TSLA, NVDA) as well as Indian tickers (RELIANCE.NS, TCS.NS, etc.).
- 🌙 **Premium Dark Theme**: Built-in CSS custom styling for a sleek, responsive UI.

---

## 🛠️ Tech Stack

- **Frontend & Framework**: Streamlit
- **Data Visualizations**: Plotly Graph Objects & Plotly Express
- **Market Data API**: Yahoo Finance (`yfinance`)
- **Data Engineering**: Pandas, NumPy
- **Containerization**: Docker

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip (Python package installer)

### Running Locally

1. **Clone & Navigate**
   ```bash
   git clone <your-repo-url>
   cd stock-pulse
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the Streamlit Application**
   ```bash
   streamlit run app.py
   ```

4. **Access StockPulse**
   Open your browser and navigate to the address shown in the terminal (typically **`http://localhost:8501`**).

---

### Running with Docker

1. **Build the Docker Image**
   ```bash
   docker build -t stock-pulse .
   ```

2. **Run the Container**
   ```bash
   docker run -d -p 8501:8501 --name stockpulse-app stock-pulse
   ```

3. **Access StockPulse**
   Open: **`http://localhost:8501`**

---

## 📂 Project Structure

```
stock-pulse/
├── app.py                # Main Streamlit Application & Analysis Logic
├── requirements.txt      # Python Dependencies
└── Dockerfile            # Container definition
```

## 📄 License
This project is open-source and licensed under the [MIT License](LICENSE).
