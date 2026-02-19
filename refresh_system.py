import requests

API_URL = "http://127.0.0.1:8000/api"

def refresh_data():
    print("Refreshing system data...")
    
    # 1. Trigger Seed
    try:
        response = requests.post(f"{API_URL}/seed-data")
        print(f"Seed Data: {response.json()}")
    except Exception as e:
        print(f"Backend seems down or not reachable: {e}")
        return

    # 2. Check Dropdowns
    try:
        res = requests.get(f"{API_URL}/dropdown-options/")
        options = res.json()
        
        reported_by = [o['value'] for o in options if o['category'] == 'Reported By']
        assigned_to = [o['value'] for o in options if o['category'] == 'Assigned To']
        
        print(f"\nTarget 'Reported By' count: {len(reported_by)}")
        print(f"Obsolete 'Assigned To' count: {len(assigned_to)}")
        
        if len(assigned_to) > 0:
            print("Warning: Obsolete 'Assigned To' categories found. You might want to remove them manually via DB if they bother you, but they are hidden from UI.")
            
    except Exception as e:
        print(f"Error fetching options: {e}")

if __name__ == "__main__":
    refresh_data()
