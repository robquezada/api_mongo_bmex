"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, ConfigDict, field_serializer, field_validator, model_validator
from datetime import date, datetime
from typing import Optional, Union, Any, List
from bson import ObjectId
from Permissions import Permissions
from FeeStructure import FeeStructure
from budget_item_class import BudgetItem
from budget_alert_class import BudgetAlert
from budget_category_class import BudgetCategory
from income_source_class import AccountInfo, TaxInfo
from notifications_class import RelatedEntity
from watchlists_class import WatchlistSymbol
from investor_profile_class import RiskTolerance, InvestmentPreferences, FinancialInfo

# ==================== USUARIO SCHEMAS ====================

class UsuarioCreate(BaseModel):
    email: EmailStr
    password: str
    role: str
    firstname: str
    lastname: str
    phone: str
    address: str
    dateofbirth: date
    joindate: date
    profilePicture: str
    language: str
    timezone: str
    status: str
    # createdAt and updateAt are automatically set, not required in request

class UsuarioUpdate(BaseModel):
    password: Optional[str] = None
    role: Optional[str] = None
    firstname: Optional[str] = None
    lastname: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    dateofbirth: Optional[date] = None
    joindate: Optional[date] = None
    profilePicture: Optional[str] = None
    language: Optional[str] = None
    timezone: Optional[str] = None
    status: Optional[str] = None
    # createdAt and updateAt are automatically updated, not allowed in request

class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    email: str
    role: str
    firstname: str
    lastname: str
    phone: str
    address: str
    dateofbirth: date
    joindate: date
    profilePicture: str
    language: str
    timezone: str
    status: str
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    # password is excluded for security

# ==================== PORTFOLIO SCHEMAS ====================

class PortfolioCreate(BaseModel):
    name: str
    type: str
    email: EmailStr
    symbol: str
    custodian: str
    quantity: float
    marketPrice: float
    valuation: float
    cost: float
    cost: float
    isActive: bool
    currency: Optional[str] = None
    # createdAt and updateAt are automatically set, not required in request

class PortfolioUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    custodian: Optional[str] = None
    quantity: Optional[float] = None
    marketPrice: Optional[float] = None
    valuation: Optional[float] = None
    cost: Optional[float] = None
    cost: Optional[float] = None
    isActive: Optional[bool] = None
    currency: Optional[str] = None
    # createdAt and updateAt are automatically updated, not allowed in request
    # email and symbol cannot be updated (used as identifiers)

class PortfolioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    name: str
    type: str
    email: str
    symbol: str
    custodian: str
    quantity: float
    marketPrice: float
    valuation: float
    cost: float
    cost: float
    isActive: bool
    currency: Optional[str] = None
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        """Convert ObjectId to string for id field when receiving Beanie document"""
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        """Convert ObjectId to string as fallback"""
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None

# ==================== PRECIO SCHEMAS ====================

class PrecioCreate(BaseModel):
    symbol: str
    tradeDate: date
    open: float
    high: float
    low: float
    close: float
    volume: int
    dividends: float
    split: float
    # createdAt and updateAt are automatically set, not required in request

class PrecioUpdate(BaseModel):
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: Optional[float] = None
    volume: Optional[int] = None
    dividends: Optional[float] = None
    split: Optional[float] = None
    # createdAt and updateAt are automatically updated, not allowed in request
    # symbol and tradeDate cannot be updated (used as identifiers)

class PrecioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    symbol: str
    tradeDate: date
    open: float
    high: float
    low: float
    close: float
    volume: int
    dividends: float
    split: float
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        """Convert ObjectId to string for id field when receiving Beanie document"""
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        """Convert ObjectId to string as fallback"""
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None

# ==================== SYMBOL SCHEMAS ====================

class SymbolCreate(BaseModel):
    ticker: str
    type: str
    market: str
    marketPrice: float
    currency: Optional[str] = None
    # createdAt and updateAt are automatically set, not required in request

class SymbolUpdate(BaseModel):
    type: Optional[str] = None
    market: Optional[str] = None
    marketPrice: Optional[float] = None
    currency: Optional[str] = None
    # createdAt and updateAt are automatically updated, not allowed in request
    # ticker cannot be updated (used as identifier)

class SymbolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    ticker: str
    type: str
    market: str
    marketPrice: float
    currency: Optional[str] = None
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        """Convert ObjectId to string for id field when receiving Beanie document"""
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        """Convert ObjectId to string as fallback"""
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== CLASIFICACION SCHEMAS ====================

