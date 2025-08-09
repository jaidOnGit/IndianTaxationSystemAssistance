# models/tax_input.py
from pydantic import BaseModel

class TaxInput(BaseModel):
    pan: str
    full_name: str
    financial_year: str
    previous_itr_filed: bool
