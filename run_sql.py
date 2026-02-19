
import pandas as pd
import sys
import os
from sqlalchemy import text
from backend.database import engine

# Ensure backend module is importable
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_query():
    if len(sys.argv) < 2:
        print("Usage: python run_sql.py \"<SQL_QUERY>\"")
        print("Example: python run_sql.py \"select * from call_records limit 5\"")
        return

    query_str = sys.argv[1]
    print(f"Executing: {query_str}\n")
    
    try:
        with engine.connect() as connection:
            df = pd.read_sql(text(query_str), connection)
            if not df.empty:
                print(df.to_string(index=False))
            else:
                print("No records found.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_query()
