# Dicționar de date — GalaBizz

> Echipa **Data Analysis** · livrabil **E6** (rol R — Raportare & interfață externă) · versiunea **1.3** · 16.12.2026
>
> Documentul descrie fiecare fișier din `data-analysis/date/output/` (E2, E3 și E5): ce conține, ce înseamnă un rând și ce
> înseamnă fiecare coloană (nume, tip, unitate, explicație, exemplu). Pornește de la contractul din
> [`README-data.md`](README-data.md) §9 și de la antetele scripturilor din `scripts/`. Unde ceva nu e clar, am pus
> întrebare pentru **T** în §6 — **nu am completat prin presupuneri**. Pentru surse și proveniență:
> [`surse.md`](surse.md); pentru raport: [`../raport/raport.md`](../raport/raport.md); pentru integrarea
> consumatorilor (backend, frontend, QA, marketing, agenți AI): [`../dependencies.md`](../dependencies.md).

---

## 0. Pe scurt

- Sumele sunt în **lei (RON)**, valori întregi, **lei curenți** (nu sunt ajustate cu inflația).
- **Lipsa unei valori se scrie cu câmp gol (`null` în JSON), nu `0`.** `0` apare doar când sursa a raportat efectiv 0
  (ex. `nr_salariati = 0` la o firmă fără salariați).
- Un rând din blocul `firma` = **o firmă, un an fiscal**. Cheia naturală este **CUI** (întreg, fără `RO`, validat cu
  cifra de control).
- Fișierele sunt UTF-8, separator `,`, linii `\n` (LF). Codurile CAEN se citesc ca **text** (`0111`, nu `111`).
- `marja_net`, `marja_agregata`, `marja_mediana`, `pondere_profitabile`, `crestere_ca*` și `acoperire_*` sunt **fracții**
  (0,3099 = 30,99%), cu 4 zecimale; `profit_per_angajat` are 2 zecimale. În raport se afișează procentual.

---

## 1. Surse, perimetre, convenții

### 1.1 Surse

| Sursă | Ce dă | Fișiere | Detalii |
|---|---|---|---|
| **Ministerul Finanțelor — situații financiare anuale** (data.gov.ro) | cifra de afaceri, rezultat net, salariați, CAEN | `date/raw/<an>/web_{uu,bl_bs_sl,ir}_an<an>.txt` | patru fișiere pe an: `uu` (majoritatea firmelor), `bl_bs_sl` (mari și mijlocii), `ir` (IFRS), `instit_de_credit` (bănci, format separat) |
| **Ministerul Finanțelor — identificare plătitori** | denumire, județ, localitate, stare | `date/staging/mf__firme_identitate__2020_2025__v1.csv` (derivat) | extras în 2026; fișierele originale nu sunt în git |
| **Nomenclatoare CAEN** | CAEN Rev.2 / Rev.3, diviziuni și clase, corespondența Rev.2 → Rev.3 | `caen_nomenclator_v1.csv` (E2) | livrat de A (16.12.2026): 88 div. + 615 clase Rev.2, 87 div. + 651 clase Rev.3; denumiri ca în sursă (inclusiv greșeli de tipar); `sector` din `frontend__firme_judet_galati__2020_2025__v1.json` le folosește în forma curățată (45 din Rev.2) |
| **INS — SIRUTA S1 2026** | denumirile oficiale ale localităților; verificarea localităților 2025 | `siruta__nepotriviri_localitati__2025__v1.csv` (E2) | 282 nepotriviri (scriere / grafie veche / lipsă) pentru Galați + 7 județe benchmark; **necorectate** (propuneri de verificat) |
| **Identificare MF — maparea stării** | `stare_sursa → stare` | `stare_mapare_v1.csv` (E2) | vocabulare: `activa`, `suspendata`, `radiata`, `necunoscut` (detalii §2.15) |
| **INS — Recensământul Populației și Locuințelor 2021** | populația rezidentă la 1 decembrie 2021, pe municipii | `recensamant__populatie_municipii__2021__v1.csv` (extras E5) | Tabel 1.22, INS; folosită la toate cifrele „pe locuitor” din E5 (constantă, nu se schimbă anual) |

Inventarul complet, cu URL-uri, licențe, date de descărcare și capcane: [`surse.md`](surse.md).

### 1.2 Perimetre (cifrele depind de perimetru)

| Perimetru | Fișiere | Criterii de intrare | Firme 2025 |
|---|---|---|---|
| **Activ** | `mf__top_profit__2025__v1.csv`, `mf__agregat_diviziuni__2025__v1.csv` | `stare` ∈ {`INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE`}, `cifra_afaceri > 0`, rezultat net raportat | **689.666** național · **13.755** județul Galați |
| **Toate firmele cu bilanț** | `mf__evolutie__2020_2025__v1.csv`, `mf__evolutie_diviziuni__2020_2025__v1.csv`, `mf__top_profit__2020_2024__v1.csv` | `cifra_afaceri > 0`, rezultat net raportat, **orice stare** (starea este cea din 2026) | **698.822** național · **13.826** județul Galați |
| **Eșantion backend** | `exemplu__firme_galati__2025.csv/.json` | 30 de firme din județul Galați: top 22 după profit + 4 fără salariați + 4 cu cele mai mari pierderi | 30 |
| **E5 — indicator local / clasament orașe** | `indicator_local__2025__v1.csv/.json`, `indicator_local__stabilitate__2025__v1.csv`, `clasament_orase__2025__v1.csv/.json` | firme **active** cu CA > 0, după **sediul social**, în cele 8 municipii (Galați + 7 orașe benchmark); populația RPL 2021; prag D3 = 100 de firme în orașele de comparație | 8.508 în municipiul Galați (din care 8.508 cu rezultat) · 54 diviziuni CAEN în clasament |
| **E5 — evoluția gap-ului** | `indicator_local__evolutie__2020_2025__v1.csv` | firme cu CA > 0 și rezultat raportat, **orice stare**, doar municipiul Galați; 86 de diviziuni × 6 ani | 516 rânduri |
| **Frontend JSON** | `frontend__firme_judet_galati__2020_2025__v1.json` | toate firmele din județul Galați cu cel puțin un bilanț în 2020–2025, indiferent de stare și de CA; include adresa completă | 21.400 firme · 95.726 bilanțuri · 169 localități |

Topurile și agregatul din 2025 folosesc firmele **active** (altfel intră în clasamente firme radiate); seria
2020–2025 folosește **toate** firmele cu bilanț, pentru că starea din 2026 ar scoate din anii vechi firmele care au
fost active atunci și s-au închis între timp. Fișierele E5 de orașe folosesc tot firmele **active** (indicator_local,
clasament_orase), cu excepția evoluției gap-ului, care păstrează perimetrul seriei (toate firmele cu bilanț). Diferența pe 2025: 689.666 vs 698.822 firme; 2.701,44 vs 2.720,57 mld.
lei cifră de afaceri. **Nu amesteca perimetrele într-o comparație.** Raportul de acoperire numără 698.888 firme cu
CA > 0 în 2025; seria are 698.822 pentru că exclude firmele fără rezultat net raportat și valorile suspecte.

**Nu intră în perimetrele de firme:** băncile (format diferit, `web_instit_de_credit`; au fișier separat `mf__top_banci__2020_2025__v1.csv`, §2.16), PFA-urile, întreprinderile
individuale, instituțiile publice, firmele cu CA ≤ 0 sau fără rezultat net raportat, valorile aberante documentate
în antetul [`construieste_serie_2020_2025.py`](../scripts/construieste_serie_2020_2025.py).

### 1.3 Convenții

- `snake_case`; diacritice cu virgulă (ș, ț); județul și localitatea normalizate la nomenclatorul INS.
- `caen_diviziune` = primele 2 cifre din `cod_caen`; **nivelul sigur pentru comparații** între ani.
- `domeniu` = secțiunea CAEN A–U (se repetă pentru mai multe diviziuni: 41, 42, 43 sunt toate „Construcții”).
- **CAEN:** 2020–2023 sunt doar Rev.2; 2024 are încă 14 firme cu coduri Rev.3; 2025 amestecă Rev.2 și Rev.3.
  Diviziunile **45, 46, 47, 95** sunt marcate `afectata_rev3 = da` și nu se compară cu anii anteriori.
- `stare`, `denumire`, `judet`, `localitate` sunt cele din **identificarea 2026**; o firmă închisă între timp poate
  avea câmpurile lipsă. `stare_sursa` (valoarea brută din MF) se citește prin `stare_mapare_v1.csv` (§2.15).
- `esantion_mic = da` când `nr_firme < 30` (marja mediană e fragilă).

---

## 2. Fișierele din `date/output/` — conținut și coloane

### 2.0 Inventar

| Fișier | Granularitate (un rând =) | Rânduri | Cheie | Perimetru |
|---|---|---:|---|---|
| `exemplu__firme_galati__2025.csv` / `.json` | o firmă | 30 | `cui` | eșantion backend |
| `mf__top_profit__2025__v1.csv` | o firmă într-un clasament | 200 | `clasament` + `loc` | activ, 2025 |
| `mf__top_profit__2020_2024__v1.csv` | o firmă într-un clasament, într-un an | 1.000 | `clasament` + `an_fiscal` + `loc` | toate firmele cu bilanț, 2020–2024 |
| `mf__agregat_diviziuni__2025__v1.csv` | o diviziune CAEN × un nivel | 166 | `nivel` + `caen_diviziune` | activ, 2025 |
| `mf__evolutie__2020_2025__v1.csv` | un nivel × un an | 18 | `nivel` + `an_fiscal` | toate firmele cu bilanț |
| `mf__evolutie_diviziuni__2020_2025__v1.csv` | un nivel × o diviziune × un an | 998 | `nivel` + `caen_diviziune` + `an_fiscal` | toate firmele cu bilanț |
| `validare__etl_backend__2025__v1.csv` / `.json` | o diferență pe un câmp la o firmă | 4.704 | `cui` + `camp` | comparație cu ETL-ul backend (2025) |
| `indicator_local__2025__v1.csv` / `.json` | o diviziune CAEN × un municipiu (8 orașe) | 704 | `localitate` + `cod_caen` | activ, sediu social, 2025; prag D3 = 100 |
| `indicator_local__stabilitate__2025__v1.csv` | o diviziune CAEN candidată la top 10 | 16 | `cod_caen` | topul oportunităților în 5 variante de benchmark |
| `indicator_local__evolutie__2020_2025__v1.csv` | un an × o diviziune CAEN (doar municipiul Galați) | 516 | `an_fiscal` + `cod_caen` | toate firmele cu bilanț, 2020–2025 |
| `clasament_orase__2025__v1.csv` / `.json` | un municipiu (Galați + 7 orașe benchmark) | 8 | `localitate` | activ, sediu social, 2025; populația RPL 2021 |
| `recensamant__populatie_municipii__2021__v1.csv` | un municipiu | 8 | `localitate` | populația rezidentă, RPL 2021 |
| `frontend__firme_judet_galati__2020_2025__v1.json` | o firmă (cu rândurile anuale în `reports`) | 21.400 firme | `id` (CUI) | toate stările, județul Galați, 2020–2025 |
| `caen_nomenclator_v1.csv` | o diviziune sau o clasă CAEN, într-o versiune | 1.441 | `versiune` + `nivel` + `cod` | nomenclator (nu e perimetru de firme) |
| `stare_mapare_v1.csv` | o valoare `STARE` din sursa MF | 11 | `stare_sursa` | corespondență `stare_sursa → stare` |
| `mf__top_banci__2020_2025__v1.csv` | o bancă într-un an | 398 | `an_fiscal` + `cui` | bănci (format separat), toate băncile, 2020–2025 |
| `siruta__nepotriviri_localitati__2025__v1.csv` | o localitate care nu se potrivește cu SIRUTA | 282 | `judet` + `localitate` | localitățile 2025, Galați + 7 județe benchmark; necorectate |
| `siruta__nepotriviri_localitati__2020_2025__v2.csv` | o denumire de localitate nepotrivită (toate județele, 2020–2025) | 1.326 | `judet` + `localitate` | comparație SIRUTA pe toate județele; `corectura_sigura` + `localitate_corectata` |
| `validare__etl_backend__2025__v2.csv` / `.json` | o diferență pe un câmp la o firmă | 3.120 | `cui` + `camp` | comparație cu ETL-ul backend (2025), versiunea curentă |

