FROM python:3.11-slim

WORKDIR /app

# Kopiowanie zależności
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiowanie reszty kodu
COPY . .

# Uruchomienie serwera aplikacji
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]