
import pandas as pd
import sys
import os
from sqlalchemy import text
from backend.database import engine

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_rename():
    # Check CallRecords
    query_records = "select issue_category, count(*) as count from call_records where issue_category like 'Login%' group by issue_category"
    
    # Check DropdownOptions
    query_options = "select * from dropdown_options where category='Issue Category' and value like 'Login%'"

    print("--- Call Records ---")
    try:
        with engine.connect() as connection:
            df = pd.read_sql(text(query_records), connection)
            print(df.to_string(index=False))
    except Exception as e:
        print(e)
        
    print("\n--- Dropdown Options ---")
    try:
        with engine.connect() as connection:
            df = pd.read_sql(text(query_options), connection)
            print(df.to_string(index=False))
    except Exception as e:
        print(e)

if __name__ == "__main__":
    verify_rename()
