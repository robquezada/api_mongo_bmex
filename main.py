"""
FastAPI main application
Bursatil API - Managing usuarios and portfolios with MongoDB
"""
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime, date, timedelta
from typing import List, Optional
from pydantic import EmailStr
import os
import subprocess
import asyncio
import functools
# Import models
from usuario_class import Usuario
from portfolio_class import Portfolio
from precio_class import Precio
from symbol_class import Symbol
from symbol_class import Symbol
from clasificacion_class import Clasificacion
from advisor_client_rel_class import AdvisorClientRel
from budget_class import Budget
from calendar_event_class import CalendarEvent
from expense_class import Expense
from financial_goal_class import FinancialGoal
from income_source_class import IncomeSource
from investor_profile_class import InvestorProfile
from notifications_class import Notification
from prospects_class import Prospect
from system_settings_class import SystemSetting
from transactions_class import Transaction
from watchlists_class import Watchlist
from today_prices import process_today_prices
from ai_service import analyze_ticker, analyze_portfolio

# Import schemas
from schemas import (
    UsuarioCreate, UsuarioUpdate, UsuarioResponse,
    PortfolioCreate, PortfolioUpdate, PortfolioResponse,
    PrecioCreate, PrecioUpdate, PrecioResponse,
    SymbolCreate, SymbolUpdate, SymbolResponse,
    ClasificacionCreate, ClasificacionUpdate, ClasificacionResponse,
    AdvisorClientRelCreate, AdvisorClientRelUpdate, AdvisorClientRelResponse,
    AnalysisRequest, AnalysisResponse, TechAnalysisResponse,
    BudgetCreate, BudgetUpdate, BudgetResponse,
    CalendarEventCreate, CalendarEventUpdate, CalendarEventResponse,
    ExpenseCreate, ExpenseUpdate, ExpenseResponse,
    FinancialGoalCreate, FinancialGoalUpdate, FinancialGoalResponse,
    IncomeSourceCreate, IncomeSourceUpdate, IncomeSourceResponse,
    InvestorProfileCreate, InvestorProfileUpdate, InvestorProfileResponse,
    NotificationCreate, NotificationUpdate, NotificationResponse,
    ProspectCreate, ProspectUpdate, ProspectResponse,
    SystemSettingCreate, SystemSettingUpdate, SystemSettingResponse,
    TransactionCreate, TransactionUpdate, TransactionResponse,
    WatchlistCreate, WatchlistUpdate, WatchlistResponse,
)

# Import database config
from config import connect_to_mongo, close_mongo_connection

# Initialize FastAPI app
app = FastAPI(
    title="Bursatil API",
    description="FastAPI API for managing usuarios and portfolios with MongoDB",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== STARTUP/SHUTDOWN EVENTS ====================

@app.on_event("startup")
async def startup_db_client():
    """Initialize database connection on startup"""
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    """Close database connection on shutdown"""
    await close_mongo_connection()

# ==================== ROOT ENDPOINT ====================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Bursatil API",
        "database": "bursatil",
        "collections": ["usuarios", "portfolios", "precios", "symbols", "clasificaciones"],
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

# ==================== USUARIO ENDPOINTS ====================

@app.post("/usuarios/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED, tags=["Usuarios"])
async def create_usuario(usuario: UsuarioCreate):
    """Create a new usuario"""
    # Check if usuario already exists
    existing_usuario = await Usuario.find_one(Usuario.email == usuario.email)
    if existing_usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario with this email already exists"
        )
    
    # Create usuario with all fields from the request
    usuario_dict = usuario.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    usuario_dict['createdAt'] = current_time
    usuario_dict['updateAt'] = current_time
    
    new_usuario = Usuario(**usuario_dict)
    await new_usuario.insert()
    return new_usuario

@app.get("/usuarios/", response_model=List[UsuarioResponse], tags=["Usuarios"])
async def get_usuarios():
    """Get all usuarios"""
    usuarios = await Usuario.find_all().to_list()
    return usuarios

@app.get("/usuarios/{email}", response_model=UsuarioResponse, tags=["Usuarios"])
async def get_usuario(email: EmailStr):
    """Get a specific usuario by email"""
    usuario = await Usuario.find_one(Usuario.email == email)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario not found"
        )
    return usuario

@app.put("/usuarios/{email}", response_model=UsuarioResponse, tags=["Usuarios"])
async def update_usuario(email: EmailStr, usuario_update: UsuarioUpdate):
    """Update a usuario"""
    usuario = await Usuario.find_one(Usuario.email == email)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario not found"
        )
    
    update_data = usuario_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included (they're auto-managed)
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(usuario, field, value)
    
    # Automatically update the updateAt timestamp
    usuario.updateAt = datetime.utcnow()
    
    await usuario.save()
    return usuario

@app.delete("/usuarios/{email}", status_code=status.HTTP_204_NO_CONTENT, tags=["Usuarios"])
async def delete_usuario(email: EmailStr):
    """Delete a usuario"""
    usuario = await Usuario.find_one(Usuario.email == email)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario not found"
        )
    
    await usuario.delete()
    return None

# ==================== PORTFOLIO ENDPOINTS ====================

@app.post("/portfolios/", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED, tags=["Portfolios"])
async def create_portfolio(portfolio: PortfolioCreate):
    """Create a new portfolio"""
    # Check if portfolio with this email and symbol already exists
    existing_portfolio = await Portfolio.find(
        Portfolio.email == portfolio.email,
        Portfolio.symbol == portfolio.symbol
    ).first_or_none()
    if existing_portfolio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Portfolio with email {portfolio.email} and symbol {portfolio.symbol} already exists"
        )
    
    # Create portfolio with all fields from the request
    portfolio_dict = portfolio.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    portfolio_dict['createdAt'] = current_time
    portfolio_dict['updateAt'] = current_time
    
    new_portfolio = Portfolio(**portfolio_dict)
    await new_portfolio.insert()
    return new_portfolio

@app.get("/portfolios/", response_model=List[PortfolioResponse], tags=["Portfolios"])
async def get_portfolios():
    """Get all portfolios"""
    portfolios = await Portfolio.find_all().to_list()
    return portfolios