Numele respectă convenția `sursa__continut__an__versiune.csv`. Fișierele `v1` nu se modifică în loc: orice corecție
iese ca `v2`.

---

### 2.1 `exemplu__firme_galati__2025.csv` și `.json`

**Ce conține.** 30 de firme din județul Galați, anul 2025, în formatul contractului, pentru backend și testele QA.
Selecție: top 22 după profit net + 4 firme fără număr de salariați + 4 firme cu cele mai mari pierderi.
**Un rând = o firmă (un CUI) în anul fiscal 2025.** CSV-ul are 30 de rânduri + header; JSON-ul are aceleași 30 de
obiecte, cu `null` explicit (în CSV câmpul e gol).

| Nume | Tip | Unitate | Explicație | Exemplu (rândul 1) |
|---|---|---|---|---|
| `cui` | int | — | Codul unic de identificare, fără `RO`; cheia firmei | `5437520` |
| `denumire` | text \| null | — | Denumirea din identificarea MF; `null` dacă firma nu are identificare | `ARCADA COMPANY SA` |
| `cod_caen` | text(4) | — | Codul CAEN din bilanț, completat cu zerouri la stânga | `4213` |
| `caen_diviziune` | text(2) | — | Primele 2 cifre din `cod_caen` | `42` |
| `judet` | text \| null | — | Județul normalizat (listă închisă) | `Galați` |
| `localitate` | text \| null | — | Localitatea normalizată (diacritice cu virgulă, title-case) | `Galați` |
| `an_fiscal` | int | an | Anul exercițiului financiar | `2025` |
| `cifra_afaceri` | int | lei | Cifra de afaceri netă (`I13` din bilanț) | `1666252241` |
| `profit_net` | int | lei | Rezultatul net: `I18 − I19` (profit net − pierdere netă); negativ = pierdere | `516350371` |
| `marja_net` | number \| null | fracție (0–1) | `profit_net / cifra_afaceri`, 4 zecimale; `null` dacă CA ≤ 0 | `0.3099` |
| `nr_salariati` | int \| null | nr. angajați | Numărul mediu de salariați (`I20`); `null` dacă lipsește | `976` |
| `profit_per_angajat` | number \| null | lei/angajat | `profit_net / nr_salariati`, 2 zecimale; `null` dacă salariați = 0 sau `null` | `529047.51` |
| `stare` | text \| null | — | **Valoarea brută din MF** (`INREGISTRAT`, `TRANSFER(SOSIRE)`), nu enum-ul din contract | `INREGISTRAT` |
| `sursa_bilant` | text | — | Fișierul MF din care vin cifrele: `uu`, `bl_bs_sl` sau `ir` | `bl_bs_sl` |

**De știut:** în eșantion, 4 firme au `nr_salariati` = `null` (și `profit_per_angajat` = `null`) și 4 au profit
negativ. Lipsește `stare_sursa` (există doar `stare`, cu valoarea brută) și lipsesc `domeniu` și `caen_descriere`;
vezi întrebările 5 și 10 din §6.

---

### 2.2 `mf__top_profit__2025__v1.csv`

**Ce conține.** Top 100 național + top 100 județul Galați după profitul net, 2025 (perimetrul **activ**).
**Un rând = o firmă într-un clasament** (200 de rânduri: primele 100 `clasament = national`, următoarele 100
`clasament = judet_galati`). O firmă din Galați apare de două ori: o dată în clasamentul național și o dată în cel
județean — nu sunt duplicate, sunt două clasamente. Ordine: `profit_net` descrescător, la egalitate `cui` crescător.

| Nume | Tip | Unitate | Explicație | Exemplu (`judet_galati`, loc 1) |
|---|---|---|---|---|
| `clasament` | text | — | `national` sau `judet_galati` | `judet_galati` |
| `loc` | int | poziție (1–100) | Poziția în clasament | `1` |
| `cui` | int | — | CUI fără `RO` | `5437520` |
| `denumire` | text \| null | — | Denumirea din identificarea MF | `ARCADA COMPANY SA` |
| `cod_caen` | text(4) | — | Cod CAEN (4 cifre, text) | `4213` |
| `caen_diviziune` | text(2) | — | Primele 2 cifre din cod | `42` |
| `domeniu` | text | — | Secțiunea CAEN A–U (se repetă între diviziuni) | `Construcții` |
| `judet` | text \| null | — | Județul | `Galați` |
| `localitate` | text \| null | — | Localitatea sediului | `Galați` |
| `an_fiscal` | int | an | Anul | `2025` |
| `cifra_afaceri` | int | lei | Cifra de afaceri netă (`I13`) | `1666252241` |
| `profit_net` | int | lei | Rezultat net (`I18 − I19`) | `516350371` |
| `marja_net` | number | fracție | `profit_net / cifra_afaceri`, 4 zecimale | `0.3099` |
| `nr_salariati` | int \| null | nr. angajați | Număr mediu de salariați; `null` dacă lipsește | `976` |
| `profit_per_angajat` | number \| null | lei/angajat | `profit_net / nr_salariati`, 2 zecimale | `529047.51` |
| `crestere_ca` | number \| null | fracție | `CA 2025 / CA 2024 − 1`, doar dacă firma are CA > 0 în 2024; altfel gol | `0.1849` |
| `marja_atipica` | text `da`/`nu` | — | `da` când `profit_net > cifra_afaceri` (ex. venituri din dividende); firma se marchează, nu se exclude | `nu` |
| `stare_sursa` | text \| null | — | Valoarea brută a stării din MF | `INREGISTRAT` |
| `sursa_bilant` | text | — | `uu`, `bl_bs_sl` sau `ir` | `bl_bs_sl` |

**De știut:** la poziția 8 național, `COMPANIA NATIONALA UNIFARM SA` (CUI `11653560`) are `profit_net` =
`1000031406` la `cifra_afaceri` = `274425570` → `marja_net` = `3.6441`, `marja_atipica` = `da`; este păstrată în
clasament și marcată. În topurile din anii vechi (fișierul 2.3) unele firme au `denumire`, `judet` sau `localitate`
goale (identificarea e din 2026).

---

### 2.3 `mf__top_profit__2020_2024__v1.csv`

**Ce conține.** Top 100 național + top 100 județul Galați pentru fiecare an 2020–2024 (5 ani × 2 clasamente × 100 =
1.000 de rânduri), perimetrul **toate firmele cu bilanț** (indiferent de stare). Aceleași coloane ca fișierul 2.2.
**Un rând = o firmă într-un clasament, într-un an.**

Coloanele sunt identice cu cele din 2.2 (19 coloane); exemplul de mai jos este rândul `national`, anul 2020, locul 1.

| Nume | Tip | Unitate | Explicație | Exemplu (`national`, 2020, loc 1) |
|---|---|---|---|---|
| `clasament` | text | — | `national` sau `judet_galati` | `national` |
| `loc` | int | poziție (1–100) | Poziția în clasament | `1` |
| `cui` | int | — | CUI fără `RO` | `2816464` |
| `denumire` | text \| null | — | Denumirea din identificarea MF | `DEDEMAN SRL` |
| `cod_caen` | text(4) | — | Cod CAEN (4 cifre, text) | `4752` |
| `caen_diviziune` | text(2) | — | Primele 2 cifre din cod | `47` |
| `domeniu` | text | — | Secțiunea CAEN A–U | `Comerț cu ridicata și cu amănuntul` |
| `judet` | text \| null | — | Județul | `Bacău` |
| `localitate` | text \| null | — | Localitatea sediului | `Bacău` |
| `an_fiscal` | int | an | Anul (2020–2024 în acest fișier) | `2020` |
| `cifra_afaceri` | int | lei | Cifra de afaceri netă (`I13`) | `9081995962` |
| `profit_net` | int | lei | Rezultat net (`I18 − I19`) | `1454402589` |
| `marja_net` | number | fracție | `profit_net / cifra_afaceri`, 4 zecimale | `0.1601` |
| `nr_salariati` | int \| null | nr. angajați | Număr mediu de salariați; `null` dacă lipsește | `11374` |
| `profit_per_angajat` | number \| null | lei/angajat | `profit_net / nr_salariati`, 2 zecimale | `127870.81` |
| `crestere_ca` | number \| null | fracție | `CA an / CA an−1 − 1`, doar dacă firma are CA > 0 în anul anterior; gol la primul an al seriei | `""` (gol) |
| `marja_atipica` | text `da`/`nu` | — | `da` când `profit_net > cifra_afaceri` | `nu` |
| `stare_sursa` | text \| null | — | Valoarea brută a stării din MF | `INREGISTRAT` |
| `sursa_bilant` | text | — | `uu`, `bl_bs_sl` sau `ir` | `bl_bs_sl` |

**De știut:** anul 2025 nu este în acest fișier (există `mf__top_profit__2025__v1.csv`). Perimetrul diferă între cele
două fișiere (aici toate stările, acolo doar firmele active); pentru comparații 2024 → 2025 se folosește
`mf__evolutie__2020_2025__v1.csv`. 2020–2024 sunt doar CAEN Rev.2.

---

### 2.4 `mf__agregat_diviziuni__2025__v1.csv`

**Ce conține.** Agregate pe diviziune CAEN (2 cifre) × nivel (`national`, `judet_galati`), 2025, perimetrul **activ**:
88 de diviziuni la nivel național + 78 în județul Galați = 166 rânduri.
**Un rând = o diviziune CAEN într-un nivel geografic** (nu o firmă).

