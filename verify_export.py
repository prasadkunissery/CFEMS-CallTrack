import requests
import sys

try:
    response = requests.get('http://127.0.0.1:8000/api/export/excel')
    print(f"Status Code: {response.status_code}")
    print(f"Headers: {response.headers}")
    # Content-Type for xlsx might vary slightly but usually application/vnd.openxmlformats-officedocument.spreadsheetml.sheet or application/octet-stream
    print(f"Content-Type: {response.headers.get('Content-Type')}")

    if response.status_code == 200:
        print("Export verification SUCCESS")
    else:
        print("Export verification FAILED")
except Exception as e:
    print(f"Error: {e}")