@app.get("/portfolios/distinct/emails", response_model=List[str], tags=["Portfolios"])
async def get_distinct_emails():
    """Get all distinct emails present in the portfolios collection"""
    emails = await Portfolio.distinct("email")
    return emails

@app.get("/portfolios/email/{email}", response_model=List[PortfolioResponse], tags=["Portfolios"])
async def get_portfolios_by_email(email: EmailStr):
    """Get all portfolios for a specific user (by email)"""
    portfolios = await Portfolio.find(Portfolio.email == email).to_list()
    return portfolios

@app.get("/portfolios/symbol/{symbol}", response_model=List[PortfolioResponse], tags=["Portfolios"])
async def get_portfolios_by_symbol(symbol: str):
    """Get all portfolios by symbol"""
    portfolios = await Portfolio.find(Portfolio.symbol == symbol).to_list()
    return portfolios

@app.get("/portfolios/{portfolio_id}", response_model=PortfolioResponse, tags=["Portfolios"])
async def get_portfolio(portfolio_id: str):
    """Get a specific portfolio by ID"""
    portfolio = await Portfolio.get(portfolio_id)
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    return portfolio

@app.put("/portfolios/{portfolio_id}", response_model=PortfolioResponse, tags=["Portfolios"])
async def update_portfolio(portfolio_id: str, portfolio_update: PortfolioUpdate):
    """Update a portfolio"""
    portfolio = await Portfolio.get(portfolio_id)
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    update_data = portfolio_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included (they're auto-managed)
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    # Prevent changing email and symbol (they're identifiers)
    update_data.pop('email', None)
    update_data.pop('symbol', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(portfolio, field, value)
    
    # Automatically update the updateAt timestamp
    portfolio.updateAt = datetime.utcnow()
    
    await portfolio.save()
    return portfolio

@app.delete("/portfolios/{portfolio_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Portfolios"])
async def delete_portfolio(portfolio_id: str):
    """Delete a portfolio"""
    portfolio = await Portfolio.get(portfolio_id)
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found"
        )
    
    await portfolio.delete()
    return None

@app.put("/portfolios/valuation/{email}", response_model=List[PortfolioResponse], tags=["Portfolios"])
async def update_portfolios_valuation(email: EmailStr):
    """
    Update market price and valuation for all portfolios of a specific user
    based on the latest available price in the Precios collection.
    """
    # Get all portfolios for the user
    portfolios = await Portfolio.find(Portfolio.email == email).to_list()
    
    updated_portfolios = []
    
    for portfolio in portfolios:
        # Find the latest price for the portfolio's symbol
        # Sort by tradeDate descending to get the most recent one
        latest_price = await Precio.find(
            Precio.symbol == portfolio.symbol
        ).sort("-tradeDate").first_or_none()
        
        if latest_price:
            # Update fields
            portfolio.marketPrice = latest_price.close
            portfolio.valuation = portfolio.quantity * latest_price.close
            portfolio.updateAt = datetime.utcnow()
            
            # Save changes
            await portfolio.save()
            updated_portfolios.append(portfolio)
        else:
            # If no price found, just add the original portfolio to the response list
            updated_portfolios.append(portfolio)
            
    return updated_portfolios


# ==================== PROCESS ENDPOINTS ====================

@app.post("/process/retrieve_prices/{ticker}", status_code=status.HTTP_200_OK, tags=["Process"])
async def run_price_retrieval(ticker: str):
    """
    Run the batch script to retrieve prices for a specific ticker.
    This executes c:/Proyectos/analisis_bursatil/precios_proceso/precios.bat
    """
    script_path = "c:\\Proyectos\\analisis_bursatil\\precios_proceso\\precios.bat"
    working_dir = "c:\\Proyectos\\analisis_bursatil\\precios_proceso"
    
    if not os.path.exists(script_path):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Script not found at {script_path}"
        )

    try:
        # Define the blocking function to run in a separate thread
        def run_script_sync():
            return subprocess.run(
                [script_path, ticker],
                cwd=working_dir,
                capture_output=True,
                text=True,
                shell=True # Required for executing bat files
            )

        # Run the batch file in a separate thread to avoid blocking the event loop
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, run_script_sync)
        
        if result.returncode != 0:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "message": "Process failed",
                    "stdout": result.stdout,
                    "stderr": result.stderr
                }
            )
            
        return {
            "message": f"Process started successfully for {ticker}",
            "stdout": result.stdout
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.post("/process/portfolios/{filename}", status_code=status.HTTP_200_OK, tags=["Process"])
async def run_portfolio_process(filename: str):
    """
    Run the batch script to upload portfolios from a file.
    This executes c:/Proyectos/analisis_bursatil/portfolios_proceso/portfolios.bat with the filename/path.
    """
    script_path = "c:\\Proyectos\\analisis_bursatil\\portfolios_proceso\\portfolios.bat"
    working_dir = "c:\\Proyectos\\analisis_bursatil\\portfolios_proceso"
    
    if not os.path.exists(script_path):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Script not found at {script_path}"
        )

    try:
        # Define the blocking function to run in a separate thread
        def run_script_sync():
            return subprocess.run(
                [script_path, filename],
                cwd=working_dir,
                capture_output=True,
                text=True,
                shell=True # Required for executing bat files
            )

        # Run the batch file in a separate thread to avoid blocking the event loop
        # We are using run_in_executor but waiting for it, effectively making it synchronous for the caller
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, run_script_sync)
        
        if result.returncode != 0:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "message": "Process failed",
                    "stdout": result.stdout,
                    "stderr": result.stderr
                }
            )
            
        return {
            "message": f"Portfolio process started successfully for file {filename}",
            "stdout": result.stdout
        }
        
    except Exception as e:
        print(f"Error running process: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.post("/process/today_prices", status_code=status.HTTP_200_OK, tags=["Process"])
async def run_today_prices():
    """
    Retrieve today's prices for all tickers from Yahoo Finance.
    """
    result = await process_today_prices()
    return result

# ==================== PRECIO ENDPOINTS ====================

@app.post("/precios/", response_model=PrecioResponse, status_code=status.HTTP_201_CREATED, tags=["Precios"])
async def create_precio(precio: PrecioCreate):
    """Create a new precio"""
    # Check if precio with this symbol and tradeDate already exists
    existing_precio = await Precio.find(
        Precio.symbol == precio.symbol,
        Precio.tradeDate == precio.tradeDate
    ).first_or_none()
    if existing_precio:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Precio with symbol {precio.symbol} and tradeDate {precio.tradeDate} already exists"
        )
    
    # Create precio with all fields from the request
    precio_dict = precio.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    precio_dict['createdAt'] = current_time
    precio_dict['updateAt'] = current_time
    
    new_precio = Precio(**precio_dict)
    await new_precio.insert()
    return new_precio

