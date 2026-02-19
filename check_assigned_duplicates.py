from backend.database import SessionLocal
from backend.models import CallRecord
from sqlalchemy import func

db = SessionLocal()
results = db.query(CallRecord.assigned_to, func.count(CallRecord.id)).group_by(CallRecord.assigned_to).all()

print(f"{'Assigned To':<20} | {'Count':<5} | {'Repr'}")
print("-" * 40)
for name, count in results:
    if name is None:
        name_repr = "None"
    else:
        name_repr = repr(name)
    print(f"{str(name):<20} | {count:<5} | {name_repr}")

db.close()
