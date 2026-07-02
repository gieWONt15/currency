import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface CurrencyRate {
  id: number;
  currency: string;
  code: string;
  date: string;
  rate: number;
}

@Injectable({
  providedIn: 'root',
})
export class CurrencyService {
  // Adres naszego backendu w FastAPI
  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  fetchRatesFromNbp(startDate: string, endDate: string): Observable<any> {
    return this.http.post(
      `${this.apiUrl}/currencies/fetch?start_date=${startDate}&end_date=${endDate}`,
      {},
    );
  }

  getAllRates(): Observable<CurrencyRate[]> {
    return this.http.get<CurrencyRate[]>(`${this.apiUrl}/rates/all`);
  }
}
