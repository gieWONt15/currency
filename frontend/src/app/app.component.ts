import { Component, OnInit } from '@angular/core';
import { CurrencyService, CurrencyRate } from './currency.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
})
export class AppComponent implements OnInit {
  fetchDate: string = '';
  allRates: CurrencyRate[] = [];
  filteredRates: CurrencyRate[] = [];

  // Zmienne do filtrowania
  filterYear: string = '';
  filterQuarter: string = '';
  filterMonth: string = '';
  filterDay: string = '';

  constructor(private currencyService: CurrencyService) {}

  ngOnInit() {
    this.loadRates();
  }

  loadRates() {
    this.currencyService.getAllRates().subscribe({
      next: (data) => {
        this.allRates = data;
        this.applyFilters();
      },
      error: (err) => console.error('Błąd pobierania danych z bazy', err),
    });
  }

  // Zamiast fetchDate: string = ''; wpisujemy:
  startDate: string = '';
  endDate: string = '';

  // ... (reszta zmiennych bez zmian) ...

  fetchFromNbp() {
    if (!this.startDate || !this.endDate) {
      alert('Wybierz pełny zakres dat (Od oraz Do)!');
      return;
    }

    this.currencyService
      .fetchRatesFromNbp(this.startDate, this.endDate)
      .subscribe({
        next: (res) => {
          alert(res.message || 'Pomyślnie pobrano kursy z podanego zakresu!');
          this.loadRates(); // Przeładowanie tabeli
        },
        error: (err) => {
          const errorMsg =
            err.error?.detail || 'Wystąpił błąd podczas pobierania danych.';
          alert(`Błąd: ${errorMsg}`);
        },
      });
  }

  applyFilters() {
    this.filteredRates = this.allRates.filter((rate) => {
      const dateObj = new Date(rate.date);
      const year = dateObj.getFullYear().toString();
      const month = (dateObj.getMonth() + 1).toString();
      const quarter = Math.ceil((dateObj.getMonth() + 1) / 3).toString();
      const day = dateObj.getDate().toString();

      const matchYear = this.filterYear ? year === this.filterYear : true;
      const matchQuarter = this.filterQuarter
        ? quarter === this.filterQuarter
        : true;
      const matchMonth = this.filterMonth ? month === this.filterMonth : true;
      const matchDay = this.filterDay ? day === this.filterDay : true;

      return matchYear && matchQuarter && matchMonth && matchDay;
    });
  }

  resetFilters() {
    this.filterYear = '';
    this.filterQuarter = '';
    this.filterMonth = '';
    this.filterDay = '';
    this.applyFilters();
  }
}
