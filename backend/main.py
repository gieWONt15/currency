from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from datetime import datetime, timedelta

from database import engine, get_db
import models
import schemas
import nbp_service

# Automatyczne tworzenie tabel w bazie przy starcie aplikacji
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Currency API", version="1.0")

# Konfiguracja CORS (pozwala na komunikację z frontendem)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # W środowisku produkcyjnym wpisuje się tu konkretny adres
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "API backendu działa poprawnie!"}

@app.get("/currencies")
def get_currencies(db: Session = Depends(get_db)):
    """Zwraca listę dostępnych (zapisanych w bazie) walut."""
    currencies = db.query(models.CurrencyRate.code, models.CurrencyRate.currency).distinct().all()
    return [{"code": row.code, "currency": row.currency} for row in currencies]


@app.get("/currencies/{target_date}", response_model=List[schemas.CurrencyRateResponse])
def get_currencies_by_date(target_date: str, db: Session = Depends(get_db)):
    """Zwraca kursy walut z wybranej daty pobrane z naszej bazy danych."""
    try:
        parsed_date = datetime.strptime(target_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Błędny format daty. Użyj YYYY-MM-DD.")
    
    rates = db.query(models.CurrencyRate).filter(models.CurrencyRate.date == parsed_date).all()
    return rates


@app.get("/rates/all", response_model=List[schemas.CurrencyRateResponse])
def get_all_rates(db: Session = Depends(get_db)):
    """
    Dodatkowy endpoint: Zwraca wszystkie zapisane kursy.
    Bardzo ułatwi to frontendowi grupowanie i filtrowanie po latach, kwartałach i miesiącach.
    """
    return db.query(models.CurrencyRate).all()


@app.post("/currencies/fetch")
def fetch_and_save_currencies(start_date: str, end_date: str, db: Session = Depends(get_db)):
    """Pobiera kursy z NBP z podanego zakresu dat i zapisuje je w bazie danych."""
    try:
        current_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        final_date = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Błędny format daty. Użyj YYYY-MM-DD.")

    if current_date > final_date:
        raise HTTPException(status_code=400, detail="Data początkowa nie może być późniejsza niż końcowa.")

    # Limit bezpieczeństwa, żeby nie zablokować API NBP (np. max 1 rok na jedno żądanie)
    if (final_date - current_date).days > 366:
        raise HTTPException(status_code=400, detail="Maksymalny zakres to jeden rok.")

    saved_count = 0
    days_processed = 0

    # Iterujemy dzień po dniu w podanym zakresie
    while current_date <= final_date:
        rates = nbp_service.fetch_rates_from_nbp(current_date)
        
        # Jeśli są dane (np. to nie był weekend)
        if rates:
            for rate_data in rates:
                existing = db.query(models.CurrencyRate).filter(
                    models.CurrencyRate.code == rate_data["code"],
                    models.CurrencyRate.date == current_date
                ).first()

                if not existing:
                    new_rate = models.CurrencyRate(
                        currency=rate_data["currency"],
                        code=rate_data["code"],
                        date=current_date,
                        rate=rate_data["mid"]
                    )
                    db.add(new_rate)
                    saved_count += 1
            days_processed += 1
        
        current_date += timedelta(days=1)

    db.commit()
    
    if saved_count == 0:
        raise HTTPException(status_code=404, detail="Nie znaleziono nowych kursów w tym zakresie (np. same dni wolne).")

    return {
        "message": f"Przetworzono dni z notowaniami: {days_processed}. Zapisano {saved_count} nowych kursów walut."
    }