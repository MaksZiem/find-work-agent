# Plan działania

Szczegóły założeń: [zamysl-projektu.md](zamysl-projektu.md). Ten plik to lista zadań; odhaczamy je na bieżąco.

## Zasady pracy

- Małe kroki. Każdy etap kończy się działającą aplikacją, przejściem testów i commitem.
- Każdy etap ma warunek „gotowe, gdy”: sprawdzasz go w przeglądarce, zanim pójdziemy dalej.
- Zmiana decyzji: najpierw poprawiamy [zamysl-projektu.md](zamysl-projektu.md), potem kod.

## Struktura projektu

```
find-work-agent/
  pyproject.toml
  .env.example            # wzór pliku z kluczami API
  src/jobagent/
    main.py               # start serwera i otwarcie przeglądarki
    config.py
    db.py, models.py
    sources/              # adaptery portali: base, justjoin, nofluff, ...
    matching/             # słownik technologii, normalizacja, ranking
    cv/                   # parsowanie PDF, benchmark
    companies/            # Google Places, strony firm, Biała lista VAT, KRS
    ai/                   # klient Claude, limit kosztów, prompty
    web/                  # trasy, szablony, pliki statyczne
  tests/
    fixtures/             # zapisane odpowiedzi portali i rejestrów
  data/                   # baza SQLite, CV (poza gitem)
```

## Etap 0: przygotowanie

- [ ] Pierwszy commit z zamysłem i planem
- [x] `.gitignore`: `data/`, `.env`, `.venv/`
- [x] Środowisko: wbudowany `venv` (bez instalowania `uv`)
- [ ] Klucz Claude API w `.env` — **Ty**, potrzebny dopiero w etapie 3

## Etap 1: szkielet

**Gotowe, gdy:** `.venv/bin/jobagent` otwiera w przeglądarce stronę z nawigacją i pustą listą ofert.

- [x] `pyproject.toml`: FastAPI, Uvicorn, Jinja2, SQLModel, httpx, selectolax, pdfplumber, anthropic, pytest
- [x] Układ strony z HTMX; zakładki: Oferty, Firmy, Profil, Benchmark, Ustawienia
- [x] SQLite i pierwsze modele: oferta, źródło oferty, firma, ustawienia
- [x] Strona ustawień (na razie: miasta, limit AI)
- [x] Pierwszy test i komenda do uruchamiania testów (instrukcja w [README.md](README.md))

## Etap 2: oferty z JustJoin.it i NoFluffJobs

**Gotowe, gdy:** po kliknięciu „Odśwież” widzę oferty z obu portali, bez duplikatów, z działającymi filtrami.

- [ ] Rozpoznanie na żywo, jak oba portale udostępniają dane
- [ ] Wspólny format oferty i interfejs adaptera
- [ ] Adapter JustJoin.it i test na zapisanej odpowiedzi
- [ ] Adapter NoFluffJobs i test na zapisanej odpowiedzi
- [ ] Słownik technologii z synonimami
- [ ] Normalizacja widełek: UoP/B2B, netto/brutto, stawka godzinowa przeliczona na miesięczną
- [ ] Deduplikacja ofert z kilku portali
- [ ] Odświeżanie w tle z paskiem postępu; automatycznie przy starcie, jeśli dane są starsze niż 12 h
- [ ] Lista ofert z filtrami i strona szczegółów oferty
- [ ] Status portali: ostatnie pobranie, liczba ofert, błąd

## Etap 3: profil i AI

**Gotowe, gdy:** mam zapisany profil (z formularza albo z wywiadu), a licznik kosztów AI pokazuje wydatki.

- [ ] Formularz profilu (bez AI), żeby ranking działał od razu
- [ ] Moduł AI: klient Claude, zapis zużycia tokenów, przeliczanie na koszt
- [ ] Twardy limit miesięczny i licznik wydatków w nagłówku strony
- [ ] Import CV z PDF jako punkt startowy profilu
- [ ] Wywiad w formie czatu, kończący się ustrukturyzowanym profilem
- [ ] Zatwierdzanie każdego faktu przed zapisem

## Etap 4: ranking ofert — pierwsza używalna wersja

**Gotowe, gdy:** lista sortuje się według dopasowania, a każda oferta ma rozbicie wyniku i oznaczone wymagania krytyczne.

- [ ] Wynik 0–100 liczony regułami z rozbiciem na składowe
- [ ] Oznaczanie niespełnionych wymagań krytycznych
- [ ] Wagi do zmiany w ustawieniach
- [ ] Przyciski „trafne” / „nietrafne” i statystyka trafności

## Etap 5: pozostałe portale

**Gotowe, gdy:** oferty z pięciu portali są w jednej liście, bez duplikatów.

- [ ] Bulldogjob: rozpoznanie, adapter, test
- [ ] RocketJobs: rozpoznanie, adapter, test
- [ ] SolidJobs: rozpoznanie, adapter, test

## Etap 6: benchmark CV

**Gotowe, gdy:** po wgraniu CV widzę wszystkie trzy warstwy benchmarku, a wyniki zapisują się z datą.

- [ ] Czytelność dla ATS: tekst z PDF-a tak, jak widzi go parser, i lista kontrolna z punktacją
- [ ] CV względem rynku: pokrycie technologii z ofert dla mojej roli, brakujące technologie, historia wyników
- [ ] CV względem oferty: pokrycie wymagań (bez AI)
- [ ] CV względem oferty: analiza luk i propozycje zmian (AI na przycisk, wynik zapisany)

## Etap 7: firmy

**Gotowe, gdy:** widzę listę firm IT z wybranego miasta z mailami, NIP-em, danymi z KRS i informacją, czy rekrutują.

- [ ] Google Places: zapytania z ustawień, limit zapytań — klucz API od **Ciebie**
- [ ] Analiza strony firmy: maile ogólne, NIP, KRS, strona kariery i system rekrutacyjny, krótki opis
- [ ] Biała lista VAT (NIP → KRS, REGON, adres)
- [ ] API KRS (odpis) i karta firmy
- [ ] Wyszukiwanie po numerze KRS lub NIP
- [ ] Łączenie firm z ofertami (NIP, domena) i ręczne łączenie
- [ ] Lista firm z filtrami: rekrutuje / nie rekrutuje, ma maila, ocena w Google

## Etap 8: maile

**Gotowe, gdy:** przy ofercie i przy firmie mogę wygenerować maila, poprawić go i otworzyć w programie pocztowym.

- [ ] Przycisk przy ofercie: mail aplikacyjny
- [ ] Przycisk przy firmie bez rekrutacji: mail z informacją o mnie
- [ ] Język zależny od oferty albo strony firmy
- [ ] Edycja, przycisk „kopiuj” i link `mailto:`
- [ ] Przycisk „wysłałem” zmieniający status

## Etap 9: śledzenie

**Gotowe, gdy:** strona główna pokazuje aplikacje, wysłane maile i follow-upy na dziś.

- [ ] Statusy ofert i firm, notatki
- [ ] Przypomnienia o follow-upie
- [ ] Statystyki: aplikacje, maile, odpowiedzi według źródła

## Co jest potrzebne od Ciebie

| Co | Kiedy |
|---|---|
| Klucz Claude API i miesięczny limit | przed etapem 3 |
| CV w PDF | etap 3 |
| Klucz Google Places API (konto Google Cloud z płatnością) | przed etapem 7 |
