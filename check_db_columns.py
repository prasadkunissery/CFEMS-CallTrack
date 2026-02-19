import sqlite3
import os

def check_db(path):
    print(f"Checking {path}...")
    if not os.path.exists(path):
        print("  File not found.")
        return
        
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(call_records)")
        cols = cursor.fetchall()
        
        found = False
        for c in cols:
            if c[1] == 'attachment_path':
                found = True
                print("  attachment_path FOUND.")
                break
        
        if not found:
            print("  attachment_path NOT FOUND.")
            
        conn.close()
    except Exception as e:
        print(f"  Error: {e}")

if __name__ == "__main__":
    check_db('cfems_calltrack.db')
    check_db('backend/cfems_calltrack.db')
