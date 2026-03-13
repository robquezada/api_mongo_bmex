
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_clasificacion_crud():
    print("Testing Clasificacion CRUD...")

    # 1. Create a new clasificacion
    clasificacion_data = {
        "portfolio_name": "Test Portfolio",
        "type": "Growth",
        "email": "test@example.com",
        "equities_pct": 60.5,
        "debt_pct": 20.0,
        "crypto_pct": 10.0,
        "derivatives_pct": 5.0,
        "other_pct": 4.5
    }

    print(f"\nCreating clasificacion with data: {clasificacion_data}")
    response = requests.post(f"{BASE_URL}/clasificaciones/", json=clasificacion_data)
    
    if response.status_code != 201:
        print(f"Failed to create clasificacion: {response.status_code} - {response.text}")
        return

    created_clasificacion = response.json()
    clasificacion_id = created_clasificacion["id"]
    print(f"Created clasificacion with ID: {clasificacion_id}")
    
    # 2. Get the clasificacion by ID
    print(f"\nRetrieving clasificacion with ID: {clasificacion_id}")
    response = requests.get(f"{BASE_URL}/clasificaciones/{clasificacion_id}")
    
    if response.status_code != 200:
        print(f"Failed to retrieve clasificacion: {response.status_code} - {response.text}")
        return
        
    retrieved_clasificacion = response.json()
    print(f"Retrieved clasificacion: {retrieved_clasificacion}")
    assert retrieved_clasificacion["portfolio_name"] == clasificacion_data["portfolio_name"]
    
    # 3. Get clasificaciones by portfolio name
    print(f"\nRetrieving clasificaciones for portfolio: {clasificacion_data['portfolio_name']}")
    response = requests.get(f"{BASE_URL}/clasificaciones/portfolio/{clasificacion_data['portfolio_name']}")
    
    if response.status_code != 200:
        print(f"Failed to retrieve clasificaciones by portfolio: {response.status_code} - {response.text}")
        return
        
    portfolio_clasificaciones = response.json()
    print(f"Found {len(portfolio_clasificaciones)} clasificaciones for portfolio")
    assert len(portfolio_clasificaciones) > 0
    
    # 4. Update the clasificacion
    update_data = {
        "equities_pct": 70.0,
        "debt_pct": 10.5
    }
    
    print(f"\nUpdating clasificacion with data: {update_data}")
    response = requests.put(f"{BASE_URL}/clasificaciones/{clasificacion_id}", json=update_data)
    
    if response.status_code != 200:
        print(f"Failed to update clasificacion: {response.status_code} - {response.text}")
        return
        
    updated_clasificacion = response.json()
    print(f"Updated clasificacion: {updated_clasificacion}")
    assert updated_clasificacion["equities_pct"] == update_data["equities_pct"]
    assert updated_clasificacion["debt_pct"] == update_data["debt_pct"]
    
    # 5. Delete the clasificacion
    print(f"\nDeleting clasificacion with ID: {clasificacion_id}")
    response = requests.delete(f"{BASE_URL}/clasificaciones/{clasificacion_id}")
    
    if response.status_code != 204:
        print(f"Failed to delete clasificacion: {response.status_code} - {response.text}")
        return
        
    print("Clasificacion deleted successfully")
    
    # Verify deletion
    response = requests.get(f"{BASE_URL}/clasificaciones/{clasificacion_id}")
    if response.status_code == 404:
        print("Verification successful: Clasificacion not found after deletion")
    else:
        print(f"Verification failed: Clasificacion still exists or other error: {response.status_code}")


if __name__ == "__main__":
    import time
    print("Waiting for API to start...")
    max_retries = 30
    for i in range(max_retries):
        try:
            requests.get(BASE_URL)
            print("API is ready!")
            break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
            print(f"Waiting for API... ({i+1}/{max_retries})")
    else:
        print("Error: FastAPI server did not start in time.")
        exit(1)

    test_clasificacion_crud()
