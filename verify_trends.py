import requests
import json

def check_trends():
    try:
        response = requests.get('http://127.0.0.1:8000/api/dashboard/trends')
        if response.status_code == 200:
            data = response.json()
            print("Successfully fetched trends data.")
            if len(data) > 0:
                item = data[0]
                print(f"Sample Item Keys: {list(item.keys())}")
                if 'l1' in item and 'l2' in item:
                    print("Verification SUCCESS: 'l1' and 'l2' keys found in response.")
                    print(f"Sample Data: {item}")
                else:
                    print("Verification FAILED: 'l1' or 'l2' keys missing.")
            else:
                print("No trend data found (empty list).")
        else:
            print(f"Error fetching data: {response.status_code}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    check_trends()
