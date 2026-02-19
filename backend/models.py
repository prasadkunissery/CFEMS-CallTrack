import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import Column, Integer, String, Date, Text, Boolean
from database import Base

class CallRecord(Base):
    __tablename__ = "call_records"

    id = Column(Integer, primary_key=True, index=True)
    date_identified = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    priority = Column(String, index=True)
    status = Column(String, index=True)
    issue_category = Column(String, index=True)
    reported_by = Column(String, nullable=True)
    assigned_to = Column(String, index=True)
    close_date = Column(Date, nullable=True)
    impact = Column(Text, nullable=True)
    user_affected = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    attachment_path = Column(String, nullable=True)

class DropdownOption(Base):
    __tablename__ = "dropdown_options"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True) # e.g., "Priority", "Status", "Issue Category", "Assigned To"
    value = Column(String)
    label = Column(String)
    is_active = Column(Boolean, default=True)