class ClasificacionCreate(BaseModel):
    portfolio_name: str
    type: str
    email: EmailStr
    equities_pct: float
    debt_pct: float
    crypto_pct: float
    derivatives_pct: float
    other_pct: float
    # createdAt and updateAt are automatically set, not required in request

class ClasificacionUpdate(BaseModel):
    portfolio_name: Optional[str] = None
    type: Optional[str] = None
    email: Optional[EmailStr] = None
    equities_pct: Optional[float] = None
    debt_pct: Optional[float] = None
    crypto_pct: Optional[float] = None
    derivatives_pct: Optional[float] = None
    other_pct: Optional[float] = None
    # createdAt and updateAt are automatically updated, not allowed in request

class ClasificacionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    portfolio_name: str
    type: str
    email: str
    equities_pct: float
    debt_pct: float
    crypto_pct: float
    derivatives_pct: float
    other_pct: float
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        """Convert ObjectId to string for id field when receiving Beanie document"""
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        """Convert ObjectId to string as fallback"""
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None

# ==================== AI ANALYSIS SCHEMAS ====================

class AnalysisRequest(BaseModel):
    type: str # 'ticker' or 'portfolio'
    value: str # Ticker symbol or Email (for portfolio)
    model: Optional[str] = "gemini-2.0-flash"

class AnalysisResponse(BaseModel):
    result: str

class TechAnalysisResponse(BaseModel):
    max_52_week_close: float
    pct_change_max_52_week: float
    ma_20_day: float
    pct_change_ma_20: float
    signal: str # "Bullish" or "Bearish" (or just the color logic)
    signal_message: str
    current_close: float

# ==================== ADVISOR CLIENT REL SCHEMAS ====================

class AdvisorClientRelCreate(BaseModel):
    advisorId: str
    clientId: str
    status: str
    relationshipType: str
    permissions: Permissions
    serviceLevel: str
    feeStructure: FeeStructure
    startDate: date
    endDate: date
    notes: str
    # createdAt and updateAt are automatically set

class AdvisorClientRelUpdate(BaseModel):
    status: Optional[str] = None
    relationshipType: Optional[str] = None
    permissions: Optional[Permissions] = None
    serviceLevel: Optional[str] = None
    feeStructure: Optional[FeeStructure] = None
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    notes: Optional[str] = None
    # createdAt and updateAt are automatically updated

class AdvisorClientRelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    advisorId: str
    clientId: str
    status: str
    relationshipType: str
    permissions: Permissions
    serviceLevel: str
    feeStructure: FeeStructure
    startDate: date
    endDate: date
    notes: str
    createdAt: Optional[datetime] = None
    updateAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== BUDGET SCHEMAS ====================

class BudgetItemCreate(BaseModel):
    description: str
    amount: float
    spent: float
    period: str
    isActive: bool
    isRecurring: bool
    frequency: str
    lastUpdated: Optional[datetime] = None

class BudgetItemUpdate(BaseModel):
    description: Optional[str] = None
    amount: Optional[float] = None
    spent: Optional[float] = None
    period: Optional[str] = None
    isActive: Optional[bool] = None
    isRecurring: Optional[bool] = None
    frequency: Optional[str] = None
    lastUpdated: Optional[datetime] = None

class BudgetAlertCreate(BaseModel):
    category: str
    percentage: float
    severity: str
    message: str
    date: Optional[datetime] = None

class BudgetAlertUpdate(BaseModel):
    category: Optional[str] = None
    percentage: Optional[float] = None
    severity: Optional[str] = None
    message: Optional[str] = None
    date: Optional[datetime] = None

class BudgetCategoryCreate(BaseModel):
    name: str
    icon: str
    color: str
    budgetLimit: float
    totalSpent: float
    plannedAmount: float
    items: List[BudgetItemCreate] = []

class BudgetCategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    budgetLimit: Optional[float] = None
    totalSpent: Optional[float] = None
    plannedAmount: Optional[float] = None
    items: Optional[List[BudgetItemCreate]] = None

class BudgetCreate(BaseModel):
    userId: str
    name: str
    period: str
    year: int
    month: Optional[int] = None
    categories: List[BudgetCategoryCreate] = []
    totalBudget: float
    totalSpent: float
    totalPlanned: float
    alerts: List[BudgetAlertCreate] = []
    isActive: bool
    # createdAt and updatedAt are automatically set

