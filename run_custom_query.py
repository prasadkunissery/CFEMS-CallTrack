
import pandas as pd
import sys
import os
from sqlalchemy import text
from backend.database import engine

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_query():
    query_str = "select * from call_records where issue_category = 'Login Issue (L1)'"
    print(f"Executing: {query_str}")
    
    try:
        with engine.connect() as connection:
            df = pd.read_sql(text(query_str), connection)
            
        if not df.empty:
            print(f"Found {len(df)} records.")
            # Print all columns, or select a few key ones for readability if it's too wide
            print(df.to_string(index=False))
        else:
            print("No records found.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_query()
