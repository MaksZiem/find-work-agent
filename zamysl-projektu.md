# Find Work Agent — zamysł projektu

Wersja 2.0 • 13.12.2026 • Narzędzie osobiste, rynek polski, IT

## 1. W jednym zdaniu

Lokalna aplikacja na moim laptopie, która zbiera oferty IT z polskich portali i listę firm IT z wybranego miasta, ocenia je względem mojego profilu, robi benchmark mojego CV i na przycisk generuje maila do firmy — także takiej, która akurat nie rekrutuje.

## 2. Założenia

- **Tylko dla mnie.** Bez kont użytkowników, logowania, płatności i hostingu.
- **Działa lokalnie:** Python, lokalna strona w przeglądarce (`localhost`), baza SQLite w jednym pliku.
- **AI (Claude) tylko w trzech miejscach:** wywiad do profilu, benchmark CV względem oferty, generowanie maila. Wszystko inne (zbieranie danych, filtrowanie, ranking, statystyki) działa bez AI.
- **Miesięczny limit wydatków na AI**, ustawiany w aplikacji i twardo pilnowany.
- **Aplikacja nic nie wysyła sama.** Mail jest generowany na przycisk; kopiuję go albo otwieram w swoim programie pocztowym. Brak podłączenia skrzynki.
- **Nie scrapujemy:** pracuj.pl, theprotocol.it, LinkedIn.
- **Język CV i maila zależy od oferty** (polski albo angielski).

## 3. Źródła danych

### 3.1. Portale z ofertami

| Portal | Sposób pobierania | Uwagi |
|---|---|---|
| JustJoin.it | endpoint JSON używany przez stronę | stack z poziomami, widełki per typ umowy |
| NoFluffJobs | endpoint JSON używany przez stronę | wymagania must-have / nice-to-have, widełki |
| Bulldogjob | JSON albo HTML | do sprawdzenia przy implementacji |
| RocketJobs | jak JustJoin.it (ta sama firma) | głównie oferty spoza IT, filtr po kategorii |
| SolidJobs | JSON albo HTML | zawsze podane widełki |

Zasady:
- Każdy portal to osobny **adapter** z tym samym interfejsem: `pobierz() -> lista ofert w formacie wspólnym`. Zmiana na jednym portalu psuje tylko jeden adapter.
- Grzecznie: kilka zapytań na sekundę maksymalnie, cache odpowiedzi, uczciwy User-Agent.
- Dla każdego adaptera zapisany przykładowy plik odpowiedzi i test, który od razu pokaże, że portal zmienił format.

**Wspólny format oferty:** tytuł, firma, lokalizacje, tryb pracy (stacjonarnie / hybrydowo / zdalnie), typ umowy i widełki (osobno dla UoP i B2B, netto/brutto, miesięcznie/godzinowo), poziom, wymagane i mile widziane technologie, język ogłoszenia, wymagane języki, opis, link do aplikowania, data publikacji, źródło i link do źródła.

### 3.2. Firmy IT w wybranym mieście

1. **Google Places API (wyszukiwanie tekstowe):** zapytania i miasto ustawiam w aplikacji, np. „software house”, „firma IT”, „fintech” + „Warszawa”. Wynik: nazwa, adres, strona www, telefon, ocena i liczba opinii, link do Google Maps.
   - Wymaga klucza API i konta Google Cloud z podpiętą płatnością. Darmowy limit miesięczny powinien wystarczyć na jednorazowe zebranie kilkuset firm i okazjonalne odświeżanie.
   - Bez scrapowania samej wyszukiwarki ani mapy.
2. **Strona firmy:** pobranie strony głównej i podstron typu kontakt, kariera, o nas. Wyciągamy:
   - adresy e-mail, preferując ogólne (kontakt@, hr@, kariera@, jobs@);
   - NIP (walidowany sumą kontrolną) i numer KRS;
   - link do strony kariery i informację, czy firma ma otwarte rekrutacje (wykrycie systemów typu Teamtailor, Recruitee, eRecruiter, Greenhouse, Lever, Workable);
   - krótki opis działalności (z meta description i strony „o nas”), potrzebny potem do maila.
