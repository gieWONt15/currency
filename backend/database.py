import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Pobieranie adresu bazy z ze zmiennych środowiskowych (zdefiniowanych w docker-compose)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/currency_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Zależność (dependency) do wstrzykiwania sesji bazy danych w endpointach
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()