import yfinance as yf
import sys

try:
    print("Testing yfinance...")
    ticker = "AAPL"
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1d")
    
    if hist.empty:
        print("yfinance fetched empty data, but it ran.")
    else:
        print(f"Success! Last price for {ticker}: {hist.iloc[-1]['Close']}")
        
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