| Nume | Tip | Unitate | Explicație | Exemplu (`judet_galati`, 46) |
|---|---|---|---|---|
| `nivel` | text | — | `national` sau `judet_galati` | `judet_galati` |
| `an_fiscal` | int | an | Anul | `2025` |
| `caen_diviziune` | text(2) | — | Primele 2 cifre din codul CAEN | `46` |
| `domeniu` | text | — | Secțiunea CAEN A–U | `Comerț cu ridicata și cu amănuntul` |
| `nr_firme` | int | firme | Firmele eligibile din grup | `884` |
| `nr_firme_profitabile` | int | firme | Firmele cu `profit_net > 0` | `671` |
| `pondere_profitabile` | number | fracție | `nr_firme_profitabile / nr_firme`, 4 zecimale | `0.7590` |
| `cifra_afaceri` | int | lei | Suma cifrelor de afaceri | `10692533734` |
| `profit_net` | int | lei | Suma profiturilor nete (poate fi negativă) | `362846583` |
| `marja_agregata` | number | fracție | `profit_net / cifra_afaceri` | `0.0339` |
| `marja_mediana` | number | fracție | Mediana `marja_net` a firmelor din grup | `0.0363` |
| `nr_salariati` | int \| null | nr. angajați | Suma salariaților doar la firmele care raportează; `null` dacă niciuna nu raportează | `7663` |
| `nr_firme_cu_salariati` | int | firme | Câte firme din grup raportează salariați | `707` |
| `nr_firme_doi_ani` | int | firme | Firmele cu CA > 0 și în 2024 (baza creșterii) | `810` |
| `crestere_ca_agregata` | number \| null | fracție | `Σ CA 2025 / Σ CA 2024 − 1` pe firmele cu doi ani; `null` dacă `nr_firme_doi_ani = 0` | `0.0353` |
| `crestere_ca_mediana` | number \| null | fracție | Mediana creșterilor individuale; `null` dacă nu există firme cu doi ani | `0.0170` |
| `esantion_mic` | text `da`/`nu` | — | `da` când `nr_firme < 30` | `nu` (ex. `da` la `judet_galati` 35, `nr_firme = 11`) |
| `afectata_rev3` | text `da`/`nu` | — | `da` pentru diviziunile 45, 46, 47, 95 (2025 amestecă Rev.2 și Rev.3) | `da` |

**De știut:** exemplu de rând național: `national`, `46`, `nr_firme = 47291`, `cifra_afaceri = 564588396243`,
`profit_net = 25199813971`, `marja_agregata = 0.0446`, `marja_mediana = 0.0459`. Diviziunile cu `afectata_rev3 = da`
nu se compară cu 2024 (în Rev.3 diviziunea 45 dispare și se împarte între celelalte).

---

### 2.5 `mf__evolutie__2020_2025__v1.csv`

**Ce conține.** Totaluri pe an și pe nivel: `national`, `judet_galati` și `judet_galati_fara_liberty` (3 × 6 ani =
18 rânduri), perimetrul **toate firmele cu bilanț**.
**Un rând = un nivel geografic într-un an.**

| Nume | Tip | Unitate | Explicație | Exemplu (`national`, 2025) |
|---|---|---|---|---|
| `nivel` | text | — | `national` \| `judet_galati` \| `judet_galati_fara_liberty` | `national` |
| `an_fiscal` | int | an | 2020–2025 | `2025` |
| `nr_firme` | int | firme | Firmele din perimetru în anul respectiv | `698822` |
| `nr_firme_profitabile` | int | firme | Firmele cu `profit_net > 0` | `501700` |
| `pondere_profitabile` | number | fracție | `nr_firme_profitabile / nr_firme` | `0.7179` |
| `cifra_afaceri` | int | lei | Suma cifrelor de afaceri | `2720565142122` |
| `profit_net` | int | lei | Suma profiturilor nete | `170943122803` |
| `marja_agregata` | number | fracție | `profit_net / cifra_afaceri` | `0.0628` |
| `marja_mediana` | number | fracție | Mediana marjelor firmelor | `0.0790` |
| `nr_salariati` | int \| null | nr. angajați | Suma salariaților raportați | `3900684` |
| `nr_firme_cu_salariati` | int | firme | Câte firme raportează salariați | `535901` |
| `acoperire_firme` | number | fracție | Firmele cu identificare (nume, județ) din totalul firmelor naționale | `0.9951` |
| `acoperire_ca` | number | fracție | Cifra de afaceri a firmelor cu identificare din CA națională | `0.9997` |

**De știut:** `judet_galati_fara_liberty` exclude Liberty Galați (CUI `1639739`) în toți anii; Liberty nu are bilanț
în setul 2025. Exemplu: `judet_galati_fara_liberty`, 2025 → `nr_firme = 13826`, `cifra_afaceri = 34525946286`,
`profit_net = 2493406552`, `marja_agregata = 0.0722`. `acoperire_firme` și `acoperire_ca` se referă la
**identificare**, nu la bilanțuri (în 2020: 0,8912 / 0,9821 → 10,9% din firmele cu bilanț nu mai aveau nume/județ în
identificarea 2026).

---

### 2.6 `mf__evolutie_diviziuni__2020_2025__v1.csv`

**Ce conține.** Totaluri pe nivel (`national`, `judet_galati`) × diviziune CAEN × an (2020–2025), perimetrul
**toate firmele cu bilanț**: 998 rânduri (528 național + 470 județul Galați).
**Un rând = un nivel × o diviziune CAEN × un an.**

| Nume | Tip | Unitate | Explicație | Exemplu (`judet_galati`, 42, 2025) |
|---|---|---|---|---|
| `nivel` | text | — | `national` sau `judet_galati` | `judet_galati` |
| `an_fiscal` | int | an | 2020–2025 | `2025` |
| `caen_diviziune` | text(2) | — | Primele 2 cifre din cod | `42` |
| `domeniu` | text | — | Secțiunea CAEN | `Construcții` |
| `nr_firme` | int | firme | Firmele eligibile din grup | `80` |
| `nr_firme_profitabile` | int | firme | Firmele cu `profit_net > 0` | `66` |
| `pondere_profitabile` | number | fracție | `nr_firme_profitabile / nr_firme` | `0.8250` |
| `cifra_afaceri` | int | lei | Suma cifrelor de afaceri | `3209113427` |
| `profit_net` | int | lei | Suma profiturilor nete | `614860921` |
| `marja_agregata` | number | fracție | `profit_net / cifra_afaceri` | `0.1916` |
| `marja_mediana` | number | fracție | Mediana marjelor firmelor | `0.1229` |
| `nr_salariati` | int \| null | nr. angajați | Suma salariaților raportați | `3638` |
| `nr_firme_cu_salariati` | int | firme | Câte firme raportează salariați | `70` |
| `esantion_mic` | text `da`/`nu` | — | `da` când `nr_firme < 30` | `nu` |
| `afectata_rev3` | text `da`/`nu` | — | `da` pentru 45, 46, 47, 95 | `nu` |

**De știut:** fișierul **nu** conține `nr_firme_doi_ani` și coloanele `crestere_ca_*` (există doar în agregatul 2025)
și nu are nivelul `judet_galati_fara_liberty` — vezi întrebările 7 și 14 din §6.

---

### 2.7 `validare__etl_backend__2025__v1.csv` și `.json`

**Ce conține.** Comparația firmă cu firmă dintre setul derivat al echipei de date și ETL-ul backend
(`backend/app/etl/`, commit `65ec8e5`, PR #9), pentru 2025: 918.334 firme în ambele seturi. Nu este un fișier de
cifre economice, ci un raport de diferențe pentru backend/QA.
**Un rând = o diferență pe un singur câmp la o firmă** (4.704 rânduri). Diferențele sistematice (starea, sedila)
sunt doar în `.json`, nu pe fiecare firmă.

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `cui` | int | — | CUI-ul firmei cu diferență | `3163` |
| `camp` | text | — | Câmpul comparat: `denumire`, `judet`, `localitate`, `marja_net` | `marja_net` |
| `valoare_noastra` | text \| null | — | Valoarea din setul echipei de date; gol = `null` | `""` (gol) |
| `valoare_etl` | text \| null | — | Valoarea din ETL-ul backend | `3.1207` |
| `tip` | text | — | `pierdut_in_etl`, `valoare_diferita` sau `calculat_desi_trebuia_null` | `calculat_desi_trebuia_null` |

Distribuția diferențelor (CSV):

| `camp` | `tip` | Rânduri | Exemplu |
|---|---|---:|---|
| `localitate` | `valoare_diferita` | 3.120 | scriere diferită a localității |
| `marja_net` | `calculat_desi_trebuia_null` | 403 | CA ≤ 0, dar ETL-ul a calculat marja (`3.1207` la CUI `3163`) |
| `denumire` | `valoare_diferita` | 393 | ghilimele tăiate de ETL |
| `judet` | `pierdut_in_etl` | 275 | necompletat în ETL |
| `denumire` | `pierdut_in_etl` | 256 | ex. CUI `232981`: noi `MSM BLOCK SA`, ETL gol |
| `localitate` | `pierdut_in_etl` | 256 | necompletată în ETL |
| `judet` | `valoare_diferita` | 1 | CUI `52184828`: noi `SUCEAVA`, ETL `București` |

Cheile din `.json`: `firme_set_derivat` (918334), `firme_etl` (918334), `firme_comune` (918334),
`diferente_pe_firma` (aceeași distribuție ca mai sus), `sistematic_stare_noi_vs_etl` (ex. `INREGISTRAT -> unknown`:
783292), `sistematic_sedila_ramasa_in_etl` (`localitate`: 188750, `denumire`: 19964),
`top50_profit_ca_pozitiva_aceleasi_pozitii` (50), `firme_galati` (`set_derivat`: 17911, `etl`: 17908).

**Stare:** o parte din corecturi sunt propuse în PR-urile deschise #13–#15 (stare, ghilimele, diacritice/prefix
sat); până la integrare, diferențele rămân deschise și validarea se reia pe commit-ul nou.

---

### 2.8 `indicator_local__2025__v1.csv` și `.json`

**Ce conține.** Blocul de oportunitate locală („ce lipsește în Galați”) pentru **8 municipii** (Galați + Iași, Constanța,
Brăila, Bacău, Craiova, Cluj-Napoca, Timișoara) × **88 de diviziuni CAEN** (2 cifre): densitatea firmelor, benchmark-ul
celorlalte 7 orașe, gap-ul, scorul de oportunitate, încrederea și volumul. 704 rânduri (8 × 88).

**Un rând = o diviziune CAEN (2 cifre) într-un municipiu, 2025.** Conține toate diviziunile evaluate pentru oraș, nu
doar topul; câmpurile `in_clasament`, `scor_oportunitate` și `benchmark` arată de ce o diviziune intră sau nu în top.

