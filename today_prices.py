import yfinance as yf
from datetime import datetime, date
from typing import List, Dict, Any
import asyncio
from precio_class import Precio

async def process_today_prices() -> Dict[str, Any]:
    """
    Retrieves today's prices for all distinct tickers in the Precio collection (excluding CETES)
    from Yahoo Finance and updates/inserts them into the database.
    """
    activity_log = []
    processed_count = 0
    updated_count = 0
    error_count = 0
    
    try:
        # Get distinct tickers
        tickers = await Precio.distinct("symbol")
        
        # Filter out CETES
        tickers = [t for t in tickers if "CETES" not in t]
        
        if not tickers:
            return {
                "message": "No tickers found to process",
                "log": ["No tickers found in database."]
            }
            
        activity_log.append(f"Found {len(tickers)} tickers to process.")
        
        # Process each ticker
        # Note: For large numbers, batching might be better, but doing one by one for now for simplicity and better error handling per ticker
        today = date.today()
        
        for ticker in tickers:
            try:
                # Fetch data from Yahoo Finance
                # We fetch 1d and 5d to ensure we get the latest available data point, even if today is a holiday/weekend,
                # but the requirement says "Today Prices", so we should focus on the latest available.
                # However, usually "Today Prices" implies running this after market close or during market.
                
                # Fetching just the latest day
                stock = yf.Ticker(ticker)
                # period="1d" gets the latest trading session
                hist = stock.history(period="1d")
                
                if hist.empty:
                    activity_log.append(f"No data found for {ticker}")
                    continue
                
                # Get the latest row
                latest = hist.iloc[-1]
                latest_date = latest.name.date()
                
                # Check if we already have this record
                existing_precio = await Precio.find(
                    Precio.symbol == ticker,
                    Precio.tradeDate == latest_date
                ).first_or_none()
                
                price_data = {
                    "symbol": ticker,
                    "tradeDate": latest_date,
                    "open": float(latest["Open"]),
                    "high": float(latest["High"]),
                    "low": float(latest["Low"]),
                    "close": float(latest["Close"]),
                    "volume": int(latest["Volume"]),
                    "dividends": float(latest.get("Dividends", 0.0)),
                    "split": float(latest.get("Stock Splits", 0.0)),
                    "updateAt": datetime.utcnow()
                }
                
                if existing_precio:
                    # Update existing
                    for field, value in price_data.items():
                        if field != "createdAt": # Don't touch createdAt
                            setattr(existing_precio, field, value)
                    await existing_precio.save()
                    activity_log.append(f"Updated {ticker} for {latest_date}")
                    updated_count += 1
                else:
                    # Insert new
                    price_data["createdAt"] = datetime.utcnow()
                    new_precio = Precio(**price_data)
                    await new_precio.insert()
                    activity_log.append(f"Inserted {ticker} for {latest_date}")
                    processed_count += 1
                    
            except Exception as e:
                error_count += 1
                activity_log.append(f"Error processing {ticker}: {str(e)}")
                
        return {
            "message": "Process completed",
            "processed": processed_count,
            "updated": updated_count,
            "errors": error_count,
            "log": activity_log
        }
        
    except Exception as e:
        return {
            "message": f"Fatal error in process: {str(e)}",
            "log": activity_log + [f"Fatal error: {str(e)}"]
        }
