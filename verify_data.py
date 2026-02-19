import urllib.request
import json
import sys

BASE_URL = "http://localhost:8000"

def verify_data():
    print(f"Checking data from {BASE_URL}...")
    try:
        # Check API
        print(f"Fetching call records from {BASE_URL}/api/call-records/...")
        with urllib.request.urlopen(f"{BASE_URL}/api/call-records/?limit=1") as response:
             if response.status == 200:
                 print("API endpoint returned 200 OK.")
                 # We can't easily parse the total count from the list endpoint unless we fetch all or specific count endpoint
                 # But let's check dashboard stats
             else:
                 print(f"API endpoint returned {response.status}")
                 
        print(f"Fetching dashboard stats from {BASE_URL}/api/dashboard/stats...")
        with urllib.request.urlopen(f"{BASE_URL}/api/dashboard/stats") as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                print(f"Dashboard Stats: {data}")
                if data.get('total_tickets') > 10: # Expecting 369
                    print("SUCCESS: Data is reflecting (Total > 10).")
                else:
                    print(f"FAILURE: Data count is low ({data.get('total_tickets')}). Still pointing to empty DB?")
            else:
                print(f"Dashboard endpoint returned {response.status}")

    except Exception as e:
        print(f"Error accessing {BASE_URL}: {e}")

if __name__ == "__main__":
    verify_data()