@app.get("/precios/", response_model=List[PrecioResponse], tags=["Precios"])
async def get_precios():
    """Get all precios"""
    precios = await Precio.find_all().to_list()
    return precios

@app.get("/precios/distinct/tickers", response_model=List[str], tags=["Precios"])
async def get_distinct_tickers():
    """Get all distinct tickers present in the prices collection"""
    tickers = await Precio.distinct("symbol")
    return tickers

@app.get("/precios/symbol/{symbol}", response_model=List[PrecioResponse], tags=["Precios"])
async def get_precios_by_symbol(
    symbol: str, 
    start_date: Optional[date] = Query(None, description="Start date (inclusive)"),
    end_date: Optional[date] = Query(None, description="End date (inclusive)")
):
    """Get all precios for a specific symbol, optionally filtered by date range"""
    
    # Build query
    query_filters = [Precio.symbol == symbol]
    
    if start_date:
        query_filters.append(Precio.tradeDate >= start_date)
    if end_date:
        query_filters.append(Precio.tradeDate <= end_date)
        
    precios = await Precio.find(*query_filters).to_list()
    return precios

@app.get("/precios/{precio_id}", response_model=PrecioResponse, tags=["Precios"])
async def get_precio(precio_id: str):
    """Get a specific precio by ID"""
    precio = await Precio.get(precio_id)
    if not precio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Precio not found"
        )
    return precio

@app.put("/precios/{precio_id}", response_model=PrecioResponse, tags=["Precios"])
async def update_precio(precio_id: str, precio_update: PrecioUpdate):
    """Update a precio"""
    precio = await Precio.get(precio_id)
    if not precio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Precio not found"
        )
    
    update_data = precio_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included (they're auto-managed)
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    # Prevent changing symbol and tradeDate (they're identifiers)
    update_data.pop('symbol', None)
    update_data.pop('tradeDate', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(precio, field, value)
    
    # Automatically update the updateAt timestamp
    precio.updateAt = datetime.utcnow()
    
    await precio.save()
    return precio

@app.delete("/precios/{precio_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Precios"])
async def delete_precio(precio_id: str):
    """Delete a precio"""
    precio = await Precio.get(precio_id)
    if not precio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Precio not found"
        )
    
    await precio.delete()
    return None

# ==================== SYMBOL ENDPOINTS ====================

@app.post("/symbols/", response_model=SymbolResponse, status_code=status.HTTP_201_CREATED, tags=["Symbols"])
async def create_symbol(symbol: SymbolCreate):
    """Create a new symbol"""
    # Check if symbol with this ticker already exists
    existing_symbol = await Symbol.find_one(Symbol.ticker == symbol.ticker)
    if existing_symbol:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Symbol with ticker {symbol.ticker} already exists"
        )
    
    # Create symbol with all fields from the request
    symbol_dict = symbol.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    symbol_dict['createdAt'] = current_time
    symbol_dict['updateAt'] = current_time
    
    new_symbol = Symbol(**symbol_dict)
    await new_symbol.insert()
    return new_symbol

@app.get("/symbols/", response_model=List[SymbolResponse], tags=["Symbols"])
async def get_symbols():
    """Get all symbols"""
    symbols = await Symbol.find_all().to_list()
    return symbols

@app.get("/symbols/ticker/{ticker}", response_model=SymbolResponse, tags=["Symbols"])
async def get_symbol_by_ticker(ticker: str):
    """Get a specific symbol by ticker"""
    symbol = await Symbol.find_one(Symbol.ticker == ticker)
    if not symbol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Symbol not found"
        )
    return symbol

@app.get("/symbols/market/{market}", response_model=List[SymbolResponse], tags=["Symbols"])
async def get_symbols_by_market(market: str):
    """Get all symbols for a specific market"""
    symbols = await Symbol.find(Symbol.market == market).to_list()
    return symbols

@app.get("/symbols/{symbol_id}", response_model=SymbolResponse, tags=["Symbols"])
async def get_symbol(symbol_id: str):
    """Get a specific symbol by ID"""
    symbol = await Symbol.get(symbol_id)
    if not symbol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Symbol not found"
        )
    return symbol

@app.put("/symbols/{symbol_id}", response_model=SymbolResponse, tags=["Symbols"])
async def update_symbol(symbol_id: str, symbol_update: SymbolUpdate):
    """Update a symbol"""
    symbol = await Symbol.get(symbol_id)
    if not symbol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Symbol not found"
        )
    
    update_data = symbol_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included (they're auto-managed)
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    # Prevent changing ticker (it's the identifier)
    update_data.pop('ticker', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(symbol, field, value)
    
    # Automatically update the updateAt timestamp
    symbol.updateAt = datetime.utcnow()
    
    await symbol.save()
    return symbol

@app.delete("/symbols/{symbol_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Symbols"])
async def delete_symbol(symbol_id: str):
    """Delete a symbol"""
    symbol = await Symbol.get(symbol_id)
    if not symbol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Symbol not found"
        )
    
    await symbol.delete()
    return None

# ==================== CLASIFICACION ENDPOINTS ====================

@app.post("/clasificaciones/", response_model=ClasificacionResponse, status_code=status.HTTP_201_CREATED, tags=["Clasificaciones"])
async def create_clasificacion(clasificacion: ClasificacionCreate):
    """Create a new clasificacion"""
    # Create clasificacion with all fields from the request
    clasificacion_dict = clasificacion.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    clasificacion_dict['createdAt'] = current_time
    clasificacion_dict['updateAt'] = current_time
    
    new_clasificacion = Clasificacion(**clasificacion_dict)
    await new_clasificacion.insert()
    return new_clasificacion

