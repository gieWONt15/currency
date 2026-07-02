import { TestBed } from '@angular/core/testing';
import {
  HttpClientTestingModule,
  HttpTestingController,
} from '@angular/common/http/testing';
import { CurrencyService } from './currency.service';

describe('CurrencyService', () => {
  let service: CurrencyService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [CurrencyService],
    });
    service = TestBed.inject(CurrencyService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify(); // Upewnia się, że nie ma żadnych oczekujących zapytań
  });

  it('powinien pobrać wszystkie kursy z backendu', () => {
    const dummyRates = [
      { id: 1, currency: 'euro', code: 'EUR', date: '2023-10-01', rate: 4.5 },
    ];

    service.getAllRates().subscribe((rates) => {
      expect(rates.length).toBe(1);
      expect(rates[0].code).toBe('EUR');
    });

    const req = httpMock.expectOne('http://localhost:8000/rates/all');
    expect(req.request.method).toBe('GET');
    req.flush(dummyRates); // Symulujemy odpowiedź serwera
  });
});
