from sqlalchemy import Column, Integer, String, Date, Float
from database import Base

class CurrencyRate(Base):
    __tablename__ = "currency_rates"

    id = Column(Integer, primary_key=True, index=True)
    currency = Column(String, index=True)  # np. 'dolar amerykański'
    code = Column(String, index=True)      # np. 'USD'
    date = Column(Date, index=True)        # data kursu
    rate = Column(Float)                   # wartość kursu