@app.get("/clasificaciones/", response_model=List[ClasificacionResponse], tags=["Clasificaciones"])
async def get_clasificaciones():
    """Get all clasificaciones"""
    clasificaciones = await Clasificacion.find_all().to_list()
    return clasificaciones

@app.get("/clasificaciones/{clasificacion_id}", response_model=ClasificacionResponse, tags=["Clasificaciones"])
async def get_clasificacion(clasificacion_id: str):
    """Get a specific clasificacion by ID"""
    clasificacion = await Clasificacion.get(clasificacion_id)
    if not clasificacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clasificacion not found"
        )
    return clasificacion

@app.get("/clasificaciones/portfolio/{portfolio_name}", response_model=List[ClasificacionResponse], tags=["Clasificaciones"])
async def get_clasificaciones_by_portfolio(portfolio_name: str):
    """Get all clasificaciones for a specific portfolio"""
    clasificaciones = await Clasificacion.find(Clasificacion.portfolio_name == portfolio_name).to_list()
    return clasificaciones

@app.put("/clasificaciones/{clasificacion_id}", response_model=ClasificacionResponse, tags=["Clasificaciones"])
async def update_clasificacion(clasificacion_id: str, clasificacion_update: ClasificacionUpdate):
    """Update a clasificacion"""
    clasificacion = await Clasificacion.get(clasificacion_id)
    if not clasificacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clasificacion not found"
        )
    
    update_data = clasificacion_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included (they're auto-managed)
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(clasificacion, field, value)
    
    # Automatically update the updateAt timestamp
    clasificacion.updateAt = datetime.utcnow()
    
    await clasificacion.save()
    return clasificacion

@app.delete("/clasificaciones/{clasificacion_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Clasificaciones"])
async def delete_clasificacion(clasificacion_id: str):
    """Delete a clasificacion"""
    clasificacion = await Clasificacion.get(clasificacion_id)
    if not clasificacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clasificacion not found"
        )
    
    await clasificacion.delete()
    return None

# ==================== AI ANALYSIS ENDPOINTS ====================

@app.post("/ai/analyze", response_model=AnalysisResponse, tags=["AI Analysis"])
async def analyze(request: AnalysisRequest):
    """
    Analyze a ticker or a portfolio using Google Gemini AI.
    """
    if request.type == 'ticker':
        result = analyze_ticker(request.value, request.model)
    elif request.type == 'portfolio':
        # Retrieve portfolio items for the given email
        portfolios = await Portfolio.find(Portfolio.email == request.value).to_list()
        
        if not portfolios:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No portfolio found for email {request.value}"
            )
            
        # Format the portfolio for the AI
        portfolio_str = f"Portfolio for {request.value}:\n"
        for p in portfolios:
            portfolio_str += f"- {p.symbol}: {p.quantity} shares, Market Price: {p.marketPrice}, Valuation: {p.valuation}, Type: {p.type}\n"
            
        result = analyze_portfolio(portfolio_str, request.model)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid analysis type. Must be 'ticker' or 'portfolio'."
        )
        
    return AnalysisResponse(result=result)

@app.get("/analysis/tech/{ticker}", response_model=TechAnalysisResponse, tags=["AI Analysis"])
async def get_tech_analysis(ticker: str):
    """
    Get technical analysis data for a specific ticker:
    - Max 52-week close price
    - % change from close to max 52-week
    - 20-day MA
    - % change from close to 20-day MA
    - Signal (Bullish/Bearish based on Close vs 20-day MA)
    """
    # Calculate date range for 52 weeks (365 days)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=365)
    
    # Fetch prices
    prices = await Precio.find(
        Precio.symbol == ticker,
        Precio.tradeDate >= start_date
    ).sort("-tradeDate").to_list()
    
    if not prices:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No price data found for ticker {ticker}"
        )
        
    current_price = prices[0]
    current_close = current_price.close
    
    # Calculate Max 52-week close
    max_52_week_close = max(p.close for p in prices)
    
    # Calculate % change to max 52-week
    if max_52_week_close > 0:
        pct_change_max_52_week = ((current_close - max_52_week_close) / max_52_week_close) * 100
    else:
        pct_change_max_52_week = 0.0
        
    # Calculate 20-day Moving Average
    # We need at least 20 days of data
    if len(prices) < 20:
        # Fallback if less than 20 days, just average what we have or raise error?
        # User might have new tickers. Let's average what we have but warn? 
        # Requirement implies 20-day MA exists. I'll average available if < 20.
        ma_20_day = sum(p.close for p in prices) / len(prices)
    else:
        ma_20_day = sum(p.close for p in prices[:20]) / 20
        
    # Calculate % change to 20-day MA
    if ma_20_day > 0:
        pct_change_ma_20 = ((current_close - ma_20_day) / ma_20_day) * 100
    else:
        pct_change_ma_20 = 0.0
        
    # Determine Signal
    if current_close < ma_20_day:
        signal = "Bearish"
        signal_message = "Close price is lower than 20-day moving average"
    else:
        signal = "Bullish"
        signal_message = "Close price is greater than 20-day moving average"
        
    return TechAnalysisResponse(
        max_52_week_close=max_52_week_close,
        pct_change_max_52_week=pct_change_max_52_week,
        ma_20_day=ma_20_day,
        pct_change_ma_20=pct_change_ma_20,
        signal=signal,
        signal_message=signal_message,
        current_close=current_close
    )



# ==================== ADVISOR CLIENT REL ENDPOINTS ====================

@app.post("/advisor-client-rels/", response_model=AdvisorClientRelResponse, status_code=status.HTTP_201_CREATED, tags=["AdvisorClientRels"])
async def create_advisor_client_rel(rel: AdvisorClientRelCreate):
    """Create a new advisor-client relationship"""
    # Create relationship with all fields from the request
    rel_dict = rel.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    rel_dict['createdAt'] = current_time
    rel_dict['updateAt'] = current_time
    
    new_rel = AdvisorClientRel(**rel_dict)
    await new_rel.insert()
    return new_rel

