
import sys
import os
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def analyze_counts():
    db: Session = SessionLocal()
    try:
        # Group by Category and Status
        results = db.query(
            models.CallRecord.issue_category,
            models.CallRecord.status,
            func.count(models.CallRecord.id)
        ).group_by(models.CallRecord.issue_category, models.CallRecord.status).all()

        print("--- Database Counts (Category | Status | Count) ---")
        
        summary = {}

        for cat, status, count in results:
            print(f"'{cat}' | '{status}' | {count}")
            
            if cat not in summary:
                summary[cat] = {"Total": 0, "Closed L1": 0, "Closed L2": 0, "Pending": 0}
            
            summary[cat]["Total"] += count
            
            is_l2 = "(L2)" in (cat or "")
            
            if status == "Closed":
                if is_l2:
                    summary[cat]["Closed L2"] += count
                else:
                    summary[cat]["Closed L1"] += count
            else:
                summary[cat]["Pending"] += count

        print("\n--- Calculated Summary for Report ---")
        print(f"{'Category':<30} | {'Total':<6} | {'Closed L1':<10} | {'Closed L2':<10} | {'Pending':<8}")
        print("-" * 80)
        for cat in sorted(summary.keys()):
            s = summary[cat]
            print(f"{cat:<30} | {s['Total']:<6} | {s['Closed L1']:<10} | {s['Closed L2']:<10} | {s['Pending']:<8}")

    finally:
        db.close()

if __name__ == "__main__":
    analyze_counts()
