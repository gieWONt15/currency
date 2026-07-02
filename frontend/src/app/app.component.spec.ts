import { TestBed, ComponentFixture } from '@angular/core/testing';
import { AppComponent } from './app.component';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { FormsModule } from '@angular/forms';
import { CurrencyService } from './currency.service';
import { of } from 'rxjs';
// --- IMPORTY DO POLSKIEJ LOKALIZACJI W TESTACH ---
import { LOCALE_ID } from '@angular/core';
import localePl from '@angular/common/locales/pl';
import { registerLocaleData } from '@angular/common';

// Rejestrujemy język polski dla środowiska testowego
registerLocaleData(localePl);

describe('AppComponent', () => {
  let component: AppComponent;
  let fixture: ComponentFixture<AppComponent>;
  let currencyService: CurrencyService;

  beforeEach(async () => {
    // Mockowanie serwisu - w testach nie chcemy faktycznie odpytywać API
    const mockCurrencyService = {
      getAllRates: jasmine.createSpy('getAllRates').and.returnValue(
        of([
          {
            id: 1,
            currency: 'euro',
            code: 'EUR',
            date: '2023-10-01',
            rate: 4.6,
          },
          {
            id: 2,
            currency: 'dolar',
            code: 'USD',
            date: '2023-11-15',
            rate: 4.2,
          },
        ]),
      ),
      fetchRatesFromNbp: jasmine
        .createSpy('fetchRatesFromNbp')
        .and.returnValue(of({ message: 'OK' })),
    };

    await TestBed.configureTestingModule({
      imports: [HttpClientTestingModule, FormsModule],
      declarations: [AppComponent],
      providers: [{ provide: CurrencyService, useValue: mockCurrencyService }],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AppComponent);
    component = fixture.componentInstance;
    currencyService = TestBed.inject(CurrencyService);
    fixture.detectChanges(); // Symuluje załadowanie komponentu (ngOnInit)
  });

  it('powinien załadować kursy przy starcie', () => {
    expect(currencyService.getAllRates).toHaveBeenCalled();
    expect(component.allRates.length).toBe(2);
  });

  it('powinien poprawnie filtrować po miesiącu', () => {
    component.filterMonth = '11'; // Zostawiamy tylko listopad (dolar z naszego mocka)
    component.applyFilters();
    expect(component.filteredRates.length).toBe(1);
    expect(component.filteredRates[0].code).toBe('USD');
  });

  it('powinien wyświetlić alert, jeśli użytkownik nie wybrał dat, a kliknął pobieranie', () => {
    spyOn(window, 'alert'); // Przechwytujemy okienka alert
    component.startDate = '';
    component.endDate = '';

    component.fetchFromNbp();

    expect(window.alert).toHaveBeenCalledWith(
      'Wybierz pełny zakres dat (Od oraz Do)!',
    );
    expect(currencyService.fetchRatesFromNbp).not.toHaveBeenCalled();
  });
});