@app.get("/advisor-client-rels/", response_model=List[AdvisorClientRelResponse], tags=["AdvisorClientRels"])
async def get_advisor_client_rels():
    """Get all advisor-client relationships"""
    rels = await AdvisorClientRel.find_all().to_list()
    return rels

@app.get("/advisor-client-rels/{rel_id}", response_model=AdvisorClientRelResponse, tags=["AdvisorClientRels"])
async def get_advisor_client_rel(rel_id: str):
    """Get a specific relationship by ID"""
    rel = await AdvisorClientRel.get(rel_id)
    if not rel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relationship not found"
        )
    return rel

@app.get("/advisor-client-rels/advisor/{advisor_id}", response_model=List[AdvisorClientRelResponse], tags=["AdvisorClientRels"])
async def get_rels_by_advisor(advisor_id: str):
    """Get all relationships for a specific advisor"""
    rels = await AdvisorClientRel.find(AdvisorClientRel.advisorId == advisor_id).to_list()
    return rels

@app.get("/advisor-client-rels/client/{client_id}", response_model=List[AdvisorClientRelResponse], tags=["AdvisorClientRels"])
async def get_rels_by_client(client_id: str):
    """Get all relationships for a specific client"""
    rels = await AdvisorClientRel.find(AdvisorClientRel.clientId == client_id).to_list()
    return rels

@app.put("/advisor-client-rels/{rel_id}", response_model=AdvisorClientRelResponse, tags=["AdvisorClientRels"])
async def update_advisor_client_rel(rel_id: str, rel_update: AdvisorClientRelUpdate):
    """Update a relationship"""
    rel = await AdvisorClientRel.get(rel_id)
    if not rel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relationship not found"
        )
    
    update_data = rel_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updateAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updateAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(rel, field, value)
    
    # Automatically update the updateAt timestamp
    rel.updateAt = datetime.utcnow()
    
    await rel.save()
    return rel

@app.delete("/advisor-client-rels/{rel_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["AdvisorClientRels"])
async def delete_advisor_client_rel(rel_id: str):
    """Delete a relationship"""
    rel = await AdvisorClientRel.get(rel_id)
    if not rel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relationship not found"
        )
    
    await rel.delete()
    return None

# ==================== BUDGET ENDPOINTS ====================

@app.post("/budgets/", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED, tags=["Budgets"])
async def create_budget(budget: BudgetCreate):
    """Create a new budget"""
    # Create budget with all fields from the request
    budget_dict = budget.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    budget_dict['createdAt'] = current_time
    budget_dict['updatedAt'] = current_time
    
    new_budget = Budget(**budget_dict)
    await new_budget.insert()
    return new_budget

@app.get("/budgets/", response_model=List[BudgetResponse], tags=["Budgets"])
async def get_budgets():
    """Get all budgets"""
    budgets = await Budget.find_all().to_list()
    return budgets

@app.get("/budgets/{budget_id}", response_model=BudgetResponse, tags=["Budgets"])
async def get_budget(budget_id: str):
    """Get a specific budget by ID"""
    budget = await Budget.get(budget_id)
    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )
    return budget

@app.get("/budgets/user/{user_id}", response_model=List[BudgetResponse], tags=["Budgets"])
async def get_budgets_by_user(user_id: str):
    """Get all budgets for a specific user"""
    budgets = await Budget.find(Budget.userId == user_id).to_list()
    return budgets

@app.put("/budgets/{budget_id}", response_model=BudgetResponse, tags=["Budgets"])
async def update_budget(budget_id: str, budget_update: BudgetUpdate):
    """Update a budget"""
    budget = await Budget.get(budget_id)
    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )
    
    update_data = budget_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(budget, field, value)
    
    # Automatically update the updatedAt timestamp
    budget.updatedAt = datetime.utcnow()
    
    await budget.save()
    return budget

@app.delete("/budgets/{budget_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Budgets"])
async def delete_budget(budget_id: str):
    """Delete a budget"""
    budget = await Budget.get(budget_id)
    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )
    
    await budget.delete()
    return None


# ==================== CALENDAR EVENT ENDPOINTS ====================

@app.post("/calendar/events/", response_model=CalendarEventResponse, status_code=status.HTTP_201_CREATED, tags=["Calendar Events"])
async def create_calendar_event(event: CalendarEventCreate):
    """Create a new calendar event"""
    # Create event with all fields from the request
    event_dict = event.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    event_dict['createdAt'] = current_time
    event_dict['updatedAt'] = current_time
    
    new_event = CalendarEvent(**event_dict)
    await new_event.insert()
    return new_event

@app.get("/calendar/events/", response_model=List[CalendarEventResponse], tags=["Calendar Events"])
async def get_calendar_events():
    """Get all calendar events"""
    events = await CalendarEvent.find_all().to_list()
    return events

@app.get("/calendar/events/user/{userId}", response_model=List[CalendarEventResponse], tags=["Calendar Events"])
async def get_calendar_events_by_user(userId: str):
    """Get all calendar events for a specific user"""
    events = await CalendarEvent.find(CalendarEvent.userId == userId).to_list()
    return events

@app.get("/calendar/events/{event_id}", response_model=CalendarEventResponse, tags=["Calendar Events"])
async def get_calendar_event(event_id: str):
    """Get a specific calendar event by ID"""
    event = await CalendarEvent.get(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calendar event not found"
        )
    return event

@app.put("/calendar/events/{event_id}", response_model=CalendarEventResponse, tags=["Calendar Events"])
async def update_calendar_event(event_id: str, event_update: CalendarEventUpdate):
    """Update a calendar event"""
    event = await CalendarEvent.get(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calendar event not found"
        )
    
    update_data = event_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(event, field, value)
    
    # Automatically update the updatedAt timestamp
    event.updatedAt = datetime.utcnow()
    
    await event.save()
    return event

@app.delete("/calendar/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Calendar Events"])
async def delete_calendar_event(event_id: str):
    """Delete a calendar event"""
    event = await CalendarEvent.get(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calendar event not found"
        )
    
    await event.delete()
    return None


# ==================== EXPENSE ENDPOINTS ====================

