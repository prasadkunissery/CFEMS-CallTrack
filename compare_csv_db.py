
import pandas as pd
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def compare_data():
    # 1. Analyze CSV
    csv_path = "Call Track Entry-Backup data-CSV.csv"
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return

    try:
        df = pd.read_csv(csv_path, encoding='cp1252') # Try cp1252 as per previous experience or utf-8
    except:
        df = pd.read_csv(csv_path, encoding='utf-8')

    # Normalize column names if needed (assuming 'Issue Category' exists or similar)
    # Based on previous import script: 
    # 'Issue Category', 'Issue Category ', etc.
    cat_col = next((c for c in df.columns if c.strip() == 'Issue Category'), None)
    
    if not cat_col:
        print("Error: 'Issue Category' column not found in CSV.")
        print(f"Columns: {df.columns.tolist()}")
        return

    csv_counts = df[cat_col].value_counts().to_dict()

    # 2. Analyze DB
    db: Session = SessionLocal()
    try:
        db_results = db.query(models.CallRecord.issue_category, models.CallRecord.status).all()
        db_counts = {}
        for r in db_results:
            cat = r.issue_category
            db_counts[cat] = db_counts.get(cat, 0) + 1
            
    finally:
        db.close()

    # 3. Print Comparison
    print(f"{'Category':<40} | {'CSV Count':<10} | {'DB Count':<10} | {'Diff':<10}")
    print("-" * 80)
    
    all_cats = sorted(set(list(csv_counts.keys()) + list(db_counts.keys())))
    
    for cat in all_cats:
        cat_str = str(cat).strip() # CSV might have whitespace
        # Try to match DB cat which is clean
        
        c_count = csv_counts.get(cat, 0)
        d_count = db_counts.get(cat_str, 0) # Assuming direct match first
        
        # If not direct match, try looking for it in DB keys dict if CSV line was messy
        if d_count == 0 and cat_str in db_counts:
             d_count = db_counts[cat_str]

        diff = d_count - c_count
        print(f"{cat_str:<40} | {c_count:<10} | {d_count:<10} | {diff:<10}")

if __name__ == "__main__":
    compare_data()
