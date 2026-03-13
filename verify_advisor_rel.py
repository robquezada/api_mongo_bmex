
import asyncio
from datetime import date
from config import connect_to_mongo
from advisor_client_rel_class import AdvisorClientRel
from Permissions import Permissions
from FeeStructure import FeeStructure

async def verify_rel():
    print("Connecting to MongoDB...")
    await connect_to_mongo()
    
    print("Creating test data...")
    permissions = Permissions(
        viewPortfolio=True,
        viewTransactions=True,
        viewGoals=False,
        viewBudget=False,
        makeRecommendations=True
    )
    
    fee_structure = FeeStructure(
        type="percentage",
        rate=1.5,
        minimumFee=1000.0
    )
    
    rel = AdvisorClientRel(
        advisorId="advisor123",
        clientId="client456",
        status="active",
        relationshipType="primary",
        permissions=permissions,
        serviceLevel="premium",
        feeStructure=fee_structure,
        startDate=date.today(),
        endDate=date.today(),
        notes="Test relationship"
    )
    
    print("Inserting document...")
    await rel.insert()
    print(f"Document inserted with ID: {rel.id}")
    
    print("Retrieving document...")
    saved_rel = await AdvisorClientRel.get(rel.id)
    
    if saved_rel:
        print("Verification SUCCESS: Document retrieved.")
        print(f"Status: {saved_rel.status}")
        print(f"Fee Rate: {saved_rel.feeStructure.rate}")
        
        # Clean up
        print("Deleting test document...")
        await saved_rel.delete()
        print("Test data deleted.")
    else:
        print("Verification FAILED: Document not found.")

if __name__ == "__main__":
    asyncio.run(verify_rel())