3. **Rejestry:**
   - **Biała lista podatników VAT (API Ministerstwa Finansów):** po NIP daje nazwę, KRS, REGON, adres i status. Darmowe, bez klucza, z dziennym limitem zapytań.
   - **API KRS (Ministerstwo Sprawiedliwości):** po numerze KRS daje odpis: data rejestracji, kapitał, zarząd, PKD.
   - **Wyszukiwanie po KRS w aplikacji:** wpisuję numer KRS albo NIP i dostaję kartę firmy. Wyszukiwanie po samej nazwie do sprawdzenia, bo oficjalne API raczej tego nie umożliwia.
   - KRS obejmuje spółki. Jednoosobowe działalności są w CEIDG; to ewentualnie później.

### 3.3. Łączenie danych

- **Kluczem firmy jest NIP.** Firma z Google Maps, z ofert i z KRS to jeden rekord. Gdy NIP-u brak, dopasowanie po znormalizowanej nazwie i domenie strony www, z możliwością ręcznego połączenia lub rozłączenia.
- **Deduplikacja ofert:** ta sama oferta z kilku portali to jeden rekord z kilkoma źródłami (dopasowanie po firmie, znormalizowanym tytule, mieście i zbliżonych widełkach).
- Przy firmie widać jej aktualne oferty z portali, a przy ofercie dane firmy.

## 4. Profil (wywiad z AI)

- **Wywiad w aplikacji:** czat z Claude, który zadaje pytania i na końcu zwraca ustrukturyzowany profil. Opcjonalnie start od wgranego CV (PDF), żeby nie odpowiadać na pytania, na które CV już odpowiada.
- **Profil zawiera:**
  - rolę docelową i poziom;
  - technologie z poziomem i latami doświadczenia;
  - doświadczenie zawodowe, projekty z mierzalnymi efektami, edukację, certyfikaty, języki;
  - preferencje: typ umowy, minimalne widełki (osobno UoP i B2B), tryb pracy, miasta i promień dojazdu, wielkość i typ firmy;
  - wykluczenia: technologie, branże, konkretne firmy.
- Każdy fakt zatwierdzam przed zapisem. Po wywiadzie profil można edytować zwykłym formularzem, bez AI.
- **Profil jest źródłem prawdy.** Benchmark i maile korzystają tylko z faktów z profilu: zero dopisanych kompetencji, stanowisk, dat, wyników i certyfikatów.

## 5. Wyszukiwarka i ranking ofert (bez AI)

**Filtry:** technologia (z synonimami, np. „Postgres” = „PostgreSQL”), poziom, typ umowy, minimalne widełki, tryb pracy, miasto, język ogłoszenia, wymagany język, źródło, data publikacji, firma, słowa kluczowe, wykluczenia, minimalny wynik dopasowania.

**Wynik dopasowania 0–100** liczony regułami z jawnym rozbiciem:
- pokrycie wymaganych technologii (z wagą poziomu);
- pokrycie technologii mile widzianych;
- zgodność poziomu;
- widełki względem mojego minimum;
- tryb pracy i lokalizacja;
- typ umowy i język.

Niespełnione wymaganie krytyczne (np. brak wymaganej technologii głównej, widełki poniżej minimum, praca tylko stacjonarnie w innym mieście) jest wyraźnie oznaczone. Wagi można zmieniać w ustawieniach.

**Ocena trafności:** przy każdej ofercie przyciski „trafne” / „nietrafne”. Statystyka pokazuje, czy ranking działa i jak zmieniać wagi.

## 6. Benchmark CV

Trzy warstwy. Pierwsze dwie bez AI, trzecia na żądanie.

1. **Czytelność dla ATS (bez AI):** z PDF-a wyciągamy tekst tak jak parser i pokazujemy, co z niego wyszło. Sprawdzamy:
   - czy tekst w ogóle się wyciąga (a nie jest skanem);
   - kolejność przy układzie w kolumnach;
   - wykrycie sekcji, dat i danych kontaktowych;
   - tabele, ikony i nietypowe znaki;
   - długość i obecność klauzuli RODO.

   Wynik: lista kontrolna z punktacją.
