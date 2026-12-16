**Către:** echipa Frontend · **De la:** R (Data Analysis — raportare, E6) · **Data:** 16.12.2026

Salut! Am terminat raportul v0.3 și dicționarul de date pentru E6
(`data-analysis/raport/raport.md`, `data-analysis/documentatie/dictionar-date.md`). Cinci lucruri de care aveți nevoie
la interfață:

1. **`sector` = denumirea diviziunii CAEN (2 cifre)**, nu secțiunea mare („Construcții”, „Comerț…”). Numele sunt
   deja în `frontend__firme_judet_galati__2020_2025__v1.json` (câmpul `sector`, nomenclator Rev.3; diviziunea 45 din
   Rev.2) — folosiți-le direct, nu inventați altele.
2. **Numărul de angajați lipsește la unele firme** (câmp gol / `null` în date). Afișați **„fără date”**, nu `0`.
   (În date apare și `0` explicit la câteva firme; verificăm cu T dacă înseamnă valoare raportată sau lipsă și vă
   confirmăm.)
3. **Liberty Galați (CUI 1639739) nu are bilanț depus pe 2025.** În grafice și evoluții trebuie o notă; pentru
   comparații 2024 → 2025 folosiți seria fără Liberty.
4. **În topuri afișați doar firmele active** — exact perimetrul din `mf__top_profit__2025__v1.csv` și
   `mf__agregat_diviziuni__2025__v1.csv`; nu adăugați firme radiate sau suspendate.
5. **Numele de câmpuri și parametrii nu se potrivesc cu contractul backend-ului**: la voi `year`, `profit`,
   `profit:desc`, `reports`; în API sunt `an`, `netProfit`, `sort=-net_profit`, iar `reports`/`history` și
   `/options` lipsesc. Trebuie să vă puneți de acord cu backend-ul pe contractul v1 (traducerea rămâne o singură dată,
   în `app/schemas/`).
6. **Pagina „Ce lipsește în Galați” are acum datele E5:** `indicator_local__2025__v1.csv` + `.json` (scor provizoriu,
   fără factorul forță de muncă, normalizat pe municipiu; prag D3 = 100 de firme în orașele de comparație),
   `indicator_local__stabilitate__2025__v1.csv` (5 variante), `indicator_local__evolutie__2020_2025__v1.csv` și
   `clasament_orase__2025__v1.csv` + `.json` (8 orașe × 7 criterii). Backend-ul a prevăzut ruta `/opportunities`
   (încă neimplementată) și lipsește și pagina în frontend — forma răspunsului rămâne de pus de acord.
   **Bonus:** `frontend__firme_judet_galati__2020_2025__v1.json` are cele 21.400 de firme din județ în formatul
   `CompanyDetail` (id = CUI, name, cui, city, address, caen, sector, reports cu year/revenue/profit/employees).

Dicționarul are fiecare coloană cu tip, unitate, explicație și exemplu (inclusiv fișierele E5, §2.8–§2.13); acolo
găsiți și celelalte câmpuri (`judet`, `stare`, `profit_per_angajat`, `marja_atipica`). Orice neclaritate, întrebați aici.