@app.post("/expenses/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED, tags=["Expenses"])
async def create_expense(expense: ExpenseCreate):
    """Create a new expense"""
    # Create expense with all fields from the request
    expense_dict = expense.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    expense_dict['createdAt'] = current_time
    expense_dict['updatedAt'] = current_time
    
    new_expense = Expense(**expense_dict)
    await new_expense.insert()
    return new_expense

@app.get("/expenses/", response_model=List[ExpenseResponse], tags=["Expenses"])
async def get_expenses():
    """Get all expenses"""
    expenses = await Expense.find_all().to_list()
    return expenses

@app.get("/expenses/user/{userId}", response_model=List[ExpenseResponse], tags=["Expenses"])
async def get_expenses_by_user(userId: str):
    """Get all expenses for a specific user"""
    expenses = await Expense.find(Expense.userId == userId).to_list()
    return expenses

@app.get("/expenses/budget/{budgetId}", response_model=List[ExpenseResponse], tags=["Expenses"])
async def get_expenses_by_budget(budgetId: str):
    """Get all expenses for a specific budget"""
    expenses = await Expense.find(Expense.budgetId == budgetId).to_list()
    return expenses

@app.get("/expenses/category/{categoryId}", response_model=List[ExpenseResponse], tags=["Expenses"])
async def get_expenses_by_category(categoryId: str):
    """Get all expenses for a specific category"""
    expenses = await Expense.find(Expense.categoryId == categoryId).to_list()
    return expenses

@app.get("/expenses/{expense_id}", response_model=ExpenseResponse, tags=["Expenses"])
async def get_expense(expense_id: str):
    """Get a specific expense by ID"""
    expense = await Expense.get(expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    return expense

@app.put("/expenses/{expense_id}", response_model=ExpenseResponse, tags=["Expenses"])
async def update_expense(expense_id: str, expense_update: ExpenseUpdate):
    """Update an expense"""
    expense = await Expense.get(expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    
    update_data = expense_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(expense, field, value)
    
    # Automatically update the updatedAt timestamp
    expense.updatedAt = datetime.utcnow()
    
    await expense.save()
    return expense

@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Expenses"])
async def delete_expense(expense_id: str):
    """Delete an expense"""
    expense = await Expense.get(expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    
    await expense.delete()
    return None

# ==================== ERROR HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

# ==================== FINANCIAL GOAL ENDPOINTS ====================

@app.post("/financial-goals/", response_model=FinancialGoalResponse, status_code=status.HTTP_201_CREATED, tags=["Financial Goals"])
async def create_financial_goal(goal: FinancialGoalCreate):
    """Create a new financial goal"""
    # Create goal with all fields from the request
    goal_dict = goal.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    goal_dict['createdAt'] = current_time
    goal_dict['updatedAt'] = current_time
    
    new_goal = FinancialGoal(**goal_dict)
    await new_goal.insert()
    return new_goal

@app.get("/financial-goals/", response_model=List[FinancialGoalResponse], tags=["Financial Goals"])
async def get_financial_goals():
    """Get all financial goals"""
    goals = await FinancialGoal.find_all().to_list()
    return goals

@app.get("/financial-goals/user/{userId}", response_model=List[FinancialGoalResponse], tags=["Financial Goals"])
async def get_financial_goals_by_user(userId: str):
    """Get all financial goals for a specific user"""
    goals = await FinancialGoal.find(FinancialGoal.userId == userId).to_list()
    return goals

@app.get("/financial-goals/{goal_id}", response_model=FinancialGoalResponse, tags=["Financial Goals"])
async def get_financial_goal(goal_id: str):
    """Get a specific financial goal by ID"""
    goal = await FinancialGoal.get(goal_id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial goal not found"
        )
    return goal

@app.put("/financial-goals/{goal_id}", response_model=FinancialGoalResponse, tags=["Financial Goals"])
async def update_financial_goal(goal_id: str, goal_update: FinancialGoalUpdate):
    """Update a financial goal"""
    goal = await FinancialGoal.get(goal_id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial goal not found"
        )
    
    update_data = goal_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(goal, field, value)
    
    # Automatically update the updatedAt timestamp
    goal.updatedAt = datetime.utcnow()
    
    await goal.save()
    return goal

@app.delete("/financial-goals/{goal_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Financial Goals"])
async def delete_financial_goal(goal_id: str):
    """Delete a financial goal"""
    goal = await FinancialGoal.get(goal_id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial goal not found"
        )
    
    await goal.delete()
    return None


# ==================== INCOME SOURCE ENDPOINTS ====================

@app.post("/income-sources/", response_model=IncomeSourceResponse, status_code=status.HTTP_201_CREATED, tags=["Income Sources"])
async def create_income_source(income_source: IncomeSourceCreate):
    """Create a new income source"""
    # Create income source with all fields from the request
    income_source_dict = income_source.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    income_source_dict['createdAt'] = current_time
    income_source_dict['updatedAt'] = current_time
    
    new_income_source = IncomeSource(**income_source_dict)
    await new_income_source.insert()
    return new_income_source

@app.get("/income-sources/", response_model=List[IncomeSourceResponse], tags=["Income Sources"])
async def get_income_sources():
    """Get all income sources"""
    income_sources = await IncomeSource.find_all().to_list()
    return income_sources

@app.get("/income-sources/user/{userId}", response_model=List[IncomeSourceResponse], tags=["Income Sources"])
async def get_income_sources_by_user(userId: str):
    """Get all income sources for a specific user"""
    income_sources = await IncomeSource.find(IncomeSource.userId == userId).to_list()
    return income_sources

@app.get("/income-sources/{id}", response_model=IncomeSourceResponse, tags=["Income Sources"])
async def get_income_source(id: str):
    """Get a specific income source by ID"""
    income_source = await IncomeSource.get(id)
    if not income_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Income source not found"
        )
    return income_source

@app.put("/income-sources/{id}", response_model=IncomeSourceResponse, tags=["Income Sources"])
async def update_income_source(id: str, income_source_update: IncomeSourceUpdate):
    """Update an income source"""
    income_source = await IncomeSource.get(id)
    if not income_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Income source not found"
        )
    
    update_data = income_source_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(income_source, field, value)
    
    # Automatically update the updatedAt timestamp
    income_source.updatedAt = datetime.utcnow()
    
    await income_source.save()
    return income_source

@app.delete("/income-sources/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Income Sources"])
async def delete_income_source(id: str):
    """Delete an income source"""
    income_source = await IncomeSource.get(id)
    if not income_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Income source not found"
        )
    
    await income_source.delete()
    return None


