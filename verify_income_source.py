import asyncio
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from income_source_class import IncomeSource
from datetime import datetime
import os

async def main():
    # Connect to DB
    # Using default local connection as seen in other scripts or reading from config if needed
    # Assuming standard mongo port
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    await init_beanie(database=client.bursatil, document_models=[IncomeSource])
    
    print("Connected to DB")

    try:
        # Create
        income_source = IncomeSource(
            userId="test_verification_user",
            name="Test Verification Income",
            type="salary",
            frequency="monthly",
            amount=7500.0,
            currency="USD",
            startDate=datetime.utcnow()
        )
        await income_source.insert()
        print(f"Created Income Source: {income_source.id}")

        # Read
        retrieved = await IncomeSource.get(income_source.id)
        if retrieved:
            print(f"Retrieved: {retrieved.name} - {retrieved.amount}")
        else:
            print("Failed to retrieve Income Source")

        # Update
        retrieved.amount = 8000.0
        await retrieved.save()
        print(f"Updated amount: {retrieved.amount}")

        # Verify Update
        updated = await IncomeSource.get(income_source.id)
        if updated.amount == 8000.0:
            print("Update verified")
        else:
            print(f"Update failed. Amount is {updated.amount}")

        # Delete
        await retrieved.delete()
        print("Deleted Income Source")
        
        # Verify deletion
        deleted = await IncomeSource.get(income_source.id)
        if deleted is None:
            print("Verification successful: Income Source deleted")
        else:
            print("Verification failed: Income Source still exists")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())
