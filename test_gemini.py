from ai_service import analyze_ticker
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

if __name__ == "__main__":
    print("Testing Ticker Analysis...")
    result = analyze_ticker("AAPL")
    print(result)
