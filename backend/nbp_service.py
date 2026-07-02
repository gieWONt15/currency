import httpx
from datetime import date

def fetch_rates_from_nbp(target_date: date):
    date_str = target_date.strftime("%Y-%m-%d")
    # Tabela 'A' zawiera średnie kursy walut obcych
    url = f"https://api.nbp.pl/api/exchangerates/tables/A/{date_str}/?format=json"

    with httpx.Client() as client:
        response = client.get(url)
        # NBP zwraca 404 w weekendy i święta (brak notowań)
        if response.status_code != 200:
            return None
        return response.json()[0]["rates"]