class BudgetUpdate(BaseModel):
    name: Optional[str] = None
    period: Optional[str] = None
    year: Optional[int] = None
    month: Optional[int] = None
    categories: Optional[List[BudgetCategoryCreate]] = None
    totalBudget: Optional[float] = None
    totalSpent: Optional[float] = None
    totalPlanned: Optional[float] = None
    alerts: Optional[List[BudgetAlertCreate]] = None
    isActive: Optional[bool] = None

class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    name: str
    period: str
    year: int
    month: Optional[int] = None
    categories: List[BudgetCategory]
    totalBudget: float
    totalSpent: float
    totalPlanned: float
    alerts: List[BudgetAlert]
    isActive: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== CALENDAR EVENT SCHEMAS ====================

from recurrence_pattern_class import RecurrencePattern
from related_entity_class import RelatedEntity

class CalendarEventCreate(BaseModel):
    userId: str
    title: str
    description: Optional[str] = None
    type: str # "payment", "report", "meeting", "deadline", "reminder"
    date: datetime
    endDate: Optional[datetime] = None
    amount: Optional[float] = None
    priority: Optional[str] = "medium"
    alertEnabled: bool = False
    alertDays: Optional[int] = None
    isCompleted: bool = False
    isRecurring: bool = False
    recurrencePattern: Optional[RecurrencePattern] = None
    relatedEntity: Optional[RelatedEntity] = None
    attendees: List[str] = []
    location: Optional[str] = None
    # createdAt and updatedAt are automatically set

class CalendarEventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    date: Optional[datetime] = None
    endDate: Optional[datetime] = None
    amount: Optional[float] = None
    priority: Optional[str] = None
    alertEnabled: Optional[bool] = None
    alertDays: Optional[int] = None
    isCompleted: Optional[bool] = None
    isRecurring: Optional[bool] = None
    recurrencePattern: Optional[RecurrencePattern] = None
    relatedEntity: Optional[RelatedEntity] = None
    attendees: Optional[List[str]] = None
    location: Optional[str] = None

class CalendarEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    title: str
    description: Optional[str] = None
    type: str
    date: datetime
    endDate: Optional[datetime] = None
    amount: Optional[float] = None
    priority: str
    alertEnabled: bool
    alertDays: Optional[int] = None
    isCompleted: bool
    isRecurring: bool
    recurrencePattern: Optional[RecurrencePattern] = None
    relatedEntity: Optional[RelatedEntity] = None
    attendees: List[str]
    location: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== EXPENSE SCHEMAS ====================

from receipt_class import Receipt

class ExpenseCreate(BaseModel):
    userId: str
    budgetId: Optional[str] = None
    categoryId: Optional[str] = None
    description: str
    amount: float
    category: Optional[str] = None
    subcategory: Optional[str] = None
    date: datetime
    paymentMethod: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    isRecurring: bool = False
    frequency: Optional[str] = None
    isPlanned: bool = False
    tags: List[str] = []
    receipt: Optional[Receipt] = None
    notes: Optional[str] = None
    # createdAt and updatedAt are automatically set

class ExpenseUpdate(BaseModel):
    budgetId: Optional[str] = None
    categoryId: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    date: Optional[datetime] = None
    paymentMethod: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    isRecurring: Optional[bool] = None
    frequency: Optional[str] = None
    isPlanned: Optional[bool] = None
    tags: Optional[List[str]] = None
    receipt: Optional[Receipt] = None
    notes: Optional[str] = None

class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    budgetId: Optional[str] = None
    categoryId: Optional[str] = None
    description: str
    amount: float
    category: Optional[str] = None
    subcategory: Optional[str] = None
    date: datetime
    paymentMethod: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None
    isRecurring: bool
    frequency: Optional[str] = None
    isPlanned: bool
    tags: List[str]
    receipt: Optional[Receipt] = None
    notes: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None




# ==================== FINANCIAL GOAL SCHEMAS ====================

from financial_goal_class import Milestone, GoalStrategy, GoalProgress

class FinancialGoalCreate(BaseModel):
    userId: str
    name: str
    type: str # "retirement", "emergency", "education", "home", "vacation", "car", "other"
    targetAmount: float
    currentAmount: float
    targetDate: datetime
    priority: str # "high", "medium", "low"
    monthlyContribution: float
    description: str
    isCompleted: bool = False
    linkedAccounts: List[str] = []
    milestones: List[Milestone] = []
    strategy: Optional[GoalStrategy] = None
    progress: Optional[GoalProgress] = None
    # createdAt and updatedAt are automatically set

class FinancialGoalUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    targetAmount: Optional[float] = None
    currentAmount: Optional[float] = None
    targetDate: Optional[datetime] = None
    priority: Optional[str] = None
    monthlyContribution: Optional[float] = None
    description: Optional[str] = None
    isCompleted: Optional[bool] = None
    linkedAccounts: Optional[List[str]] = None
    milestones: Optional[List[Milestone]] = None
    strategy: Optional[GoalStrategy] = None
    progress: Optional[GoalProgress] = None

class FinancialGoalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    name: str
    type: str
    targetAmount: float
    currentAmount: float
    targetDate: datetime
    priority: str
    monthlyContribution: float
    description: str
    isCompleted: bool
    linkedAccounts: List[str]
    milestones: List[Milestone]
    strategy: Optional[GoalStrategy] = None
    progress: Optional[GoalProgress] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== INCOME SOURCE SCHEMAS ====================

class IncomeSourceCreate(BaseModel):
    userId: str
    name: str
    type: str
    frequency: str
    amount: float
    currency: str
    startDate: datetime
    endDate: Optional[datetime] = None
    isActive: bool = True
    isTaxable: bool = False
    description: Optional[str] = None
    employer: Optional[str] = None
    accountInfo: Optional[AccountInfo] = None
    taxInfo: Optional[TaxInfo] = None
    # createdAt and updatedAt are automatically set

class IncomeSourceUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    frequency: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    isActive: Optional[bool] = None
    isTaxable: Optional[bool] = None
    description: Optional[str] = None
    employer: Optional[str] = None
    accountInfo: Optional[AccountInfo] = None
    taxInfo: Optional[TaxInfo] = None

class IncomeSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    name: str
    type: str
    frequency: str
    amount: float
    currency: str
    startDate: datetime
    endDate: Optional[datetime] = None
    isActive: bool
    isTaxable: bool
    description: Optional[str] = None
    employer: Optional[str] = None
    accountInfo: Optional[AccountInfo] = None
    taxInfo: Optional[TaxInfo] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== INVESTOR PROFILE SCHEMAS ====================

class InvestorProfileCreate(BaseModel):
    userId: str
    investorType: str  # "Conservative", "Moderate", "Aggressive", "Balanced"
    riskTolerance: RiskTolerance
    investmentPreferences: InvestmentPreferences
    financialInfo: FinancialInfo
    # createdAt and updatedAt are automatically set

class InvestorProfileUpdate(BaseModel):
    investorType: Optional[str] = None
    riskTolerance: Optional[RiskTolerance] = None
    investmentPreferences: Optional[InvestmentPreferences] = None
    financialInfo: Optional[FinancialInfo] = None

class InvestorProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[str] = None
    userId: str
    investorType: str
    riskTolerance: RiskTolerance
    investmentPreferences: InvestmentPreferences
    financialInfo: FinancialInfo
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        # Convert ObjectId to string for id field when receiving Beanie document
        if hasattr(data, 'id'):
            # Handle Beanie document objects - convert id to string
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                # Create a dict with converted id
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        # Convert ObjectId to string as fallback
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== NOTIFICATION SCHEMAS ====================

class NotificationCreate(BaseModel):
    userId: str
    type: str
    title: str
    message: str
    priority: str
    isRead: bool = False
    actionRequired: bool = False
    actionUrl: Optional[str] = None
    relatedEntity: Optional[RelatedEntity] = None
    scheduledFor: Optional[datetime] = None
    sentAt: Optional[datetime] = None
    readAt: Optional[datetime] = None
    # createdAt is automatically set


class NotificationUpdate(BaseModel):
    type: Optional[str] = None
    title: Optional[str] = None
    message: Optional[str] = None
    priority: Optional[str] = None
    isRead: Optional[bool] = None
    actionRequired: Optional[bool] = None
    actionUrl: Optional[str] = None
    relatedEntity: Optional[RelatedEntity] = None
    scheduledFor: Optional[datetime] = None
    sentAt: Optional[datetime] = None
    readAt: Optional[datetime] = None


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    userId: str
    type: str
    title: str
    message: str
    priority: str
    isRead: bool
    actionRequired: bool
    actionUrl: Optional[str] = None
    relatedEntity: Optional[RelatedEntity] = None
    scheduledFor: Optional[datetime] = None
    sentAt: Optional[datetime] = None
    readAt: Optional[datetime] = None
    createdAt: Optional[datetime] = None

    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        if hasattr(data, 'id'):
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data

    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== PROSPECT SCHEMAS ====================