| Nume | Tip | Unitate | Explicație | Exemplu (Galați, 62) |
|---|---|---|---|---|
| `localitate` | text | — | municipiul (Galați + 7 orașe benchmark) | `Galați` |
| `cod_caen` | text(2) | — | diviziunea CAEN (primele 2 cifre) | `62` |
| `nr_firme` | int | firme | firme **active** cu CA > 0, cu sediul în municipiu, în diviziune | `277` |
| `firme_la_1000_locuitori` | number | firme / 1.000 locuitori | `nr_firme / populație × 1000` (populația RPL 2021) | `1.2715` (1,27) |
| `benchmark` | number | firme / 1.000 locuitori | media densităților din celelalte 7 orașe (fără localitatea rândului) | `3.5521` |
| `gap` | number | firme / 1.000 locuitori | `benchmark − firme_la_1000_locuitori` | `2.2806` |
| `scor_oportunitate` | number | 0–1 | `max(gap, 0) / benchmark × max(marja_mediana, 0)`, **normalizat pe municipiu** (scorul maxim al orașului = 1); `0` când gap ≤ 0; `null` când rândul nu e în clasament | `1.0` |
| `incredere` | text | — | `ridicata` dacă volumul (firme în cele 7 orașe) ≥ 500; `medie` dacă 100–499; `scazuta` dacă < 100 sau diviziunea e 45/46/47/95 | `ridicata` |
| `benchmark_mediana` | number | firme / 1.000 locuitori | mediana densităților din celelalte 7 orașe (varianta mediană de benchmark) | `2.1141` |
| `marja_mediana` | number | fracție | mediana marjelor nete ale firmelor din diviziune, **nivel național** (din `mf__agregat_diviziuni__2025__v1.csv`, nivel `national`) | `0.5419` (54,19%) |
| `firme_orase_comparatie` | int | firme | numărul total de firme din diviziune în cele 7 orașe de comparație (volumul care dă încrederea) | `6477` |
| `in_clasament` | text `da`/`nu` | — | `da` dacă volumul ≥ pragul D3 (100 de firme) și benchmark > 0 și `marja_mediana` există | `da` |
| `afectata_rev3` | text `da`/`nu` | — | diviziune din 45, 46, 47, 95 (CAEN Rev.2 + Rev.3 amestecat în 2025) | `nu` |

**Scorul, pe scurt:** în 2025, topul se calculează **provizoriu**, fără factorul forță de muncă (E4); scorurile se
compară **doar între diviziunile aceluiași oraș**, pentru că fiecare municipiu are propriul maxim (= 1). Pragul
**D3 = 100 de firme** în orașele de comparație a fost stabilit de `specificatie-indicator_local.md` (F, 16.12.2026).
`.json` are aceleași rânduri și chei, cu numerele tip număr.

---

### 2.9 `indicator_local__stabilitate__2025__v1.csv`

**Ce conține.** Testul de stabilitate al topului de oportunitate: pentru fiecare diviziune candidată (16 diviziuni: top
10 la varianta de bază + cele care intră în top 10 în vreo variantă), locul în cele **5 variante de benchmark**.

**Un rând = o diviziune CAEN candidată.** Variantele: (1) `loc_baza` — media celor 7 orașe; (2) `loc_mediana` — mediana
densităților; (3) `loc_fara_cluj` — fără Cluj-Napoca; (4) `loc_orase_similare` — doar cu orașe similare (fără Cluj-Napoca,
Iași, Timișoara); (5) `loc_gap_absolut` — ordonare după gap-ul absolut (nu după scor). `stabil = da` când diviziunea
e în top 10 în **toate** cele 5 variante.

| Nume | Tip | Unitate | Explicație | Exemplu (70) |
|---|---|---|---|---|
| `cod_caen` | text(2) | — | diviziunea CAEN | `70` |
| `loc_baza` | int | loc (1–10+) | locul după scorul cu benchmark = media celor 7 orașe | `2` |
| `loc_mediana` | int | loc | locul cu benchmark = mediana densităților celor 7 orașe | `3` |
| `loc_fara_cluj` | int | loc | locul fără Cluj-Napoca din benchmark | `2` |
| `loc_orase_similare` | int \| null | loc | locul cu doar orașele similare (Bacău, Brăila, Constanța, Craiova); gol dacă a ieșit din top 10 | `4` |
| `loc_gap_absolut` | int | loc | locul după gap-ul absolut (firme / 1.000 locuitori) | `5` |
| `variante_in_top10` | int | din 5 | în câte variante diviziunea e în top 10 | `5` |
| `stabil` | text `da`/`nu` | — | `da` dacă `variante_in_top10 = 5` | `da` |
| `afectata_rev3` | text `da`/`nu` | — | diviziune din 45, 46, 47, 95 | `nu` |

---

### 2.10 `indicator_local__evolutie__2020_2025__v1.csv`

**Ce conține.** Gap-ul relativ al municipiului Galați față de celelalte 7 orașe, **an cu an, 2020–2025**, pe
diviziune CAEN (2 cifre): 516 rânduri = 6 ani × 86 de diviziuni. Perimetru: firme cu CA > 0 și rezultat raportat,
indiferent de stare (ca seria 2020–2025); se folosește pentru a vedea dacă un gap se închide sau se adâncește, nu
pentru nivelul din 2025 (acolo se citește `indicator_local__2025__v1.csv`).

| Nume | Tip | Unitate | Explicație | Exemplu (Galați, 2025, 62) |
|---|---|---|---|---|
| `an_fiscal` | int | an | 2020–2025 | `2025` |
| `localitate` | text | — | doar municipiul Galați | `Galați` |
| `cod_caen` | text(2) | — | diviziunea CAEN | `62` |
| `nr_firme` | int | firme | firme cu CA > 0 și rezultat în municipiu, în diviziune | `279` |
| `firme_la_1000_locuitori` | number | firme / 1.000 locuitori | `nr_firme / populație × 1000` (aceeași populație RPL 2021) | `1.2807` |
| `benchmark` | number | firme / 1.000 locuitori | media densităților celorlalte 7 orașe | `3.6493` |
| `benchmark_mediana` | number | firme / 1.000 locuitori | mediana densităților celorlalte 7 orașe | `2.1483` |
| `gap` | number | firme / 1.000 locuitori | `benchmark − firme_la_1000_locuitori` | `2.3686` |
| `gap_relativ` | number | fracție | `gap / benchmark` (0,6491 = 64,9% sub benchmark) | `0.6491` |
| `firme_orase_comparatie` | int | firme | firmele din diviziune în cele 7 orașe de comparație | `6662` |
| `stabil_top_2025` | text `da`/`nu` | — | diviziunea e stabilă în topul 2025 (ca în 2.9) | `nu` |
| `comparabil` | text `da`/`nu` | — | `nu` pentru 45, 46, 47, 95 în 2025 (CAEN schimbat) | `da` |

---

### 2.11 `clasament_orase__2025__v1.csv` și `.json`

**Ce conține.** Clasamentul multi-criteriu al celor **8 municipii** (Galați + 7 orașe benchmark), 2025, pe 7 criterii
cu ponderi egale: firme la 1.000 de locuitori, CA/locuitor, profit net/locuitor, ponderea firmelor profitabile, marja
mediană, salariați la 1.000 de locuitori (din bilanțuri, firmele care raportează) și diversitatea domeniilor.

**Un rând = un municipiu.** Fiecare criteriu dă un loc 1–8 (1 = cel mai bun; egalitate = același loc); `rang_mediu`
= media celor 7 locuri; `loc_final` = locul după `rang_mediu`. Fișierul `.json` are aceleași rânduri, cu numere.

| Nume | Tip | Unitate | Explicație | Exemplu (Galați) |
|---|---|---|---|---|
| `localitate` | text | — | municipiul | `Galați` |
| `judet` | text | — | județul | `Galați` |
| `populatie` | int | locuitori | populația rezidentă, RPL 2021 (aceeași pentru toți anii) | `217851` |
| `nr_firme` | int | firme | firme active cu CA > 0, sediul social în municipiu | `8508` |
| `nr_firme_cu_rezultat` | int | firme | dintre ele, cu rezultat net raportat | `8508` |
| `nr_firme_cu_salariati` | int | firme | dintre ele, cu număr de salariați raportat (restul nu intră la suma de salariați) | `6644` |
| `firme_la_1000_locuitori` | number | firme / 1.000 locuitori | `nr_firme / populatie × 1000` | `39.0542` |
| `cifra_afaceri_pe_locuitor` | int | lei / locuitor | `Σ cifra_afaceri / populatie` | `119882` |
| `profit_net_pe_locuitor` | int | lei / locuitor | `Σ profit_net / populatie` | `8334` |
| `pondere_profitabile` | number | fracție | firme cu profit net > 0 / firme cu rezultat | `0.7174` (71,7%) |
| `marja_mediana` | number | fracție | mediana `profit_net / cifra_afaceri` pe firmele din municipiu | `0.0690` (6,9%) |
| `salariati_la_1000_locuitori` | number | salariați / 1.000 locuitori | `Σ nr_salariati (firmele care raportează) / populatie × 1000` | `222.5282` |
| `diversitate_domenii` | number | 0–1 | indicele Shannon pe diviziuni CAEN, împărțit la `ln(numărul de diviziuni)` din oraș | `0.7837` |
| `nr_diviziuni` | int | diviziuni | câte diviziuni CAEN au cel puțin o firmă în municipiu | `76` |
| `loc_firme_la_1000_locuitori` | int | loc 1–8 | locul la densitatea firmelor | `7` |
| `loc_cifra_afaceri_pe_locuitor` | int | loc 1–8 | locul la CA/locuitor | `7` |
| `loc_profit_net_pe_locuitor` | int | loc 1–8 | locul la profit net/locuitor | `6` |
| `loc_pondere_profitabile` | int | loc 1–8 | locul la ponderea firmelor profitabile | `6` |
| `loc_marja_mediana` | int | loc 1–8 | locul la marja mediană | `7` |
| `loc_salariati_la_1000_locuitori` | int | loc 1–8 | locul la salariați/1.000 locuitori | `7` |
| `loc_diversitate_domenii` | int | loc 1–8 | locul la diversitate | `4` |
| `rang_mediu` | number | loc (medie) | media celor 7 locuri, cu ponderi egale | `6.29` |
| `loc_final` | int | loc 1–8 | locul după `rang_mediu` | `7` |

---

### 2.12 `recensamant__populatie_municipii__2021__v1.csv`

**Ce conține.** Populația rezidentă la 1 decembrie 2021 (RPL 2021, INS, Tabel 1.22) pentru cele 8 municipii din
calculele „pe locuitor” (E5). **Un rând = un municipiu.**

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `localitate` | text | — | municipiul | `Galați` |
| `judet` | text | — | județul | `Galați` |
| `populatie` | int | locuitori | populația rezidentă la 1 decembrie 2021 | `217851` |
| `sursa` | text | — | citarea sursei | `INS, RPL 2021, Tabel 1.22, populația rezidentă la 1 decembrie 2021` |

---

### 2.13 `frontend__firme_judet_galati__2020_2025__v1.json`

**Ce conține.** Fișierul pregătit pentru frontend: **21.400 de firme** din județul Galați (169 de localități), cu
**95.726 de bilanțuri** 2020–2025 în formatul `CompanyDetail` folosit de interfață (`id`, `name`, `cui`, `city`,
`address`, `caen`, `sector`, `reports`). Include toate stările și toate firmele cu cel puțin un bilanț (fără filtrare
de CA); **144** de firme nu au adresă. `sector` = denumirea diviziunii CAEN (2 cifre) din nomenclatorul Rev.3
(diviziunea 45 ia denumirea din Rev.2, conform deciziei din `surse.md`); este și sursa numelor de diviziuni folosite
pe etichetele din raport. Nu se folosește la calculele din raport (doar la etichete și de către frontend).