2. **CV względem rynku (bez AI):** dla mojej roli i poziomu bierzemy wszystkie zebrane oferty i liczymy, jak często występuje każda technologia. Wynik:
   - procent pokrycia rynku przez moje CV;
   - najczęściej wymagane technologie, których w CV brakuje (osobno: brakuje w CV, ale są w profilu, czyli źle pokazane; brakuje też w profilu, czyli luka kompetencyjna);
   - zmiana w czasie, bo każdy benchmark jest zapisywany z datą.
3. **CV względem konkretnej oferty:**
   - bez AI: pokrycie słów kluczowych i wymagań oferty;
   - z AI, na przycisk: analiza luk, czyli co pasuje, czego brakuje i co jest w profilu, ale nie w CV, plus konkretne propozycje zmian w CV w języku oferty. Każda propozycja oparta na faktach z profilu.

**Interpretacja:** niskie dopasowanie oferty oznacza, że to nie jest oferta dla mnie. Wysokie dopasowanie przy słabym benchmarku CV oznacza, że pasuję, ale CV tego nie pokazuje.

## 7. Generowanie maila

Przycisk „Wygeneruj maila” w dwóch miejscach:
- **przy ofercie:** mail aplikacyjny pod konkretne ogłoszenie;
- **przy firmie bez otwartej rekrutacji:** krótki mail z informacją o mnie i pytaniem o możliwość współpracy.

Szczegóły:
- Język zależny od oferty albo od języka strony firmy.
- Treść korzysta z profilu i danych firmy (czym się zajmuje, technologie z jej ofert i strony). Bez zmyślania.
- Wynik: temat i treść do edycji, przycisk „kopiuj” i link `mailto:`, który otwiera mój program pocztowy z wypełnionym adresem, tematem i treścią. CV dołączam ręcznie, bo `mailto:` nie obsługuje załączników.
- Adresat: ogólny adres firmy (kontakt@, hr@, kariera@). Prywatnych adresów pracowników nie wyciągamy.
- Po kliknięciu „wysłałem” firma lub oferta zmienia status i pojawia się przypomnienie o follow-upie.

## 8. Śledzenie

- **Statusy ofert:** nowa, zapisana, aplikowałem, rozmowa, oferta, odrzucona, nie interesuje.
- **Statusy firm:** do sprawdzenia, mail wygenerowany, wysłany, odpowiedź, rozmowa, nie interesuje.
- Notatki, daty, przypomnienia o follow-upie (np. po 7 dniach) widoczne na stronie głównej.
- Proste statystyki: ile aplikacji i maili, ile odpowiedzi, z jakich źródeł.

## 9. AI: zasady użycia i kosztów

- **Model:** Claude Opus 5.5 (`claude-opus-5-5`), do zmiany w ustawieniach. Effort ustawiony jawnie (`medium`), z obniżeniem do `low` dla prostszych zadań, jeśli jakość się utrzyma.
- **Szacunkowy koszt** przy cenie $4 / $20 za milion tokenów wejścia / wyjścia: benchmark jednej oferty i jeden mail to kilka centów, cały wywiad poniżej dolara. Dokładne wartości zmierzymy na pierwszych wywołaniach.
- **Limit miesięczny:**
  - każde wywołanie zapisuje zużycie tokenów z odpowiedzi API i przelicza je na koszt;
  - przed wywołaniem aplikacja sprawdza, czy limit nie jest przekroczony, i blokuje funkcje AI do końca miesiąca;
  - licznik wydatków jest widoczny w nagłówku strony.
- **Oszczędności:**
  - prompt caching dla stałej części zapytań (instrukcje, profil, CV);
  - wyniki AI zapisywane w bazie, więc ponowne otwarcie benchmarku czy maila nic nie kosztuje;
  - nowe wywołanie tylko po kliknięciu „wygeneruj ponownie”.
