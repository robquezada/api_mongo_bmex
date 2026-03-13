from google import genai
import os
from config import GOOGLE_API_KEY

# Configure Gemini Client
client = None
if GOOGLE_API_KEY:
    client = genai.Client(api_key=GOOGLE_API_KEY)

def analyze_ticker(ticker: str, model: str = 'gemini-2.0-flash') -> str:
    """
    Sends a prompt to Gemini to analyze a specific ticker.
    """
    if not client:
        return "Error: Google API Key not found."
        
    try:
        prompt = f"Would you recommend buy, sell or hold ticker {ticker}? Please provide a detailed analysis based on current market trends and data if available."
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Error analyzing ticker: {str(e)}"

def analyze_portfolio(portfolio_data: str, model: str = 'gemini-2.0-flash') -> str:
    """
    Sends a prompt to Gemini to analyze a portfolio.
    """
    if not client:
        return "Error: Google API Key not found."

    try:
        prompt = f"Analyse the following portfolio and recommend action on it. \n\nPortfolio Data:\n{portfolio_data}"
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Error analyzing portfolio: {str(e)}"
