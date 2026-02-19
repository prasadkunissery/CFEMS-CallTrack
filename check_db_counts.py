import sqlite3
import os

def check_counts(path):
    print(f"Checking {path}...")
    if not os.path.exists(path):
        print("  File not found.")
        return
        
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM call_records")
        count = cursor.fetchone()[0]
        print(f"  Rows in call_records: {count}")
        conn.close()
    except Exception as e:
        print(f"  Error: {e}")

if __name__ == "__main__":
    check_counts('cfems_calltrack.db')
    check_counts('backend/cfems_calltrack.db')
