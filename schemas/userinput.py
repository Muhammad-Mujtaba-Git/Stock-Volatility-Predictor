from fastapi import FastAPI
from pydantic import BaseModel,Field,field_validator
from typing import Annotated

from config.periods import YFinancePeriods ,HorizonValue

class UserInput(BaseModel):
    """
    Validates and structures the user request payload for financial data extraction.

    This model expects a specific stock ticker, a historical time period for 
    fetching data (via yfinance), and a forecast horizon.
    """
    ticker: Annotated[str,Field(...,description="The stock ticker symbol (e.g., 'SYS.KA', 'TRG.KA').")]
    period:Annotated[YFinancePeriods ,Field(...,description="The historical time period. Allowed values: '5y', '10y', 'max'.')")]  
    horizon:Annotated[HorizonValue ,Field(...,description="The forecast horizon in years. Must be between 1 and 5.")]  

    @field_validator("ticker")
    @classmethod
    def uppercase_ticker(cls, v: str) -> str:
        return v.strip().upper()