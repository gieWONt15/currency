from pydantic import BaseModel, ConfigDict
from datetime import date

class CurrencyRateBase(BaseModel):
    currency: str
    code: str
    date: date
    rate: float

class CurrencyRateResponse(CurrencyRateBase):
    id: int

    # Konfiguracja pozwalająca na bezpośrednie czytanie obiektów z bazy (SQLAlchemy)
    model_config = ConfigDict(from_attributes=True)