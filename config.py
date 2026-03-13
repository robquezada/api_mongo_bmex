from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from usuario_class import Usuario
from portfolio_class import Portfolio
from precio_class import Precio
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
from database_config import CONNECTION_STRING, DATABASE_NAME

class Database:
    client: AsyncIOMotorClient = None

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

database = Database()

async def connect_to_mongo():
    """Create database connection"""
    database.client = AsyncIOMotorClient(CONNECTION_STRING)
    await init_beanie(
        database=database.client[DATABASE_NAME],
        document_models=[
            Usuario,
            Portfolio,
            Precio,
            Symbol,
            Clasificacion,
            AdvisorClientRel,
            Budget,
            CalendarEvent,
            Expense,
            FinancialGoal,
            IncomeSource,
            InvestorProfile,
            Notification,
            Prospect,
            SystemSetting,
            Transaction,
            Watchlist,
        ]
    )
    print(f"Connected to MongoDB database: {DATABASE_NAME}")

async def close_mongo_connection():
    """Close database connection"""
    if database.client:
        database.client.close()
        print("Disconnected from MongoDB")