# ==================== INVESTOR PROFILE ROUTES ====================

@app.post("/investor-profiles/", response_model=InvestorProfileResponse, status_code=status.HTTP_201_CREATED, tags=["Investor Profiles"])
async def create_investor_profile(profile: InvestorProfileCreate):
    """Create a new investor profile"""
    # Create profile with all fields from the request
    profile_dict = profile.model_dump()
    
    # Automatically set timestamps
    current_time = datetime.utcnow()
    profile_dict['createdAt'] = current_time
    profile_dict['updatedAt'] = current_time
    
    new_profile = InvestorProfile(**profile_dict)
    await new_profile.insert()
    return new_profile

@app.get("/investor-profiles/", response_model=List[InvestorProfileResponse], tags=["Investor Profiles"])
async def get_investor_profiles():
    """Get all investor profiles"""
    profiles = await InvestorProfile.find_all().to_list()
    return profiles

@app.get("/investor-profiles/user/{userId}", response_model=List[InvestorProfileResponse], tags=["Investor Profiles"])
async def get_investor_profiles_by_user(userId: str):
    """Get all investor profiles for a specific user"""
    profiles = await InvestorProfile.find(InvestorProfile.userId == userId).to_list()
    return profiles

@app.get("/investor-profiles/{id}", response_model=InvestorProfileResponse, tags=["Investor Profiles"])
async def get_investor_profile(id: str):
    """Get a specific investor profile by ID"""
    profile = await InvestorProfile.get(id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investor profile not found"
        )
    return profile

@app.put("/investor-profiles/{id}", response_model=InvestorProfileResponse, tags=["Investor Profiles"])
async def update_investor_profile(id: str, profile_update: InvestorProfileUpdate):
    """Update an investor profile"""
    profile = await InvestorProfile.get(id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investor profile not found"
        )
    
    update_data = profile_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Remove createdAt and updatedAt if somehow included
    update_data.pop('createdAt', None)
    update_data.pop('updatedAt', None)
    
    # Update all provided fields
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    # Automatically update the updatedAt timestamp
    profile.updatedAt = datetime.utcnow()
    
    await profile.save()
    return profile

@app.delete("/investor-profiles/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Investor Profiles"])
async def delete_investor_profile(id: str):
    """Delete an investor profile"""
    profile = await InvestorProfile.get(id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investor profile not found"
        )
    
    await profile.delete()
    return None


# ==================== NOTIFICATION ROUTES ====================

@app.post("/notifications/", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED, tags=["Notifications"])
async def create_notification(notification: NotificationCreate):
    """Create a new notification"""
    notification_dict = notification.model_dump()
    notification_dict["createdAt"] = datetime.utcnow()

    new_notification = Notification(**notification_dict)
    await new_notification.insert()
    return new_notification


@app.get("/notifications/", response_model=List[NotificationResponse], tags=["Notifications"])
async def get_notifications():
    """Get all notifications"""
    notifications = await Notification.find_all().to_list()
    return notifications


@app.get("/notifications/user/{userId}", response_model=List[NotificationResponse], tags=["Notifications"])
async def get_notifications_by_user(userId: str):
    """Get notifications for a specific user"""
    notifications = await Notification.find(Notification.userId == userId).to_list()
    return notifications


@app.get("/notifications/{id}", response_model=NotificationResponse, tags=["Notifications"])
async def get_notification(id: str):
    """Get a specific notification by ID"""
    notification = await Notification.get(id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    return notification


@app.put("/notifications/{id}", response_model=NotificationResponse, tags=["Notifications"])
async def update_notification(id: str, notification_update: NotificationUpdate):
    """Update a notification"""
    notification = await Notification.get(id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    update_data = notification_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_data.items():
        setattr(notification, field, value)

    await notification.save()
    return notification


@app.delete("/notifications/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Notifications"])
async def delete_notification(id: str):
    """Delete a notification"""
    notification = await Notification.get(id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    await notification.delete()
    return None


# ==================== PROSPECT ROUTES ====================

@app.post("/prospects/", response_model=ProspectResponse, status_code=status.HTTP_201_CREATED, tags=["Prospects"])
async def create_prospect(prospect: ProspectCreate):
    """Create a new prospect"""
    prospect_dict = prospect.model_dump()
    prospect_dict["createdAt"] = datetime.utcnow()
    prospect_dict["updatedAt"] = datetime.utcnow()

    new_prospect = Prospect(**prospect_dict)
    await new_prospect.insert()
    return new_prospect


@app.get("/prospects/", response_model=List[ProspectResponse], tags=["Prospects"])
async def get_prospects():
    """Get all prospects"""
    prospects = await Prospect.find_all().to_list()
    return prospects


@app.get("/prospects/advisor/{advisorId}", response_model=List[ProspectResponse], tags=["Prospects"])
async def get_prospects_by_advisor(advisorId: str):
    """Get all prospects for a specific advisor"""
    prospects = await Prospect.find(Prospect.advisorId == advisorId).to_list()
    return prospects


@app.get("/prospects/{id}", response_model=ProspectResponse, tags=["Prospects"])
async def get_prospect(id: str):
    """Get a specific prospect by ID"""
    prospect = await Prospect.get(id)
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect not found",
        )
    return prospect


@app.put("/prospects/{id}", response_model=ProspectResponse, tags=["Prospects"])
async def update_prospect(id: str, prospect_update: ProspectUpdate):
    """Update a prospect"""
    prospect = await Prospect.get(id)
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect not found",
        )

    update_data = prospect_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_data.items():
        setattr(prospect, field, value)

    prospect.updatedAt = datetime.utcnow()
    await prospect.save()
    return prospect


@app.delete("/prospects/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Prospects"])
async def delete_prospect(id: str):
    """Delete a prospect"""
    prospect = await Prospect.get(id)
    if not prospect:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prospect not found",
        )

    await prospect.delete()
    return None


