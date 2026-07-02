import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

from main import app
from database import Base, get_db
import models

# 1. Konfiguracja testowej bazy danych (SQLite używane tylko do testów)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 2. Nadpisanie zależności (FastAPI użyje testowej bazy zamiast PostgreSQL)
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# 3. Klient testowy FastAPI
client = TestClient(app)

# 4. Fixture - uruchamia się przed KAŻDYM testem (czyści i tworzy bazę od nowa)
@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# --- WŁAŚCIWE TESTY (Podejście BDD: Given, When, Then) ---

def test_read_root():
    """Test sprawdza, czy główne API w ogóle odpowiada (Połączenie)."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "API backendu działa poprawnie!"}

@patch("nbp_service.fetch_rates_from_nbp")
def test_fetch_and_save_currencies_success(mock_fetch):
    """Test sprawdza, czy aplikacja poprawnie zapisuje dane pobrane z API NBP."""
    # GIVEN (Zakładając, że NBP zwraca takie dane)
    mock_fetch.return_value = [
        {"currency": "dolar amerykański", "code": "USD", "mid": 4.15}
    ]
    
    # WHEN (Kiedy użytkownik wysyła żądanie pobrania)
    response = client.post("/currencies/fetch?start_date=2023-10-02&end_date=2023-10-02")
    
    # THEN (Oczekujemy, że system odpowie statusem 200 i zapisze dane)
    assert response.status_code == 200
    assert "Zapisano 1 nowych kursów" in response.json()["message"]

def test_fetch_currencies_invalid_date():
    """Test sprawdza zabezpieczenia przed wpisaniem złej daty."""
    # WHEN (Kiedy użytkownik podaje nieistniejący miesiąc - 15)
    response = client.post("/currencies/fetch?start_date=2023-15-40&end_date=2023-10-02")
    
    # THEN (Oczekujemy odrzucenia żądania z błędem 400)
    assert response.status_code == 400
    assert "Błędny format daty" in response.json()["detail"]

@patch("nbp_service.fetch_rates_from_nbp")
def test_get_all_rates(mock_fetch):
    """Test sprawdza, czy endpoint GET poprawnie odczytuje dane z bazy."""
    # GIVEN (Mamy kurs Euro w naszej testowej bazie)
    mock_fetch.return_value = [
        {"currency": "euro", "code": "EUR", "mid": 4.50}
    ]
    client.post("/currencies/fetch?start_date=2023-10-02&end_date=2023-10-02")
    
    # WHEN (Kiedy frontend pyta o wszystkie kursy)
    response = client.get("/rates/all")
    
    # THEN (Zwraca listę z naszym kursem Euro)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["code"] == "EUR"
    assert data[0]["rate"] == 4.50