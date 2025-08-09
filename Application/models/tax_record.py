# models/tax_record.py
from sqlalchemy import Column, Integer, String, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class TaxRecord(Base):
    __tablename__ = "tax_records"

    id = Column(Integer, primary_key=True, index=True)
    pan = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    financial_year = Column(String, nullable=False)
    previous_itr_filed = Column(Boolean, default=False)
    income_type = Column(String, nullable=True)  # e.g., Salary, Business, etc.
    itr_declared = Column(Boolean, default=False, server_default='0')  # Whether ITR is declared
    foreign_assets = Column(Boolean, default=False, server_default='0')  # Declaration of foreign assets/holdings
