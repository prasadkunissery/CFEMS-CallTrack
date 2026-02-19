
import sys
import os
import requests

def import_csv_data():
    url = "http://localhost:8000/api/import/csv"
    file_path = "Call Track Entry-Backup data-CSV.csv"
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    print(f"Importing {file_path}...")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path, f, 'text/csv')}
            response = requests.post(url, files=files)
            
        if response.status_code == 200:
            print("Import successful!")
            print(response.json())
        else:
            print(f"Import failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Error during import: {e}")

if __name__ == "__main__":
    import_csv_data()