from prospects_class import (
    Address,
    PersonalInfo,
    ProspectFinancialInfo,
    ProspectData,
    Demographics,
    Activity,
    ProspectDocument,
)


class ProspectCreate(BaseModel):
    advisorId: str
    personalInfo: PersonalInfo
    financialInfo: ProspectFinancialInfo
    prospectData: ProspectData
    demographics: Optional[Demographics] = None
    interests: List[str] = []
    notes: List[str] = []
    activities: List[Activity] = []
    documents: List[ProspectDocument] = []
    tags: List[str] = []


class ProspectUpdate(BaseModel):
    personalInfo: Optional[PersonalInfo] = None
    financialInfo: Optional[ProspectFinancialInfo] = None
    prospectData: Optional[ProspectData] = None
    demographics: Optional[Demographics] = None
    interests: Optional[List[str]] = None
    notes: Optional[List[str]] = None
    activities: Optional[List[Activity]] = None
    documents: Optional[List[ProspectDocument]] = None
    tags: Optional[List[str]] = None


class ProspectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    advisorId: str
    personalInfo: PersonalInfo
    financialInfo: ProspectFinancialInfo
    prospectData: ProspectData
    demographics: Optional[Demographics] = None
    interests: List[str]
    notes: List[str]
    activities: List[Activity]
    documents: List[ProspectDocument]
    tags: List[str]
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        if hasattr(data, 'id'):
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data

    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== SYSTEM SETTING SCHEMAS ====================

class SystemSettingCreate(BaseModel):
    key: str
    value: Any
    description: str
    category: str
    isPublic: bool
    modifiedBy: str
    # lastModified is set automatically


class SystemSettingUpdate(BaseModel):
    value: Optional[Any] = None
    description: Optional[str] = None
    category: Optional[str] = None
    isPublic: Optional[bool] = None
    modifiedBy: Optional[str] = None


class SystemSettingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    key: str
    value: Any
    description: str
    category: str
    isPublic: bool
    lastModified: datetime
    modifiedBy: str

    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        if hasattr(data, 'id'):
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data

    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== TRANSACTION SCHEMAS ====================

class TransactionCreate(BaseModel):
    userId: str
    portfolioId: str
    type: str
    symbol: str
    quantity: float
    price: float
    amount: float
    fees: float
    date: datetime
    description: Optional[str] = None
    category: Optional[str] = None
    isReconciled: bool = False
    relatedTransactionId: Optional[str] = None


class TransactionUpdate(BaseModel):
    type: Optional[str] = None
    symbol: Optional[str] = None
    quantity: Optional[float] = None
    price: Optional[float] = None
    amount: Optional[float] = None
    fees: Optional[float] = None
    date: Optional[datetime] = None
    description: Optional[str] = None
    category: Optional[str] = None
    isReconciled: Optional[bool] = None
    relatedTransactionId: Optional[str] = None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    userId: str
    portfolioId: str
    type: str
    symbol: str
    quantity: float
    price: float
    amount: float
    fees: float
    date: datetime
    description: Optional[str] = None
    category: Optional[str] = None
    isReconciled: bool
    relatedTransactionId: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        if hasattr(data, 'id'):
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data

    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None


# ==================== WATCHLIST SCHEMAS ====================


class WatchlistCreate(BaseModel):
    userId: str
    name: str
    symbols: List[WatchlistSymbol] = []
    isDefault: bool


class WatchlistUpdate(BaseModel):
    name: Optional[str] = None
    symbols: Optional[List[WatchlistSymbol]] = None
    isDefault: Optional[bool] = None


class WatchlistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    userId: str
    name: str
    symbols: List[WatchlistSymbol]
    isDefault: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    @model_validator(mode='before')
    @classmethod
    def convert_id(cls, data: Any) -> Any:
        if hasattr(data, 'id'):
            id_value = getattr(data, 'id', None)
            if isinstance(id_value, ObjectId):
                if hasattr(data, 'model_dump'):
                    result = data.model_dump()
                elif hasattr(data, '__dict__'):
                    result = {k: v for k, v in data.__dict__.items() if not k.startswith('_')}
                else:
                    result = {}
                result['id'] = str(id_value)
                return result
        return data

    @field_validator('id', mode='before')
    @classmethod
    def convert_objectid_to_str(cls, v):
        if v is None:
            return None
        if isinstance(v, ObjectId):
            return str(v)
        return str(v) if v else None
