
import pandas as pd
import sys
import os
from sqlalchemy import text
from backend.database import engine

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_query():
    query_str = "select issue_category, count(*) as count from call_records where issue_category like '%(L1)%' group by issue_category"
    print(f"Executing Summary Query: {query_str}")
    
    try:
        with engine.connect() as connection:
            df = pd.read_sql(text(query_str), connection)
            if not df.empty:
                print(df.to_string(index=False))
            else:
                print("No records found.")
                
        # Also run the full select if they want specific records (limiting to 5 for brevity)
        query_details = "select id, date_identified, issue_category from call_records where issue_category like '%(L1)%' limit 5"
        print(f"\nSample Records (Limit 5): {query_details}")
        with engine.connect() as connection:
            df_details = pd.read_sql(text(query_details), connection)
            print(df_details.to_string(index=False))

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_query()