- **Strukturalne odpowiedzi** (structured outputs) dla profilu z wywiadu i dla benchmarku, żeby wynik zawsze dał się zapisać do bazy.
- **Logowanie:** `ant auth login` albo zmienna `ANTHROPIC_API_KEY` w pliku `.env`, który nie trafia do gita.

## 10. Technologia

- **Python 3.12+**, wbudowane środowisko `venv` i `pip`, zależności w `pyproject.toml` (bez dodatkowych narzędzi typu `uv`).
- **Serwer i interfejs:** FastAPI + szablony Jinja2 + HTMX (interaktywność bez osobnego frontendu w JS).
- **Baza:** SQLite przez SQLModel / SQLAlchemy.
- **Pobieranie danych:** `httpx` (asynchronicznie, z limitem równoległości) i `selectolax` do HTML-a.
- **PDF:** `pdfplumber` do wyciągania tekstu z CV.
- **AI:** oficjalne SDK `anthropic`.
- **Uruchamianie:** jedna komenda startuje serwer i otwiera przeglądarkę. Odświeżanie danych na przycisk „Odśwież” (w tle, z paskiem postępu) oraz automatycznie przy starcie, jeśli ostatnie pobranie było dawniej niż 12 godzin temu. Bez crona, bo laptop nie zawsze jest włączony.
- **Konfiguracja:** klucze API w `.env`; miasta, zapytania do Google Places, wagi rankingu i limit AI w ustawieniach aplikacji.
- **Prywatność:** wszystko zostaje lokalnie. Do Claude trafiają profil, CV i treść oferty tylko przy użyciu funkcji AI.

## 11. Etapy budowy

1. **Szkielet:** projekt Pythona (`venv`), FastAPI, SQLite, model danych (oferta, firma, źródło, profil, benchmark, mail, zużycie AI), strona startowa.
2. **Oferty:** adaptery JustJoin.it i NoFluffJobs, wspólny format, deduplikacja, lista ofert z filtrami.
3. **Profil:** formularz profilu, potem wywiad z AI i import CV, licznik i limit kosztów AI.
4. **Ranking:** wynik dopasowania z rozbiciem, oznaczanie trafności.
5. **Pozostałe portale:** Bulldogjob, RocketJobs, SolidJobs.
6. **Benchmark CV:** czytelność dla ATS i CV względem rynku (bez AI), potem CV względem oferty (z AI).
7. **Firmy:** Google Places, analiza stron firm, Biała lista VAT i KRS, wyszukiwanie po KRS/NIP, łączenie z ofertami.
8. **Maile:** generowanie przy ofercie i przy firmie, `mailto:`, statusy.
9. **Śledzenie:** statusy, follow-upy, statystyki.

Po etapie 4 aplikacja jest już używalna do codziennego przeglądania ofert.

## 12. Ryzyka

| Ryzyko | Co robimy |
|---|---|
| Portal zmienia format lub endpoint | osobne adaptery, test na zapisanej odpowiedzi, czytelny komunikat w aplikacji, który portal przestał działać |
| Blokada IP przez portal | mała liczba zapytań, cache, odświeżanie najwyżej kilka razy dziennie |
| Koszt Google Places | ograniczenie liczby zapytań w ustawieniach, zapis wyników, odświeżanie firm rzadko (np. raz w miesiącu) |
| Brak NIP-u lub maila na stronie firmy | ręczne uzupełnienie w karcie firmy, link do formularza kontaktowego jako alternatywa |
| Limity API Białej listy VAT | cache wyników, odpytywanie tylko nowych NIP-ów |
| Koszt AI | twardy limit miesięczny, cache wyników, AI tylko na przycisk |
| Dane osobowe w zebranych danych | tylko adresy ogólne firm, wszystko lokalnie, CV i profil nie opuszczają laptopa poza wywołaniami AI |

## 13. Potrzebne ode mnie przed startem

- Klucz do Claude API (albo `ant auth login`) i miesięczny limit wydatków.
- Klucz Google Places API (konto Google Cloud z płatnością) — potrzebny dopiero w etapie 7.
- Aktualne CV w PDF.
- Miasta i zapytania do wyszukiwania firm — ustawiane w aplikacji.