**Un element = o firmă**, cu lista de bilanțuri anuale în `reports`.

| Nume | Tip | Unitate | Explicație | Exemplu (primul element) |
|---|---|---|---|---|
| `id` | int | — | CUI-ul firmei (cheia din rutele frontend) | `1109112` |
| `name` | text | — | denumirea | `NAZAR-TRANS SRL` |
| `cui` | text | — | CUI ca text | `1109112` |
| `city` | text \| null | — | localitatea din identificare (județul Galați) | `Tecuci` |
| `address` | text \| null | — | adresa completă (`null` la 144 de firme) | `Str. Muzei nr. 15, Tecuci` |
| `caen` | text(4) | — | codul CAEN din ultimul bilanț | `4752` |
| `sector` | text | — | denumirea diviziunii CAEN (2 cifre), Rev.3 | `Comerț cu amănuntul` |
| `reports` | listă | — | bilanțurile anuale, în ordine cronologică; fiecare are `year` (int), `revenue` (int lei \| null), `profit` (int lei \| null), `employees` (int \| null) | vezi mai jos |

Exemplu de bilanț din `reports`: `{"year": 2020, "revenue": 1319054, "profit": 111239, "employees": 3}`. `employees`
poate fi `null` (lipsă) și atunci interfața afișează „fără date”, nu 0.

---

### 2.14 `caen_nomenclator_v1.csv`

**Ce conține.** Nomenclatorul CAEN **Rev.2 + Rev.3** (diviziuni de 2 cifre și clase de 4 cifre), cu secțiunea și
marcajul schimbării dintre versiuni: **1.441 rânduri** = Rev.2 88 diviziuni + 615 clase, Rev.3 87 diviziuni + 651 clase
(grupele nu intră). **Un rând = un cod CAEN într-o versiune și la un nivel.** Denumirile sunt ca în sursă (inclusiv
greșelile de tipar ale ONRC; doar sedilele ș/ț au fost normalizate); pentru etichete curate folosim `sector` din
`frontend__firme_judet_galati__2020_2025__v1.json`.

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `versiune` | text | — | `Rev.2` sau `Rev.3` | `Rev.3` |
| `nivel` | text | — | `diviziune` (2 cifre) sau `clasa` (4 cifre) | `clasa` |
| `cod` | text | — | codul CAEN, cu zerourile din față | `6210` |
| `denumire` | text | — | denumirea din sursă | `Activități de realizare a soft-ului la comandă (software orientat client)` |
| `sectiune` | text | — | secțiunea CAEN A–U | `K` |
| `sursa` | text | — | actul normativ | `Ordin INS 377/2024 (MO 385/2024)` |
| `schimbare_rev2_rev3` | text | — | `identic` / `partial` / `alt_sens` / `doar_rev2` / `doar_rev3`; aceeași valoare pe ambele rânduri ale codului | `doar_rev3` |

**De știut:** diviziunea **45** există doar în Rev.2 (`doar_rev2`), de aceea nu are corespondent Rev.3; 26 de clase
au **alt sens** cu același cod, 170 se schimbă parțial. Rev.2: 88 de diviziuni; Rev.3: 87 (fără 45). Nu modificați
fișierul pentru a „corecta” denumirile — e oglinda sursei.

---

### 2.15 `stare_mapare_v1.csv`

**Ce conține.** Corespondența dintre valoarea brută `STARE` din identificarea MF 2026 și vocabularul `stare`
(`activa` / `suspendata` / `radiata` / `necunoscut`): **11 rânduri**, inclusiv rândul pentru valoarea goală.
**Un rând = o valoare `stare_sursa`.**

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `stare_sursa` | text | — | valoarea brută din sursă (poate fi gol) | `TRANSFER(SOSIRE)` |
| `stare` | text | — | `activa`, `suspendata`, `radiata`, `necunoscut` | `activa` |
| `observatii` | text | — | motivul / nota | `PR #13 backend; sediul mutat din alt județ` |

**Reguli (decise de A, 16.12.2026):** `INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE` → `activa`;
`SUSPENDARE ACTIVITATE` → `suspendata`; `RADIERE`, `DIZOLVARE FARA LICHIDARE(FUZIUNE)`,
`DIZOLVARE FARA LICHIDARE(DIVIZARE)`, `LICHIDAT` → `radiata`; `DIZOLVARE CU LICHIDARE(INCEPUT LICHIDARE)`,
`MODIFICARE PUBLICI` și gol → `necunoscut`. Topurile păstrează în continuare `stare_sursa`; conversia se aplică la
încărcarea în backend.

---

### 2.16 `mf__top_banci__2020_2025__v1.csv`

**Ce conține.** Toate **băncile** (inclusiv sucursale ale băncilor străine și bănci cooperatiste), pe fiecare an
2020–2025: **398 rânduri** = 2020: 72, 2021: 68, 2022: 66, 2023: 65, 2024: 66, 2025: 61. **Un rând = o bancă într-un
an.** Băncile au alt format de bilanț decât firmele și **nu intră în topurile/rapoartele E6** (livrabil separat).

| Nume | Tip | Unitate | Explicație | Exemplu (2025, loc 1) |
|---|---|---|---|---|
| `an_fiscal` | int | an | 2020–2025 | `2025` |
| `loc` | int \| null | poziție | locul după `profit_net` în anul respectiv; gol dacă banca nu are rezultat raportat | `1` |
| `cui` | int | — | CUI | `5022670` |
| `denumire` | text \| null | — | denumirea din identificarea 2026 | `BANCA TRANSILVANIA SA` |
| `judet`, `localitate` | text \| null | — | sediul | `Cluj`, `Cluj-Napoca` |
| `cooperatista` | text `da`/`nu` | — | bancă cooperatistă | `nu` |
| `profit_net` | int \| null | lei | „Profit sau pierdere aferentă exercițiului” (`I17`), verificat contra coloanei finale de rezultat | `4095289537` |
| `profit_net_an_anterior` | int \| null | lei | profitul net din anul anterior, dacă există | `3531677657` |
| `cifra_afaceri` | int \| null | lei | există **doar din 2024** (I23); înainte e gol | `15635481988` |
| `marja_net` | number \| null | fracție | `profit_net / cifra_afaceri`, doar când CA > 0 (deci din 2024) | `0.2619` |
| `stare_sursa` | text \| null | — | valoarea brută din MF | `INREGISTRAT` |

**Limite în sursă:** în fișierul MF pe 2021 lipsește BRD (CUI 361579), deci topul pe 2021 e incomplet; CUI 13710450
nu are rezultat în 2020–2021 (rând fără `loc`/`profit_net`); unele bănci închise nu au denumire (lipsesc din
identificarea 2026). Corectura pe 2022: rezultatul e în **I20**, nu în I21 (descriptorul vechi) — `I17` e câmpul
folosit, egal cu rezultatul final în toți anii.

---

### 2.17 `siruta__nepotriviri_localitati__2025__v1.csv`

**Ce conține.** Localitățile din setul curățat 2025 care **nu se potrivesc** cu nomenclatorul SIRUTA (INS, S1 2026):
**282 rânduri** pentru Galați + cele 7 județe benchmark. **Un rând = o localitate nepotrivită.** Fișierul este o listă
de lucru: **nu corectează nimic**, `propunere_siruta` e doar o sugestie de verificat de om.

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `judet` | text | — | județul | `Galați` |
| `localitate` | text | — | denumirea din datele curățate | `Nămoloasa Sat` |
| `nr_firme_2025` | int | firme | câte firme au această localitate în 2025 | `7` |
| `tip_nepotrivire` | text | — | `scriere` (239), `grafie_veche` (33), `lipsa` (10) | `scriere` |
| `propunere_siruta` | text \| null | — | denumirea SIRUTA sugerată; gol la `lipsa` | `NĂMOLOASA-SAT` |
| `cod_siruta` | text \| null | — | codul (codurile) SIRUTA; mai multe separate prin `|` | `76790` |

**Pe județe:** Cluj 74, Dolj 59, Timiș 56, Iași 51, Brăila 19, Bacău 11, Constanța 10, Galați 2 (Nămoloasa Sat —
scriere; Cosmești Vale — lipsă).

**Versiunea v2 (16.12.2026) — `siruta__nepotriviri_localitati__2020_2025__v2.csv`** extinde verificarea la **toate
județele și toate anii 2020–2025**: 1.326 de denumiri nepotrivite (`nr_randuri_2020_2025` = rânduri firmă-an), cu două
coloane noi față de v1: **`corectura_sigura`** (`da`/`nu`) și **`localitate_corectata`** (denumirea aplicată în setul
curățat v2; gol când corectura nu e sigură). O corectură e „sigură” doar când există o singură denumire SIRUTA candidată
în județ și se adaugă doar diacritice/cratimă/spațiu, fără să scoată sau să schimbe un diacritic existent. Corecturile
sigure sunt aplicate în `date/staging/mf__firme_curate__<an>__v2_parte<n>.csv` (local; `localitate_originala` păstrează
forma din sursă; `caen_versiune` e coloană nouă acolo). Fișierul v1 rămâne pentru referință (2025, Galați + benchmark).

---

### 2.18 `validare__etl_backend__2025__v2.csv` și `.json`

