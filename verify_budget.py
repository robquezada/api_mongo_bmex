import asyncio
from config import connect_to_mongo, close_mongo_connection
from budget_class import Budget
from budget_category_class import BudgetCategory
from budget_item_class import BudgetItem
from budget_alert_class import BudgetAlert
from datetime import datetime

async def verify_budget():
    print("Connecting to MongoDB...")
    await connect_to_mongo()
    
    print("Creating test budget...")
    item = BudgetItem(
        description="Groceries",
        amount=500.0,
        spent=150.0,
        period="monthly",
        isActive=True,
        isRecurring=True,
        frequency="monthly",
        lastUpdated=datetime.utcnow()
    )
    
    category = BudgetCategory(
        name="Food",
        icon="food_icon",
        color="green",
        budgetLimit=1000.0,
        totalSpent=150.0,
        plannedAmount=1000.0,
        items=[item]
    )
    
    alert = BudgetAlert(
        category="Food",
        percentage=80.0,
        severity="warning",
        message="Close to limit",
        date=datetime.utcnow()
    )
    
    budget = Budget(
        userId="test_user@example.com",
        name="Test Budget 2026",
        period="monthly",
        year=2026,
        month=1,
        categories=[category],
        totalBudget=5000.0,
        totalSpent=150.0,
        totalPlanned=5000.0,
        alerts=[alert],
        isActive=True,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow()
    )
    
    await budget.insert()
    print(f"Budget created with ID: {budget.id}")
    
    print("Reading budget back...")
    retrieved_budget = await Budget.get(budget.id)
    if retrieved_budget:
        print(f"Successfully retrieved budget: {retrieved_budget.name}")
        print(f"Category: {retrieved_budget.categories[0].name}")
        print(f"Item: {retrieved_budget.categories[0].items[0].description}")
    else:
        print("Failed to retrieve budget!")
        
    print("Deleting budget...")
    await budget.delete()
    print("Budget deleted.")
    
    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(verify_budget())