# ==================== SYSTEM SETTINGS ROUTES ====================

@app.post("/system-settings/", response_model=SystemSettingResponse, status_code=status.HTTP_201_CREATED, tags=["System Settings"])
async def create_system_setting(setting: SystemSettingCreate):
    """Create a new system setting"""
    from system_settings_class import SystemSetting  # avoid circular import tools issue

    setting_dict = setting.model_dump()
    setting_dict["lastModified"] = datetime.utcnow()

    new_setting = SystemSetting(**setting_dict)
    await new_setting.insert()
    return new_setting


@app.get("/system-settings/", response_model=List[SystemSettingResponse], tags=["System Settings"])
async def get_system_settings():
    """Get all system settings"""
    settings = await SystemSetting.find_all().to_list()
    return settings


@app.get("/system-settings/{key}", response_model=SystemSettingResponse, tags=["System Settings"])
async def get_system_setting(key: str):
    """Get a specific system setting by key"""
    setting = await SystemSetting.find_one(SystemSetting.key == key)
    if not setting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="System setting not found",
        )
    return setting


@app.put("/system-settings/{key}", response_model=SystemSettingResponse, tags=["System Settings"])
async def update_system_setting(key: str, setting_update: SystemSettingUpdate):
    """Update a system setting"""
    setting = await SystemSetting.find_one(SystemSetting.key == key)
    if not setting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="System setting not found",
        )

    update_data = setting_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_data.items():
        setattr(setting, field, value)

    setting.lastModified = datetime.utcnow()
    await setting.save()
    return setting


@app.delete("/system-settings/{key}", status_code=status.HTTP_204_NO_CONTENT, tags=["System Settings"])
async def delete_system_setting(key: str):
    """Delete a system setting"""
    setting = await SystemSetting.find_one(SystemSetting.key == key)
    if not setting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="System setting not found",
        )

    await setting.delete()
    return None


# ==================== TRANSACTION ROUTES ====================

@app.post("/transactions/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED, tags=["Transactions"])
async def create_transaction(transaction: TransactionCreate):
    """Create a new transaction"""
    transaction_dict = transaction.model_dump()
    transaction_dict["createdAt"] = datetime.utcnow()
    transaction_dict["updatedAt"] = datetime.utcnow()

    new_transaction = Transaction(**transaction_dict)
    await new_transaction.insert()
    return new_transaction


@app.get("/transactions/", response_model=List[TransactionResponse], tags=["Transactions"])
async def get_transactions():
    """Get all transactions"""
    transactions = await Transaction.find_all().to_list()
    return transactions


@app.get("/transactions/user/{userId}", response_model=List[TransactionResponse], tags=["Transactions"])
async def get_transactions_by_user(userId: str):
    """Get all transactions for a specific user"""
    transactions = await Transaction.find(Transaction.userId == userId).to_list()
    return transactions


@app.get("/transactions/portfolio/{portfolioId}", response_model=List[TransactionResponse], tags=["Transactions"])
async def get_transactions_by_portfolio(portfolioId: str):
    """Get all transactions for a specific portfolio"""
    transactions = await Transaction.find(Transaction.portfolioId == portfolioId).to_list()
    return transactions


@app.get("/transactions/{id}", response_model=TransactionResponse, tags=["Transactions"])
async def get_transaction(id: str):
    """Get a specific transaction by ID"""
    transaction = await Transaction.get(id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )
    return transaction


@app.put("/transactions/{id}", response_model=TransactionResponse, tags=["Transactions"])
async def update_transaction(id: str, transaction_update: TransactionUpdate):
    """Update a transaction"""
    transaction = await Transaction.get(id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    update_data = transaction_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_data.items():
        setattr(transaction, field, value)

    transaction.updatedAt = datetime.utcnow()
    await transaction.save()
    return transaction


@app.delete("/transactions/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Transactions"])
async def delete_transaction(id: str):
    """Delete a transaction"""
    transaction = await Transaction.get(id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    await transaction.delete()
    return None


# ==================== WATCHLIST ROUTES ====================

@app.post("/watchlists/", response_model=WatchlistResponse, status_code=status.HTTP_201_CREATED, tags=["Watchlists"])
async def create_watchlist(watchlist: WatchlistCreate):
    """Create a new watchlist"""
    watchlist_dict = watchlist.model_dump()
    watchlist_dict["createdAt"] = datetime.utcnow()
    watchlist_dict["updatedAt"] = datetime.utcnow()

    new_watchlist = Watchlist(**watchlist_dict)
    await new_watchlist.insert()
    return new_watchlist


@app.get("/watchlists/", response_model=List[WatchlistResponse], tags=["Watchlists"])
async def get_watchlists():
    """Get all watchlists"""
    watchlists = await Watchlist.find_all().to_list()
    return watchlists


@app.get("/watchlists/user/{userId}", response_model=List[WatchlistResponse], tags=["Watchlists"])
async def get_watchlists_by_user(userId: str):
    """Get all watchlists for a specific user"""
    watchlists = await Watchlist.find(Watchlist.userId == userId).to_list()
    return watchlists


@app.get("/watchlists/{id}", response_model=WatchlistResponse, tags=["Watchlists"])
async def get_watchlist(id: str):
    """Get a specific watchlist by ID"""
    watchlist = await Watchlist.get(id)
    if not watchlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist not found",
        )
    return watchlist


@app.put("/watchlists/{id}", response_model=WatchlistResponse, tags=["Watchlists"])
async def update_watchlist(id: str, watchlist_update: WatchlistUpdate):
    """Update a watchlist"""
    watchlist = await Watchlist.get(id)
    if not watchlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist not found",
        )

    update_data = watchlist_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_data.items():
        setattr(watchlist, field, value)

    watchlist.updatedAt = datetime.utcnow()
    await watchlist.save()
    return watchlist


@app.delete("/watchlists/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Watchlists"])
async def delete_watchlist(id: str):
    """Delete a watchlist"""
    watchlist = await Watchlist.get(id)
    if not watchlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist not found",
        )

    await watchlist.delete()
    return None