**Ce conține.** A doua rundă de validare a ETL-ului backend față de setul derivat 2025 (backend `d4f3508` + PR #16):
**918.334 din 918.334 de firme trec**, iar la nivel financiar, CAEN, marjă și denumiri sunt **0 diferențe**; top 50
după profit are aceleași poziții. **3.120 rânduri** de diferențe rămase (față de 4.704 în v1, §2.7):
3.101 `localitate/valoare_diferita` — toate „Tîrgu Mureș”, scris corect de ETL față de sursă — și 19
`judet/pierdut_in_etl` (`1.Eroare` → `null`). **Un rând = o diferență pe un câmp la o firmă.** Fișierul `.json` are
aceleași coloane + rezumat: 918.334 firme, 3.101 + 19 diferențe, top 50 identic, 126 de firme cu stări rare
`necunoscut`.

| Nume | Tip | Unitate | Explicație | Exemplu |
|---|---|---|---|---|
| `cui` | int | — | CUI-ul firmei | `792431` |
| `camp` | text | — | câmpul care diferă: `localitate` (3.101) sau `judet` (19) | `localitate` |
| `valoare_noastra` | text \| null | — | valoarea din setul derivat | `Tîrgu Mureş` |
| `valoare_etl` | text \| null | — | valoarea din ETL-ul backend | `Târgu Mureș` |
| `tip` | text | — | `valoare_diferita` (3.101) sau `pierdut_in_etl` (19) | `valoare_diferita` |

**v2 este referința curentă**; §2.7 (v1) rămâne istoric. Diferențele rămase sunt de scriere/curățenie, nu de cifre;
de urmărit decizia pe localități (propunerile SIRUTA, §2.17) și importul în baza de date.

---

## 3. Blocul `indicator_local` — livrat de E5 (16.12.2026)

Analiza de oportunitate („ce lipsește în Galați”) a fost livrată pe 16.12.2026 și este documentată pe coloane în
**§2.8–§2.12**; specificația de calcul: [`specificatie-indicator_local.md`](specificatie-indicator_local.md)
(F, 16.12.2026). Ce a schimbat față de specificația inițială:

- `confidence` a devenit câmpul **`incredere`** (`ridicata` / `medie` / `scazuta`) și depinde de volumul din cele 7 orașe
  de comparație și de `afectata_rev3` (nu de gap).
- `cod_caen` este **diviziunea CAEN (2 cifre)**, nu codul de 4 cifre.
- `scor_oportunitate` e **provizoriu**: fără factorul forță de muncă (E4); se normalizează **pe municipiu**
  (scorul maxim al orașului = 1), deci nu se compară scoruri între orașe.
- pragul de volum **D3 = 100 de firme** în orașele de comparație este aplicat prin `in_clasament`; la rândurile
  neclasate (`in_clasament = nu`) `scor_oportunitate` e gol, dar `firme_la_1000_locuitori`, `benchmark`, `gap`,
  `incredere` și `marja_mediana` rămân calculate (utile pentru diagnostic). Cele 4 diviziuni care intră în clasament dar au
  `incredere = scazuta` sunt 45, 46, 47 și 95.
- au apărut, peste specificație: `indicator_local__stabilitate__2025__v1.csv` (5 variante de benchmark),
  `indicator_local__evolutie__2020_2025__v1.csv` (2020–2025), `clasament_orase__2025__v1.csv/.json` (8 orașe × 7 criterii),
  `recensamant__populatie_municipii__2021__v1.csv` (populația RPL 2021) și `frontend__firme_judet_galati__2020_2025__v1.json`.

Capitolul 3 și capitolul 5 din raport sunt completate din aceste fișiere; capitolul 4 (forța de muncă) rămâne „de
completat” până la E4. Numele diviziunilor (2 cifre) sunt în `sector` din fișierul pentru frontend (vezi §6, întrebarea 4).

---

## 4. Formule și definiții

| Indicator | Formulă | Condiție | Rotunjire | Unde |
|---|---|---|---|---|
| `marja_net` | `profit_net / cifra_afaceri` | `cifra_afaceri > 0`; altfel `null` | 4 zecimale, fracție | top, exemplu |
| `profit_per_angajat` | `profit_net / nr_salariati` | `nr_salariati > 0` și raportat; altfel `null` | 2 zecimale | top, exemplu |
| `marja_agregata` | `Σ profit_net / Σ cifra_afaceri` | grup nevid | 4 zecimale, fracție | agregat, evolutie_diviziuni, evolutie |
| `marja_mediana` | mediana valorilor `marja_net` ale firmelor din grup | grup nevid | 4 zecimale, fracție | agregat, evolutie_diviziuni, evolutie |
| `pondere_profitabile` | `nr_firme_profitabile / nr_firme` | — | 4 zecimale, fracție | agregat, evolutie, evolutie_diviziuni |
| `crestere_ca` | `CA_an / CA_an-1 − 1` | CA > 0 în ambii ani; altfel `null` | 4 zecimale, fracție | top |
| `crestere_ca_agregata` | `Σ CA_2025 / Σ CA_2024 − 1`, pe firmele cu doi ani | `nr_firme_doi_ani > 0` | 4 zecimale | agregat 2025 |
| `crestere_ca_mediana` | mediana `crestere_ca` individuale | există firme cu doi ani | 4 zecimale | agregat 2025 |
| `acoperire_firme` | firme cu identificare / firme naționale | — | 4 zecimale | evolutie |
| `acoperire_ca` | CA firmelor cu identificare / CA națională | — | 4 zecimale | evolutie |
| `esantion_mic` | `nr_firme < 30` | — | text `da`/`nu` | agregat, evolutie_diviziuni |
| `afectata_rev3` | diviziune ∈ {45, 46, 47, 95} | — | text `da`/`nu` | agregat, evolutie_diviziuni |
| `marja_atipica` | `profit_net > cifra_afaceri` | — | text `da`/`nu` | top |
| `firme_la_1000_locuitori` | `nr_firme / populatie × 1000` | populația RPL 2021 | 4 zecimale | indicator_local, evolutie_gap, clasament_orase |
| `benchmark` | media densităților celorlalte 7 orașe | 7 orașe cu date | 4 zecimale | indicator_local, evolutie_gap |
| `gap` | `benchmark − firme_la_1000_locuitori` | — | 4 zecimale | indicator_local, evolutie_gap |
| `gap_relativ` | `gap / benchmark` | benchmark > 0 | 4 zecimale, fracție | evolutie_gap |
| `scor_oportunitate` | `max(gap, 0) / benchmark × max(marja_mediana_națională, 0)`, apoi împărțit la scorul maxim al municipiului | în clasament (volum ≥ D3, benchmark > 0, marjă existentă) | 4 zecimale (afișat 2) | indicator_local |
| `diversitate_domenii` | `−Σ p_i ln p_i / ln(nr_diviziuni)` | cel puțin 2 diviziuni | 4 zecimale | clasament_orase |
| `rang_mediu` | media celor 7 locuri, ponderi egale | — | 2 zecimale | clasament_orase |

**De ce două marje.** `marja_agregata` e dominată de firmele mari; `marja_mediana` descrie „firma mediană” din
diviziune și nu e trasă de outlieri. Ambele sunt corecte, răspund la întrebări diferite; nu le compara direct.
Toate fracțiile se înmulțesc cu 100 la afișare (`0.3099` = 30,99%). Backend-ul stochează și expune fracția
(`netMargin` 0..1).

---

## 5. Calitatea datelor și limite

### 5.1 Ce știm din raportul de acoperire (2025)

Din [`raport_acoperire.md`](raport_acoperire.md) (descărcat 02.12.2026):

| Verificare | Rezultat |
|---|---:|
| Firme și bănci în setul 2025 | 918.395 |
| Cu nume și județ | 98,9% (10.259 fără, 1,1%) |
| CUI repetat / cifră de control greșită | 0 / 0 |
| CAEN lipsă | 0 (zeroul din față lipsește în sursă: `610` = `0610`) |
| Cifră de afaceri necompletată | 188.322 (20,5%) |
| Cifră de afaceri = 0 / negativă | 30.782 (3,4%) / 403 |
| Număr de salariați necompletat | 338.618 (36,9%) |
| Județ scris greșit (`1.Eroare`) | 19 |
| Sume | în lei (verificat pe Dacia, CUI 160796: CA 2025 = 29.919.900.100 lei) |

Județul Galați: 17.911 firme în județ, 13.826 cu CA > 0, 6.271 fără număr de salariați, 10.993 în municipiu.
Localitatea Galați apare în 4 forme în sursă (`Galaţi` 10.097, `Galati` 341, `GALAŢI` 311, `GALATI` 244); după
curățare (E2) toate cele 10.993 sunt `Galați`.

### 5.2 Limite care se repetă în orice folosire a cifrelor

1. **Mai multe perimetre** (activ pe județ/național, toate firmele cu bilanț, activ pe cele 8 municipii, toate firmele cu bilanț pe municipiul Galați, frontend JSON fără filtrare) — vezi §1.2; nu se amestecă.
2. **Identificarea e din 2026**: firmele închise între timp pot să nu aibă nume/județ (15,8% în 2020 → 1,1% în 2025).
   Numărul de firme din Galați în anii vechi e subestimat, iar creșterea județului ușor supraevaluată.
3. **CAEN Rev.2 + Rev.3 în 2025**: diviziunile 45, 46, 47, 95 nu se compară cu anii anteriori.
4. **Liberty Galați (CUI 1639739)** nu are bilanț în setul 2025; orice serie a județului se citește cu și fără ea.
5. **Sume nominale**: lei curenți, fără deflatare; creșterea 2020 → 2025 nu e câștig real de putere de cumpărare.
6. **Lipsuri în sursă**: 20,5% din firme nu au CA, 36,9% nu au număr de salariați; ele nu intră în calcule, deci
   „numărul de firme” din tabele nu este numărul total de firme din județ.
7. **Sediul social**, nu locul de desfășurare a activității: lanțurile naționale apar în orașul sediului.
8. **Excluși**: băncile (format separat, fără salariați), PFA, întreprinderile individuale, instituțiile publice,
   firmele cu CA ≤ 0 sau fără rezultat net; valorile aberante din sursă (prag 100 mld. lei, salariați < 30.000).
9. **Eșantioane mici**: sub 30 de firme într-o diviziune (`esantion_mic = da`), marja mediană e fragilă; topurile sunt
   tăiate la 100 de firme pe clasament.
10. **Marja agregată ≠ marja mediană**; nu le amesteca fără să spui care e care.
11. **Datele sunt descriptive**: nu susțin afirmații cauzale. „Ce lipsește în Galați” are acum un răspuns **provizoriu** din E5 (cap. 3), fără factorul forță de muncă.
12. **Scorul de oportunitate e provizoriu și relativ**: se normalizează pe municipiu (maximul orașului = 1), deci **nu se compară între orașe**; pragul D3 = 100 de firme în orașele de comparație și `incredere` depinde de volum și de `afectata_rev3`. Topul e o listă de candidați, nu o recomandare de afacere.
13. **Cifrele pe locuitor din clasamentul orașelor** folosesc sediul social și populația RPL 2021 (constantă); sunt trase de firmele foarte mari cu sediul în oraș (Bacău, Craiova) — se citesc împreună cu marja mediană și ponderea firmelor profitabile. `salariati_la_1000_locuitori` vine din bilanțuri (firmele care raportează), nu din INS; nu înlocuiește capitolul 4 (E4).
14. **Evoluția gap-ului 2020–2025** are perimetrul „toate firmele cu bilanț” (ca seria) și anii vechi sunt subestimați în toate orașele; se citește ca tendință (gap relativ), nu ca nivel absolut. În 2025 diferă puțin de `indicator_local` (doar firme active) — la 62: 64,9% vs 64,2%.

---

## 6. Întrebări pentru T (și A, unde e cazul)

Lucruri pe care nu le-am putut stabili din fișiere și pe care **nu le-am ghicit**; răspunsurile lor se consemnează
aici și în contract înainte de a schimba ceva:

1. **`nr_salariati = 0` vs lipsă.** În fișiere apare și `0` (ex. `GAS PLUS DACIA SRL`, CUI `32458040`, 2023, în
   `mf__top_profit__2020_2024__v1.csv`). `0` înseamnă „a raportat 0 salariați” sau „fără date”? Pentru frontend
   trebuie să știm: convenția noastră e câmp gol = lipsă, `0` rămâne `0`.
2. **`profit_net` când lipsește doar unul din `I18` / `I19`.** În eșantion se face `(I18 sau 0) − (I19 sau 0)`;
   este regula corectă și pentru serie/topuri, sau `profit_net` ar trebui să fie `null` dacă oricare lipsește?
3. **Firme fără denumire/județ în topuri.** `denumire`, `judet`, `localitate` rămân `null` pentru firmele fără
   identificare din 2026, sau există o sursă alternativă de nume pentru firmele închise între timp?
4. **Denumirile diviziunilor CAEN (2 cifre).** — **REZOLVAT (16.12.2026):** A a livrat `caen_nomenclator_v1.csv`
   (§2.14: Rev.2 + Rev.3, diviziuni și clase, cu `schimbare_rev2_rev3`). Numele din `sector`
   (`frontend__firme_judet_galati__2020_2025__v1.json`) sunt aceleași denumiri, în forma curățată (nomenclatorul păstrează
   greșelile de tipar din sursă), și le folosim pe etichetele din capitolele 3 și 5. Rămâne doar dacă se adaugă o
   coloană `caen_diviziune_denumire` în agregate/topuri (se poate deriva din nomenclator).
5. **`stare_sursa → stare`.** — **REZOLVAT (16.12.2026):** `stare_mapare_v1.csv` (§2.15): `INREGISTRAT`,
   `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE` → `activa`; `SUSPENDARE ACTIVITATE` → `suspendata`; `RADIERE`,
   `DIZOLVARE FARA LICHIDARE(FUZIUNE/DIVIZARE)`, `LICHIDAT` → `radiata`; `DIZOLVARE CU LICHIDARE(INCEPUT LICHIDARE)`,
   `MODIFICARE PUBLICI`, gol → `necunoscut`. Topurile păstrează `stare_sursa`; conversia se aplică la backend.
6. **`acoperire_firme` / `acoperire_ca`.** Se referă la identificare, nu la bilanțuri; le redenumim (ex.
   `acoperire_identificare_firme`) ca să nu fie confundate cu acoperirea bilanțurilor?
7. **`mf__evolutie_diviziuni` fără creșteri.** Fișierul nu are `nr_firme_doi_ani`, `crestere_ca_agregata`,
   `crestere_ca_mediana` (există doar în agregatul 2025). Le adăugăm pentru comparații pe diviziuni între ani?
8. **Perimetrul la comparații 2024 → 2025.** Topul 2025 e doar pe firme active, topurile 2020–2024 pe toate stările.
   Pentru comparații anuale folosim `mf__evolutie` (toate stările) — confirmăm că e perimetrul dorit, sau refacem
   topurile pe active pentru toți anii?
9. **Băncile.** — **REZOLVAT (16.12.2026):** T a livrat `mf__top_banci__2020_2025__v1.csv` (§2.16; 398 rânduri,
   2020–2025, profit din `I17`, CA doar din 2024). Băncile rămân **în afara** raportului E6 (format separat, fără
   salariați) — livrabil distinct, nu se amestecă cu topurile firmelor.
10. **Eșantionul backend.** `exemplu__firme_galati__2025` are `stare` brută (nu enum), nu are `stare_sursa`, `domeniu`
    și `caen_descriere`. Îl regenerăm după contractul din README §9, sau rămâne așa pentru testele backend-ului?
11. **Valorile aberante.** Pragul de 100 mld. lei și regula salariaților sunt în antetul scriptului; se salvează și
    un fișier cu firmele excluse (CUI, an, motiv), pentru trasabilitate QA?
12. **`marja_atipica`.** Firmele cu `marja_atipica = da` (ex. UNIFARM, `marja_net = 3.6441`) rămân în agregate cu
    valoarea reală și doar marcate, sau se tratează diferit la agregări? (Convenția actuală: rămân, marcate.)
13. **Pragul de eșantion mic.** Rămâne 30 de firme și în v2?
14. **Nivelul `judet_galati_fara_liberty`.** Există doar în `mf__evolutie`; îl adăugăm și în
    `mf__evolutie_diviziuni` (util pentru grafice pe diviziuni fără Liberty)?
15. **Populația RPL 2021 rămâne referința?** Toate cifrele „pe locuitor” din E5 folosesc populația rezidentă RPL 2021
    (constantă, nu anuală). O păstrăm și în v2 / pentru anii viitori, sau trecem pe estimări anuale INS?
16. **Scorul normalizat pe municipiu în API.** Backend-ul `/opportunities` va păstra normalizarea pe oraș
    (maximul orașului = 1) și va expune și scorul brut (`gap / benchmark × marjă`), ca să se poată compara diviziuni
    între orașe? Acum scorurile nu se compară între orașe.
17. **Eticheta salariaților din clasamentul orașelor.** `salariati_la_1000_locuitori` vine din bilanțuri (firmele care
    raportează), nu din INS. În interfață și în materiale se numește „salariați declarați în bilanțuri” ca să nu fie
    confundat cu forța de muncă oficială (E4)?

---

## 7. Mapare: contract Data Analysis → DB → API → frontend

Propunerile de coloane DB sunt cele din [`docs/mapare-date.md`](../../docs/mapare-date.md) (neconfirmate încă de
backend). Coloanele API sunt din `backend/app/schemas/firma.py` + [`api-contract.md`](../../backend/docs/api-contract.md);
cele din frontend, din `frontend/src/api.ts`.

| Câmp Data Analysis | DB (propunere) | API v1 (`CompanyOut` / contract) | Frontend (`src/api.ts`) |
|---|---|---|---|
| `cui` | `firme.cui` (PK) | `id` (int) + `cui` (string) | `Company.id` (număr, folosit în rută) + `Company.cui` (string) |
| `denumire` | `firme.denumire` | `name` | `Company.name` |
| `cod_caen` | `firme.cod_caen` | `caenCode` | `Company.caen` |
| `caen_diviziune` | `firme.caen_diviziune` | `caenDivision` | `Company.sector` — **decis:** denumirea diviziunii CAEN (2 cifre) |
| `caen_descriere` | `firme.caen_descriere` | — (nu e în `CompanyOut`) | — (nu se folosește pentru `sector`; nomenclatorul clasei CAEN lipsește încă) |
| `domeniu` | `firme.domeniu` | `domain` | **nu există** |
| `judet` | `firme.judet` | `county` | **nu există** |
| `localitate` | `firme.localitate` | `city` | `Company.city` |
| `an_fiscal` | `firma_financiar.an_fiscal` | `year` | `Report.year` |
| `cifra_afaceri` | `firma_financiar.cifra_afaceri` | `revenue` | `Report.revenue` |
| `profit_net` | `firma_financiar.profit_net` | `netProfit` | `Report.profit` |
| `marja_net` | `firma_financiar.marja_net` | `netMargin` (0..1) | **nu există** — interfața o recalculează |
| `nr_salariati` | `firma_financiar.nr_salariati` | `employees` | `Report.employees` |
| `profit_per_angajat` | `firma_financiar.profit_per_angajat` | `profitPerEmployee` | **nu există** |
| `stare` | `firme.stare` | `status` (implicit `"unknown"`) | **nu există** |
| `stare_sursa` | — | — | — |
| `crestere_ca` | — | — | se calculează în interfață pentru clasamentul `growth` |
| `marja_atipica` | — | — | **nu există** |

**`sector` în interfață:** decizia este ca `sector` să fie denumirea diviziunii CAEN (2 cifre), nu secțiunea mare („Construcții”, „Comerț…”). Numele sunt acum livrate în `sector` din `frontend__firme_judet_galati__2020_2025__v1.json` (Rev.3; 45 din Rev.2) și sunt folosite și pe etichetele din raportul E6; nomenclatorul CAEN (Rev.2 + Rev.3) e în `caen_nomenclator_v1.csv` (§2.14).

**Agregate:**

| Data Analysis | API v1 | Frontend | Observație |
|---|---|---|---|
| `agregat` (diviziune) | `DomainOut`: `code, name, companies_count, total_revenue, total_profit, median_margin` | `Sector`: `caen, name, count, profit, revenue, averageProfit, history` | API-ul nu are `history`; frontend-ul nu are `medianMargin`; `averageProfit` nu există în API |
| `evolutie` | `StatisticsOut`: `total_companies, total_revenue, total_profit, profitable_companies, total_domains, year` | `Statistics`: `companies, sectors, profitable, profit, revenue, history, domains, topProfit, topRevenue` | frontend cere `history` și topuri în `/statistics`; API-ul le are în alte rute |
| topuri | `CompanyTopOut`: `{rank, company}` | `Ranking` = firma plată + `value` | forme diferite |
| — | `GET /companies` → `{items, meta}` | `GET /companies` → `{items, total}` | plus parametrii: API `an/judet/min_profit/sort=-net_profit`, frontend `year/city/minProfit/sort=profit:desc`; prefix `/api/v1` vs `/api` |
| — | `GET /companies/{cui}`, `/companies/compare?cui=a,b` | `/companies/:id`, `/companies/compare?ids=a,b` | `id` = CUI în API azi |
| — | nu există `/options` | `GET /options` → ani, localități, domenii | de adăugat în API sau derivat în frontend |
| — | `GET /opportunities` (prevăzut pentru „Ce lipsește în Galați”) | **pagina lipsește** | datele E5 sunt livrate (`indicator_local__2025__v1`, `clasament_orase__2025__v1`); ruta și pagina lipsesc încă; scorul e normalizat pe municipiu |

**E5 — indicator local și clasamentul orașelor (livrate 16.12.2026):**

| Data Analysis | API v1 | Frontend | Observație |
|---|---|---|---|
| `indicator_local` (`cod_caen`, `nr_firme`, `firme_la_1000_locuitori`, `benchmark`, `gap`, `scor_oportunitate`, `incredere`, `marja_mediana`, `firme_orase_comparatie`, `in_clasament`) | `GET /opportunities` (prevăzut, neimplementat) | pagina „Ce lipsește în Galați" (lipsește) | de stabilit forma răspunsului; `domain` se derivă în backend din `cod_caen` (sau din `sector`); scor normalizat pe oraș |
| `indicator_local__stabilitate__2025__v1` | — | — | se poate expune ca indicator de încredere/„stabil" |
| `indicator_local__evolutie__2020_2025__v1` | — | grafic de evoluție (opțional) | gap relativ 2020–2025, doar municipiul Galați |
| `clasament_orase__2025__v1` | nu există rută | nu există pagină | candidat pentru pagina de comparație între orașe |
| `recensamant__populatie_municipii__2021__v1` | — | — | sursa populației pentru toate cifrele pe locuitor |
| `frontend__firme_judet_galati__2020_2025__v1.json` | — | `CompanyDetail` + `reports` | livrat direct pentru frontend: 21.400 firme, adresă completă, `sector` = denumirea diviziunii |

**Livrabile E2/E3 noi (16.12.2026) care ne privesc:** `stare_mapare_v1.csv` (maparea `stare_sursa → stare`, §2.15) —
de aplicat în backend la încărcare; `caen_nomenclator_v1.csv` (§2.14) — sursa denumirilor de diviziuni (Rev.2 + Rev.3);
`mf__top_banci__2020_2025__v1.csv` (§2.16) — bănci, în afara `CompanyOut`/raportului E6; `siruta__nepotriviri_localitati__2025__v1.csv`
(§2.17) — liste de verificat, fără corecții aplicate; `validare__etl_backend__2025__v2.csv/.json` (§2.18) — validarea
curentă (0 diferențe la cifre).

**Decizii deschise care ne privesc:**

| Decizie | Ce știm din date | Status |
|---|---|---|
| **D1** — RON sau mii RON | **RON, lei întregi** (verificat pe Dacia, CUI 160796: CA 2025 = 29.919.900.100 lei; ARCADA 2025: CA 1.666.252.241 lei) | confirmat de date; așteptăm confirmarea formală a backend-ului |
| **D2** — definiția „firmă profitabilă” | în fișiere: `profit_net > 0`; nu există definiție oficială pentru topuri | deschisă (M3 + data-analysis) |
| **D3** — prag minim de volum pentru „domeniu oportun” | pragul **100 de firme** în cele 7 orașe de comparație (specificația E5, 16.12.2026) | stabilit în E5; de aplicat de backend la `/opportunities` |
| **D4** — avem `address`? | nu: sursele dau doar județ și localitate | `address: null` în v1 |
| **D6** — ce versiune CAEN stocăm | 2020–2024: Rev.2; 2025: amestec Rev.2 + Rev.3 | deschisă; de aceea comparăm pe diviziune și marcăm 45/46/47/95 |

---

## 8. Verificări recomandate pentru QA

Cinci firme din topul județului Galați, de verificat manual în sursa primară (pe site-ul Ministerului Finanțelor /
data.gov.ro, bilanțurile 2025; fișierul `web_bl_bs_sl_an2025.txt`, coloanele `I13` = cifra de afaceri, `I18` = profit
net, `I19` = pierdere netă, `I20` = salariați):

| Firmă | CUI | CA (lei) | Rezultat net (I18 − I19) | Salariați | Marjă netă |
|---|---:|---:|---:|---:|---:|
| ARCADA COMPANY SA | 5437520 | 1.666.252.241 | 516.350.371 | 976 | 30,99% |
| NEXT ENERGY PARTNERS SRL | 29156777 | 436.436.002 | 53.375.343 | 14 | 12,23% |
| ARABESQUE SRL | 5340801 | 2.540.223.041 | 40.467.810 | 2.177 | 1,59% |
| SANTIERUL NAVAL DAMEN GALATI SA | 1651643 | 422.018.925 | 40.463.930 | 1.346 | 9,59% |
| CHORUS RESEARCH ENGINEERING DISTRIBUTION S.R.L. | 13808750 | 841.625.759 | 37.401.954 | 411 | 4,44% |

Checklist:
- [ ] `marja_net` = `profit_net / cifra_afaceri`, 4 zecimale, fracție; `null` când CA ≤ 0.
- [ ] topul e ordonat descrescător după `profit_net`, iar la egalitate după `cui`.
- [ ] suma `nr_firme` pe diviziuni = totalul nivelului; la fel pentru `profit_net` și `cifra_afaceri`.
- [ ] nicio valoare lipsă nu e `0`; câmpurile goale sunt goale în CSV și `null` în JSON.
- [ ] `esantion_mic = da` exact când `nr_firme < 30`; `afectata_rev3 = da` doar la 45/46/47/95.
- [ ] eșantionul are 30 de rânduri și respectă selecția (22 + 4 + 4).
- [ ] amprentele SHA-256 din `raport/cifre-cheie.json` corespund fișierelor din `date/output/`.
- [ ] cifrele din raportul E6 se potrivesc cu `raport/cifre-cheie.json` (`python scripts/verifica_raport.py`).
- [ ] nicio firmă fără nume nu apare în materiale publice fără mențiunea „firmă neidentificată”.
- [ ] nu se publică nume de persoane fizice (7 plătitori marcați PF în setul 2025).
- [ ] `indicator_local__2025__v1.csv`: 704 rânduri (8 × 88); `in_clasament = da` doar când `firme_orase_comparatie >= 100`,
      `benchmark > 0` și `marja_mediana` există; `scor_oportunitate` ∈ [0,1] și maximul fiecărui municipiu = 1.
- [ ] top 10 după scor la Galați: 62, 70, 69, 73, 59, 86, 72, 58, 71, 68; stabile în toate cele 5 variante: 70, 69, 73, 86, 68.
- [ ] `clasament_orase__2025__v1.csv`: 8 rânduri; locurile pe fiecare criteriu 1–8; `rang_mediu` = media celor 7 locuri;
      `loc_final` ordonat 1–8 (Cluj-Napoca 1, Galați 7 cu rang mediu 6,29, Brăila 8).
- [ ] `recensamant__populatie_municipii__2021__v1.csv`: 8 municipii; Galați 217.851 (RPL 2021, Tabel 1.22).
- [ ] `indicator_local__evolutie__2020_2025__v1.csv`: 516 rânduri (6 ani × 86 diviziuni); `comparabil = nu` doar pentru
      45, 46, 47, 95 în 2025; 2025 la 62: gap relativ 64,9% (evoluție) vs 64,2% (indicator_local, doar active).
- [ ] `frontend__firme_judet_galati__2020_2025__v1.json`: 21.400 firme, 95.726 bilanțuri, 144 fără adresă, 169 localități;
      `id` = CUI; `sector` = denumirea diviziunii (2 cifre); `reports[].employees` poate fi `null`.
- [ ] `caen_nomenclator_v1.csv`: 1.441 rânduri = Rev.2 88 div. + 615 clase + Rev.3 87 div. + 651 clase; 45 există doar
      în Rev.2; `schimbare_rev2_rev3` e identică pe ambele rânduri ale aceluiași cod.
- [ ] `stare_mapare_v1.csv`: 11 rânduri; fiecare `stare` ∈ {`activa`, `suspendata`, `radiata`, `necunoscut`}.
- [ ] `mf__top_banci__2020_2025__v1.csv`: 398 rânduri (2020–2025, toate băncile); 2021 nu conține BRD (CUI 361579);
      `cifra_afaceri`/`marja_net` goale înainte de 2024.
- [ ] `siruta__nepotriviri_localitati__2025__v1.csv`: 282 rânduri (scriere 239, grafie_veche 33, lipsa 10); Galați 2;
      necorectat (nu se schimbă localitățile în seturile derivate pe baza lui).
- [ ] `siruta__nepotriviri_localitati__2020_2025__v2.csv`: 1.326 rânduri; coloanele `corectura_sigura` și
      `localitate_corectata`; `corectura_sigura = da` doar când se adaugă diacritice/cratimă/spațiu, fără a schimba
      un diacritic existent; `localitate_corectata` e gol când `corectura_sigura = nu`.
- [ ] `validare__etl_backend__2025__v2.csv/.json`: 918.334 firme; 3.120 diferențe = 3.101 localități + 19 județe;
      financiare/CAEN/marjă/denumiri 0 diferențe; top 50 identic; 126 stări rare `necunoscut`.

---

## 9. Glosar

| Termen | Sens |
|---|---|
| **perimetru activ** | firmele cu stare activă (INREGISTRAT / TRANSFER(SOSIRE) / RELUARE ACTIVITATE), CA > 0 și rezultat net; baza topurilor și agregatului 2025 |
| **perimetru toate firmele cu bilanț** | orice firmă cu CA > 0 și rezultat net, indiferent de stare; baza seriei 2020–2025 |
| **diviziune CAEN** | primele 2 cifre ale codului CAEN (ex. 46 = comerț cu ridicata) — nivelul la care comparăm între ani |
| **domeniu** | secțiunea CAEN A–U (ex. „Comerț cu ridicata și cu amănuntul”); mai multe diviziuni pot avea același domeniu |
| **marjă agregată** | profit net total / cifră de afaceri totală a grupului |
| **marjă mediană** | mediana marjelor individuale ale firmelor din grup |
| **eșantion mic** | sub 30 de firme într-o diviziune; marja mediană e fragilă |
| **afectată Rev.3** | diviziune ale cărei bilanțuri 2025 amestecă CAEN Rev.2 și Rev.3 (45, 46, 47, 95) |
| **CAEN Rev.2 / Rev.3** | cele două versiuni ale clasificării activităților economice; 2025 le amestecă |
| **RON** | leu românesc; sumele din fișiere sunt în lei întregi, valori nominale |
| **benchmark** | densitatea de referință: media firmelor la 1.000 de locuitori din celelalte 7 orașe (varianta mediană: mediana lor) |
| **gap** | `benchmark − densitatea Galațiului`, în firme / 1.000 locuitori |
| **gap relativ** | `gap / benchmark`, fracție; 0,649 = 64,9% sub benchmark |
| **scor de oportunitate** | indiciu provizoriu 0–1: gap normalizat × marja mediană națională a diviziunii, normalizat pe municipiu (max = 1); fără forța de muncă (E4) |
| **D3** | pragul de volum pentru ca un domeniu să intre în clasamentul de oportunitate: 100 de firme în cele 7 orașe de comparație |
| **RPL 2021** | Recensământul Populației și Locuințelor 2021; populația rezidentă la 1 decembrie 2021, folosită la cifrele „pe locuitor” |
| **diversitate (Shannon)** | indicele Shannon pe diviziuni CAEN, împărțit la ln(numărul de diviziuni) din oraș; 0–1 |
| **rang mediu** | media celor 7 locuri ale unui oraș în clasamentul multi-criteriu (pondere egală); baza `loc_final` |
| **variantele topului (5)** | baza (media celor 7 orașe), mediana, fără Cluj-Napoca, doar orașe similare, gap absolut |
| **nomenclator CAEN** | `caen_nomenclator_v1.csv`: codurile și denumirile Rev.2 + Rev.3 (diviziuni 2 cifre, clase 4 cifre), cu `schimbare_rev2_rev3` |
| **stare (vocabular)** | `activa` / `suspendata` / `radiata` / `necunoscut`, obținut din `stare_sursa` prin `stare_mapare_v1.csv` |
| **validare v2** | a doua rundă de comparare ETL backend vs set derivat 2025: 0 diferențe la cifre, 3.101 localități + 19 județe de scriere |

---

## 10. Istoric

| Versiune | Data | Ce s-a schimbat |
|---|---|---|
| 1.3 | 16.12.2026 | Integrare livrabile E2/E3 (16.12.2026): `caen_nomenclator_v1.csv`, `stare_mapare_v1.csv`, `mf__top_banci__2020_2025__v1.csv`, `siruta__nepotriviri_localitati__2025__v1.csv` și `...__2020_2025__v2.csv`, `validare__etl_backend__2025__v2.csv/.json` (§2.14–§2.18, inventar); întrebările 4, 5 și 9 marcate rezolvate; corespondența `stare_sursa → stare`; note E2/E3 în §7; checklist QA extins; glosar. |
| 1.2 | 16.12.2026 | Integrare E5 (16.12.2026): fișierele `indicator_local` (2025, stabilitate, evoluție 2020–2025), `clasament_orase`, `recensamant` și `frontend__firme...json`, cu tabele pe coloane (§2.8–§2.13), secțiunea 3 rescrisă (livrat), formule E5 (§4), limite (§5.2), întrebări 15–17 (§6), mapare E5 și D3 (§7), checklist QA extins (§8), glosar (§9). |
| 1.1 | 16.12.2026 | Tabele de coloane pe fiecare CSV (nume, tip, unitate, explicație, exemplu), lista de întrebări pentru T (§6), exemple reale și distribuția diferențelor ETL. |
| 1.0 | 16.12.2026 | Prima versiune: blocurile `firma` și `indicator_local`, fișierele din `date/output/`, formule, limite, mapare DB/API/frontend, checklist QA. |
