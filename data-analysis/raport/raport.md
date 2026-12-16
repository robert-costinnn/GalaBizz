# Raport GalaBizz — firmele profitabile din România și profilul economic al județului Galați

> **Echipa Data Analysis** · livrabil **E6** (rol R — Raportare & interfață externă) · versiunea **0.3** · 16.12.2026
>
> **Ce acoperă versiunea asta.** Finanțele firmelor din bilanțurile Ministerului Finanțelor (data.gov.ro) pentru 2025 și
> seria 2020–2025 (E1–E3), plus indicatorii locali și clasamentul orașelor din **E5** (livrate 16.12.2026:
> `indicator_local__2025__v1.csv` + `.json`, `indicator_local__stabilitate__2025__v1.csv`,
> `indicator_local__evolutie__2020_2025__v1.csv`, `clasament_orase__2025__v1.csv` + `.json`,
> `recensamant__populatie_municipii__2021__v1.csv`). Capitolele 1–3 și 5–6 sunt complete. Capitolul 4 (forța de muncă)
> rămâne **de completat** — depinde de E4 și **nu conține cifre**.
>
> **Trasabilitate.** Toate cifrele se regenerează din `date/output/` cu `scripts/genereaza_grafice.py`; valorile brute
> sunt în [`cifre-cheie.json`](cifre-cheie.json), cu amprenta SHA-256 a fiecărui fișier sursă. Definițiile câmpurilor sunt
> în [`../documentatie/dictionar-date.md`](../documentatie/dictionar-date.md). Verificarea automată a raportului:
> `scripts/verifica_raport.py`. Mesajele de predare către frontend și QA: [`mesaje/`](mesaje/).

**Cum se citește.** „mld. lei” = miliarde de lei, „mln. lei” = milioane de lei; sumele sunt în **lei curenți** (nu sunt
ajustate cu inflația). În capitolele 1–2 și 6, „Galați” înseamnă **județul Galați**, dacă nu se scrie „municipiul Galați”;
în capitolele 3 și 5, unde comparația e între orașe, cifrele sunt pentru **municipiul Galați** (scris explicit).
Cifrele 2025 din capitolele 1–2 folosesc perimetrul **firmelor active** cu cifră de afaceri > 0 și rezultat net raportat,
dacă nu se scrie altfel; seria 2020–2025 folosește toate firmele cu bilanț (indiferent de stare). Diferența dintre
perimetre este explicată în §6.1 și cifrele nu se amestecă între ele.

---

## Rezumat executiv

Zece concluzii cu cifre, gata de folosit în materialele de marketing și în prezentare; fiecare trimite la tabelul sau
figura care o susține.

1. **România 2025: 698.822 de firme, 2.720,6 mld. lei cifră de afaceri, 170,9 mld. lei profit net.** Marja netă agregată
   este 6,3%, marja mediană 7,9%, iar 71,8% dintre firme au avut profit. *(Tabelul 1, Figura 1)*
2. **Profitul agregat scade de la vârful din 2022: 208,2 mld. lei (marjă 8,4%) → 187,1 (2023) → 177,5 (2024) → 170,9 mld.
   lei (2025).** Față de 2024, cifra de afaceri scade cu 1,1%, profitul cu 3,7%, iar numărul de firme cu bilanț din set
   cu 4,5%; marja mediană s-a comprimat de la 14,8% în 2022 la 7,9% în 2025. În cinci ani, cifra de afaceri nominală a
   urcat cu 62,3% și profitul cu 65,1% (sumele nu sunt deflatate). *(Tabelul 1, Figura 1)*
3. **Profitul național e concentrat:** primele 10 firme însumează 19,0 mld. lei, adică 11,1% din profitul net. Poziția 8,
   COMPANIA NATIONALA UNIFARM SA, are marjă de 364,4% (profit peste cifra de afaceri, tipic veniturilor din dividende)
   și este marcată `marja_atipica`, nu exclusă. *(Tabelul 4, Figura 3)*
4. **Comerțul domină profitul național, dar cu marje mici:** diviziunile 46 + 47 (comerț cu ridicata și cu amănuntul) fac
   39,6 mld. lei profit, 23,1% din total, cu marjă agregată 4,5%, respectiv 3,2%. Construcțiile (41 + 43) adaugă 18,9 mld.
   lei (11,0%), cu marje agregate de 10,8% și 12,1%. *(Tabelul 5, Figura 2)*
5. **Județul Galați 2025 (firme active): 13.755 de firme, 34,52 mld. lei cifră de afaceri, 2,49 mld. lei profit net.**
   Județul are 1,99% din firmele țării, 1,28% din cifra de afaceri și 1,46% din profit, cu marjă agregată 7,2% față de
   6,3% la nivel național. *(Tabelul 8)*
6. **Județul Galați, fără Liberty: profitul net a urcat de la 1,51 mld. lei (2020) la 2,49 mld. lei (2025), +64,6%, dar
   rămâne sub vârful din 2022 (2,85 mld. lei).** Cifra de afaceri a județului a crescut cu 30,2% în cinci ani, față de
   62,3% național; fără Liberty (CUI 1639739 — 26,5% din cifra de afaceri a județului în 2021 și fără bilanț în setul
   2025), creșterea este 57,9%. *(Tabelul 2, Figurile 4–5)*
7. **Construcțiile sunt motorul de profit al județului Galați, dar depind de o singură firmă:** diviziunile 41 + 42 + 43
   fac 38,0% din profitul județului cu 11,2% din firme; ARCADA COMPANY SA (516,4 mln. lei) singură are 20,7% din profitul
   județului, iar 84,0% din profitul diviziunii 42 vine de la ea. Fără ARCADA, construcțiile rămân cu 17,2%.
   *(Tabelul 6, Tabelul 3, Figura 7)*
8. **Comerțul cu ridicata (46) aduce 31,0% din cifra de afaceri a județului cu 6,4% din firme, dar doar 14,6% din profit**,
   cu marjă agregată de 3,4%. Cea mai mare cifră de afaceri din topul județean o are ARABESQUE SRL (2,54 mld. lei, 2.177
   salariați), cu marjă de doar 1,6%. *(Tabelul 6, Tabelul 3)*
9. **Ce lipsește în municipiul Galați, 2025:** cel mai mare scor de oportunitate provizoriu (fără forța de muncă) e la
   **62 — Activități de programare și consultanță IT (1,00)**, urmat de 70 (0,43), 69 (0,39), 73 (0,35), 86 (0,32) și
   68 (0,29); 47 din cele 54 de diviziuni clasate au gap pozitiv față de benchmark. **Cinci diviziuni rezistă în toate
   cele 5 variante de benchmark (70, 69, 73, 86, 68)**; 62 e locul 1 la bază, dar cade pe locul 16 când se compară doar cu
   orașe similare. Gap-ul relativ pe aceste diviziuni s-a menținut între 36,6% și 67,2% în 2020–2025.
   *(Tabelele 9–11, Figurile 10–11)*
10. **Clasamentul orașelor 2025: Cluj-Napoca locul 1, Galați locul 7 din 8** (rang mediu 6,29), deasupra Brăilei. Galați
    are 39,05 firme/1.000 loc. (locul 7), 119.882 lei cifră de afaceri/locuitor (7), marjă mediană 6,9% (7) și 222,5
    salariați declarați/1.000 loc. (7); singurul criteriu unde iese în evidență e diversitatea domeniilor (0,78, locul 4).
    Cluj-Napoca are 90,94 firme/1.000 loc. și 323.595 lei CA/locuitor. *(Tabelul 12, Figura 12)*

---

## 1. Cele mai profitabile firme din România

### 1.1 Cifra de afaceri, profitul net și marja, 2020–2025

![Figura 1 — România: cifra de afaceri, profitul net și marja, 2020–2025](grafice/fig01_evolutie_national_2020_2025.png)

**Figura 1.** România, 2020–2025: cifra de afaceri totală și profitul net total (mld. lei, bare; 2025 hașurat — an cu CAEN
Rev.2 + Rev.3) și marja netă agregată vs mediană. Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 ·
`date/output/mf__evolutie__2020_2025__v1.csv` (nivel `national`).

<!-- tabel:01_evolutie_national -->
| An | Firme | Profitabile | CA (mld. lei) | Profit net (mld. lei) | Marjă agregată | Marjă mediană | Salariați |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 610.884 | 73,0% | 1.675,9 | 103,6 | 6,2% | 11,2% | 4.071.274 |
| 2021 | 599.202 | 76,6% | 1.887,6 | 146,4 | 7,8% | 14,0% | 3.793.617 |
| 2022 | 663.736 | 77,5% | 2.478,7 | 208,2 | 8,4% | 14,8% | 4.087.201 |
| 2023 | 719.633 | 73,0% | 2.653,2 | 187,1 | 7,0% | 10,1% | 4.260.996 |
| 2024 | 731.716 | 70,2% | 2.752,0 | 177,5 | 6,5% | 7,5% | 4.234.884 |
| 2025 | 698.822 | 71,8% | 2.720,6 | 170,9 | 6,3% | 7,9% | 3.900.684 |
<!-- /tabel -->

Cele 698.822 de firme cu bilanț din 2025 au realizat o cifră de afaceri de 2.720,6 mld. lei și un profit net de 170,9 mld.
lei. Față de 2024, cifra de afaceri scade cu 1,1%, profitul cu 3,7%, iar numărul de firme din set cu 4,5% (731.716 →
698.822); datele de față nu arată cauza scăderii numărului de firme (ieșiri din piață sau bilanțuri nedepuse), deci nu o
interpretăm. Profitul agregat scade al treilea an la rând după vârful din 2022 (208,2 mld. lei, marjă 8,4%), iar marja
mediană a firmelor a coborât de la 14,8% (2022) la 7,9% (2025): scăderea e vizibilă mai ales la firma obișnuită, nu doar
în totaluri.

În cinci ani, cifra de afaceri nominală a crescut cu 62,3%, iar profitul cu 65,1% (2020 → 2025). Sumele sunt în lei curenți
și nu sunt deflatate; pentru comparații reale în timp ar trebui eliminat efectul inflației, ceea ce datele de față nu
permit.

### 1.2 Diviziunile CAEN care fac profitul

![Figura 2 — România 2025: cele mai profitabile 12 diviziuni CAEN](grafice/fig02_top_diviziuni_profit_national_2025.png)

**Figura 2.** România, 2025: top 12 diviziuni CAEN după profit net total (mld. lei), cu numărul de firme și marja
agregată. † = diviziune afectată de trecerea CAEN Rev.2 → Rev.3; \* = sub 30 de firme (eșantion mic). Sursa: Ministerul
Finanțelor (data.gov.ro), bilanțuri 2025 · `date/output/mf__agregat_diviziuni__2025__v1.csv` (nivel `national`).

<!-- tabel:05_top_diviziuni_national -->
| Cod | Domeniu | Firme | CA (mld. lei) | Profit net (mld. lei) | Marjă agregată | Marjă mediană | Profitabile | Note |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 46 | Comerț cu ridicata și cu amănuntul | 47.291 | 564,6 | 25,20 | 4,5% | 4,6% | 73,8% | CAEN Rev.3 (†) |
| 47 | Comerț cu ridicata și cu amănuntul | 98.876 | 444,4 | 14,36 | 3,2% | 2,7% | 64,6% | CAEN Rev.3 (†) |
| 41 | Construcții | 36.033 | 107,4 | 11,64 | 10,8% | 10,2% | 72,3% | — |
| 62 | Informații și comunicații | 30.133 | 70,0 | 9,85 | 14,1% | 54,2% | 88,2% | — |
| 35 | Producția și furnizarea de energie | 1.573 | 108,8 | 7,23 | 6,7% | 10,0% | 69,3% | — |
| 43 | Construcții | 31.684 | 59,6 | 7,22 | 12,1% | 10,8% | 74,8% | — |
| 68 | Tranzacții imobiliare | 26.169 | 40,3 | 6,80 | 16,9% | 20,1% | 72,2% | — |
| 06 | Industria extractivă | 17 | 39,4 | 6,47 | 16,4% | 5,2% | 52,9% | eșantion mic (*) |
| 42 | Construcții | 4.126 | 65,9 | 5,74 | 8,7% | 10,8% | 77,8% | — |
| 71 | Activități profesionale, științifice și tehnice | 24.214 | 32,5 | 5,49 | 16,9% | 24,2% | 80,5% | — |
| 86 | Sănătate și asistență socială | 29.262 | 36,7 | 5,33 | 14,5% | 23,4% | 82,5% | — |
| 49 | Transport și depozitare | 55.259 | 104,2 | 4,51 | 4,3% | 3,2% | 64,2% | — |
<!-- /tabel -->

Comerțul (46 + 47) rămâne cel mai mare contributor la profitul național — 39,6 mld. lei, 23,1% din total — dar cu marje
agregate mici (4,5% și 3,2%) și cu multe firme pe pierdere (64,6% profitabile la 47). La polul opus, 62 Informații și
comunicații are marjă agregată 14,1%, dar marjă mediană 54,2%: firma mediană din IT e mult mai profitabilă decât
sugerează agregatul, pe care îl trag în jos câteva firme mari cu marjă mică. Diviziunea 06 Industria extractivă are doar
17 firme, dar 6,47 mld. lei profit (3,8% din profitul național): agregatul e dominat de câțiva jucători mari, iar marja
mediană (5,2%) arată cu totul altă realitate — de aceea o marcăm cu \* și nu o folosim pentru concluzii despre „firma
tipică”. Diviziunile 46 și 47 sunt marcate †: în 2025 bilanțurile amestecă Rev.2 și Rev.3, deci sumele se citesc pentru
2025, dar nu se compară cu 2024 pe aceste diviziuni.

### 1.3 Topul național al firmelor

![Figura 3 — Top 10 firme din România după profit net, 2025](grafice/fig03_top10_firme_national_2025.png)

**Figura 3.** Top 10 firme din România după profit net, 2025 (mld. lei); textul dă cifra de afaceri și marja netă; bara
hașurată = marjă peste 100%. Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 ·
`date/output/mf__top_profit__2025__v1.csv` (clasament `national`).

<!-- tabel:04_top10_national -->
| Loc | Firma | Județ | CA (mld. lei) | Profit net (mld. lei) | Marjă netă | Salariați | Marjă atipică |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | SOCIETATEA DE PRODUCERE A ENERGIEI ELECTRICE IN HIDROCENTRALE " HIDROELECTRICA" S.A. | București | 9,8 | 3,3 | 34,2% | 3.554 | nu |
| 2 | SOCIETATEA NATIONALA DE GAZE NATURALE " ROMGAZ " SA | Sibiu | 7,6 | 3,1 | 41,4% | 5.227 | nu |
| 3 | OMV PETROM SA | București | 30,8 | 3,1 | 10,0% | 6.701 | nu |
| 4 | SOCIETATEA NATIONALA "NUCLEARELECTRICA" SA | București | 5,6 | 2,4 | 42,6% | 2.377 | nu |
| 5 | DEDEMAN SRL | Bacău | 13,2 | 1,6 | 12,4% | 12.702 | nu |
| 6 | J.T. INTERNATIONAL (ROMANIA) SRL | București | 3,0 | 1,4 | 44,7% | 893 | nu |
| 7 | LIDL DISCOUNT SRL | București | 26,7 | 1,3 | 5,0% | 12.588 | nu |
| 8 | COMPANIA NATIONALA UNIFARM SA | București | 0,3 | 1,0 | 364,4% | 68 | da |
| 9 | DIGI ROMANIA S.A. | București | 6,0 | 0,9 | 14,6% | 9.680 | nu |
| 10 | DISTRIBUȚIE ENERGIE ELECTRICĂ ROMANIA S.A. | Cluj | 4,3 | 0,8 | 18,8% | 6.270 | nu |
<!-- /tabel -->

Primele zece firme însumează 19,0 mld. lei profit net, adică 11,1% din profitul net al tuturor firmelor din set. OMV
PETROM SA are cea mai mare cifră de afaceri (30,8 mld. lei), dar cu o marjă de 10,0% care o plasează abia pe locul 3 după
profit; primele două poziții sunt ocupate de firme din energie, cu marje de 34,2% și 41,4%. Poziția 8, COMPANIA NATIONALA
UNIFARM SA, are 1,0 mld. lei profit la o cifră de afaceri de 0,3 mld. lei (marjă 364,4%): profitul depășește cifra de
afaceri, tipic veniturilor din dividende; firma e marcată și păstrată în clasament, nu exclusă.

---

## 2. Firmele din Galați

Toate cifrele din acest capitol se referă la **județul Galați**, nu doar la municipiu, dacă nu se scrie altfel.

### 2.1 Profitul net, cifra de afaceri și marja, 2020–2025

![Figura 4 — Profitul net al județului Galați, fără Liberty, 2020–2025](grafice/fig04_profit_galati_2020_2025.png)

**Figura 4.** Județul Galați, 2020–2025: profit net total, fără Liberty (mld. lei); bară bleumarin = vârful seriei (2022).
Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 · `date/output/mf__evolutie__2020_2025__v1.csv` (nivel
`judet_galati_fara_liberty`).

![Figura 5 — Galați față de România, 2020–2025](grafice/fig05_galati_vs_national_2020_2025.png)

**Figura 5.** Galați vs România, 2020–2025: indicele cifrei de afaceri (2020 = 100) și marja netă agregată, cu și fără
Liberty (CUI 1639739). Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 ·
`date/output/mf__evolutie__2020_2025__v1.csv` (nivelurile `national`, `judet_galati`, `judet_galati_fara_liberty`).

<!-- tabel:02_evolutie_galati -->
| An | Firme | Profitabile | CA (mld. lei) | Profit net (mld. lei) | Marjă agregată | Marjă mediană | Profit net fără Liberty (mld. lei) | Marjă agregată fără Liberty |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 10.997 | 73,1% | 26,52 | 1,46 | 5,5% | 9,8% | 1,51 | 6,9% |
| 2021 | 11.235 | 78,1% | 35,36 | 3,67 | 10,4% | 12,7% | 2,31 | 8,9% |
| 2022 | 12.336 | 78,0% | 39,85 | 2,03 | 5,1% | 12,3% | 2,85 | 8,9% |
| 2023 | 13.563 | 73,1% | 35,67 | 0,15 | 0,4% | 8,0% | 2,40 | 7,5% |
| 2024 | 14.052 | 70,3% | 36,63 | 0,63 | 1,7% | 6,2% | 2,25 | 6,5% |
| 2025 | 13.826 | 71,6% | 34,53 | 2,49 | 7,2% | 6,4% | 2,49 | 7,2% |
<!-- /tabel -->

În 2025, județul Galați are o cifră de afaceri de 34,53 mld. lei și un profit net de 2,49 mld. lei, cu 5,7% mai puțin la
cifra de afaceri decât în 2024 (36,63 mld. lei). Fără Liberty (CUI 1639739), profitul net al județului a urcat de la
1,51 mld. lei în 2020 la 2,49 mld. lei în 2025 (+64,6%), dar rămâne sub vârful din 2022 (2,85 mld. lei) — figura 4.
Liberty nu are bilanț depus pe 2025, deci seriile comparabile între ani sunt cele fără Liberty (tabelul 2).

Față de 2020, creșterea nominală a cifrei de afaceri este 30,2%, mult sub cea națională (62,3%). Diferența se vede în date
la Liberty: în 2021 avea 9,37 mld. lei cifră de afaceri, adică 26,5% din cifra de afaceri a întregului județ, iar ponderea
ei a scăzut la 5,8% în 2024; în setul 2025 nu are bilanț. Fără Liberty, cifra de afaceri a județului crește cu 57,9% între
2020 și 2025 — aproape de ritmul național — și este practic staționară în 2025 față de 2024 (+0,1%) (figura 5).

Profitul județului este și el distorsionat de Liberty: în 2023, cu Liberty, profitul net al județului a fost de 0,15 mld.
lei (marjă 0,4%); fără ea, 2,40 mld. lei (marjă 7,5%). În 2024: 0,63 mld. lei cu Liberty vs 2,25 mld. lei fără. În 2025,
când Liberty nu mai are bilanț, profitul de 2,49 mld. lei este cu 295% mai mare decât în 2024 — dar creșterea comparabilă,
fără Liberty în ambii ani, este de +11,0% (2,25 → 2,49 mld. lei). Marja mediană a județului urmează trendul național:
9,8% în 2020, vârf de 12,7% în 2021, apoi 6,4% în 2025.

*Precauție:* numele, județul și starea sunt cele din identificarea 2026. Firmele închise între timp fără identificare
intră în totalul național, dar nu pot fi numărate la Galați; acoperirea identificării a crescut de la 89,1% (2020) la
99,5% (2025), deci creșterea județului în anii vechi este ușor supraevaluată, iar nivelurile vechi sunt ușor subevaluate.

### 2.2 Top 10 firme din județul Galați, 2025

![Figura 6 — Top 10 firme din județul Galați după profit net, 2025](grafice/fig06_top10_firme_galati_2025.png)

**Figura 6.** Top 10 firme din județul Galați după profit net, 2025 (mln. lei): toate cele 10 firme (stânga) și locurile
2–10 fără ARCADA, în aceeași unitate (dreapta), ca să se vadă bine și celelalte firme; textul dă marja netă. Sursa:
Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · `date/output/mf__top_profit__2025__v1.csv` (clasament
`judet_galati`).

<!-- tabel:03_top10_galati -->
| Loc | Firma | CUI | CAEN | CA (mln lei) | Profit net (mln lei) | Marjă netă | Salariați | Creștere CA 2024→2025 |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| 1 | ARCADA COMPANY SA | 5437520 | 4213 | 1.666,3 | 516,4 | 31,0% | 976 | 18,5% |
| 2 | NEXT ENERGY PARTNERS SRL | 29156777 | 3515 | 436,4 | 53,4 | 12,2% | 14 | -20,0% |
| 3 | ARABESQUE SRL | 5340801 | 4683 | 2.540,2 | 40,5 | 1,6% | 2.177 | -1,3% |
| 4 | SANTIERUL NAVAL DAMEN GALATI SA | 1651643 | 3011 | 422,0 | 40,5 | 9,6% | 1.346 | -58,2% |
| 5 | CHORUS RESEARCH ENGINEERING DISTRIBUTION S.R.L. | 13808750 | 4664 | 841,6 | 37,4 | 4,4% | 411 | 35,6% |
| 6 | BENZENPEC IMPORT EXPORT SRL | 12541328 | 4639 | 164,8 | 28,3 | 17,2% | 16 | 25,9% |
| 7 | DMT MARINE EQUIPMENT SOCIETATE PE ACȚIUNI | 14362477 | 2822 | 279,4 | 26,4 | 9,4% | 345 | 23,0% |
| 8 | SOCUB SRL | 18299488 | 3109 | 59,5 | 24,4 | 41,1% | 44 | -24,7% |
| 9 | MAIRON GALATI SA | 6581999 | 4682 | 873,8 | 23,6 | 2,7% | 390 | 8,6% |
| 10 | VALRO TRADE SRL | 15668262 | 4682 | 121,1 | 22,7 | 18,7% | 27 | 26,9% |
<!-- /tabel -->

Topul este dominat de o singură firmă: ARCADA COMPANY SA (CUI 5437520, CAEN 4213) are 516,4 mln. lei profit net, 20,7%
din profitul județului, cu o cifră de afaceri de 1,67 mld. lei, 976 de salariați și o creștere a cifrei de afaceri de
18,5% față de 2024. ARCADA depășește restul locurilor 2–10 la un loc (297,1 mln. lei); de aceea figura 6 are un panou
mărit fără ea. Urmează NEXT ENERGY PARTNERS SRL (53,4 mln. lei, doar 14 salariați — 3,8 mln. lei profit pe angajat) și
ARABESQUE SRL (40,5 mln. lei, marjă 1,6%), cea mai mare cifră de afaceri din top (2,54 mld. lei, 2.177 de salariați).
Primele zece firme însumează 813,5 mln. lei, adică 32,6% din profitul județului. Trei dintre ele au sediul în afara
municipiului Galați: DMT Marine Equipment (Costi), SOCUB (Hanu Conachi) și VALRO TRADE (Liești). SANTIERUL NAVAL DAMEN
GALATI SA, locul 4, are o cifră de afaceri cu 58,2% mai mică decât în 2024, dar rămâne pe profit (40,5 mln. lei).

### 2.3 Diviziunile care fac profitul și cifra de afaceri

![Figura 7 — Cele mai profitabile diviziuni CAEN din județul Galați, 2025](grafice/fig07_diviziuni_profit_galati_2025.png)

**Figura 7.** Județul Galați, 2025: top 10 diviziuni CAEN după profit net total (mln. lei), cu numărul de firme și marja
agregată; la diviziunea 42 e notat cât vine de la ARCADA. Eticheta arată codul diviziunii (2 cifre) și secțiunea CAEN;
denumirile diviziunilor (2 cifre, Rev.3) sunt în `frontend__firme_judet_galati__2020_2025__v1.json` (câmpul `sector`)
și apar în capitolul 3. † = diviziune afectată de CAEN Rev.3. Sursa: Ministerul Finanțelor
(data.gov.ro), bilanțuri 2025 · `date/output/mf__agregat_diviziuni__2025__v1.csv` (nivel `judet_galati`).

![Figura 8 — Galați 2025: unde se face cifra de afaceri și unde sunt firmele](grafice/fig08_structura_galati_2025.png)

**Figura 8.** Județul Galați, 2025: primele 10 diviziuni CAEN după cifra de afaceri — ponderea în numărul de firme (gri)
față de ponderea în cifra de afaceri (turcoaz). † = diviziune afectată de CAEN Rev.3. Sursa: Ministerul Finanțelor
(data.gov.ro), bilanțuri 2025 · `date/output/mf__agregat_diviziuni__2025__v1.csv` (nivel `judet_galati`).

<!-- tabel:06_structura_galati -->
| Cod | Domeniu | Firme | Pondere firme | CA (mld. lei) | Pondere CA | Profit net (mln lei) | Pondere profit | Marjă agregată | Marjă mediană | Profitabile | Note |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 46 | Comerț cu ridicata și cu amănuntul | 884 | 6,4% | 10,69 | 31,0% | 362,8 | 14,6% | 3,4% | 3,6% | 75,9% | † |
| 47 | Comerț cu ridicata și cu amănuntul | 2.871 | 20,9% | 3,94 | 11,4% | 157,3 | 6,3% | 4,0% | 2,6% | 65,5% | † |
| 42 | Construcții | 80 | 0,6% | 3,21 | 9,3% | 614,9 | 24,7% | 19,2% | 12,3% | 82,5% | — |
| 10 | Industria prelucrătoare | 223 | 1,6% | 1,97 | 5,7% | 38,2 | 1,5% | 1,9% | 2,8% | 64,6% | — |
| 41 | Construcții | 698 | 5,1% | 1,66 | 4,8% | 168,1 | 6,7% | 10,1% | 10,9% | 75,8% | — |
| 43 | Construcții | 754 | 5,5% | 1,34 | 3,9% | 163,2 | 6,5% | 12,2% | 14,1% | 78,8% | — |
| 49 | Transport și depozitare | 919 | 6,7% | 1,19 | 3,5% | 29,9 | 1,2% | 2,5% | 1,6% | 58,4% | — |
| 25 | Industria prelucrătoare | 225 | 1,6% | 1,17 | 3,4% | 53,1 | 2,1% | 4,5% | 4,6% | 71,6% | — |
| 01 | Agricultură, silvicultură și pescuit | 522 | 3,8% | 1,04 | 3,0% | 109,2 | 4,4% | 10,5% | 6,1% | 75,5% | — |
| 71 | Activități profesionale, științifice și tehnice | 384 | 2,8% | 0,64 | 1,8% | 85,2 | 3,4% | 13,4% | 25,1% | 81,2% | — |
<!-- /tabel -->

Diviziunea 42 (Construcții) conduce detașat profitul județului: 614,9 mln. lei, adică 24,7% din profitul județului, din
care 516,4 mln. lei (84,0%) vin de la ARCADA COMPANY SA (CUI 5437520) — figura 7. Ea are doar 80 de firme (0,6% din
firmele județului) și 9,3% din cifra de afaceri, dar 24,7% din profit, cu marjă agregată 19,2%. Construcțiile luate
împreună (41 + 42 + 43) au 11,2% din firmele județului și 38,0% din profit; din profitul construcțiilor, 54,6% vine de
la ARCADA, iar fără ea construcțiile rămân cu 17,2% din profitul județului.

Structura județului este polarizată: comerțul cu ridicata (46) are 6,4% din firme, dar 31,0% din cifra de afaceri, iar
comerțul cu amănuntul (47) are 20,9% din firme cu doar 11,4% din cifra de afaceri. Cinci diviziuni fac singure peste 60%
din cifra de afaceri a județului (figura 8). Diviziunile 46 și 47 sunt marcate †: în 2025 bilanțurile amestecă Rev.2 și
Rev.3, deci valorile se citesc pentru 2025, dar nu se compară cu 2024.

### 2.4 Marja mediană pe diviziune: Galați vs România

![Figura 9 — Marja netă mediană pe diviziune, 2025: Galați vs România](grafice/fig09_marja_mediana_galati_vs_national_2025.png)

**Figura 9.** Marja netă mediană pe diviziune, 2025: Galați (punct plin) vs România (cerc gol), pentru cele mai mari 12
diviziuni din Galați după numărul de firme; textul dă „Galați % vs România %”. † = afectată de CAEN Rev.3. Sursa:
Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · `date/output/mf__agregat_diviziuni__2025__v1.csv` (nivel
`judet_galati` și `national`).

<!-- tabel:07_marja_mediana_galati_vs_national -->
| Cod | Domeniu | Firme în Galați | Marjă mediană Galați | Marjă mediană România | Diferență Galați − România | Notă |
|---|---|---:|---:|---:|---:|---|
| 47 | Comerț cu ridicata și cu amănuntul | 2.871 | 2,6% | 2,7% | -0,04 pp | † |
| 49 | Transport și depozitare | 919 | 1,6% | 3,2% | -1,53 pp | — |
| 46 | Comerț cu ridicata și cu amănuntul | 884 | 3,6% | 4,6% | -0,96 pp | † |
| 43 | Construcții | 754 | 14,1% | 10,8% | +3,28 pp | — |
| 41 | Construcții | 698 | 10,9% | 10,2% | +0,70 pp | — |
| 86 | Sănătate și asistență socială | 561 | 20,5% | 23,4% | -2,85 pp | — |
| 01 | Agricultură, silvicultură și pescuit | 522 | 6,1% | 6,0% | +0,15 pp | — |
| 56 | Hoteluri și restaurante | 470 | 1,1% | 1,8% | -0,66 pp | — |
| 96 | Alte activități de servicii | 470 | 3,6% | 3,0% | +0,56 pp | — |
| 45 | Comerț cu ridicata și cu amănuntul | 440 | 2,6% | 2,6% | +0,01 pp | † |
| 71 | Activități profesionale, științifice și tehnice | 384 | 25,1% | 24,2% | +0,81 pp | — |
| 62 | Informații și comunicații | 363 | 54,5% | 54,2% | +0,33 pp | — |
<!-- /tabel -->

În 7 din cele 12 diviziuni mari, marja mediană din Galați este peste cea națională. Cele mai mari diferențe pozitive sunt
la 43 Construcții (+3,3 puncte procentuale), 71 Activități profesionale (+0,8 pp), 41 Construcții (+0,7 pp) și 96 Alte
activități de servicii (+0,6 pp). Cele mai mari decalaje negative sunt la 86 Sănătate și asistență socială (−2,9 pp),
49 Transport și depozitare (−1,5 pp) și 46 Comerț cu ridicata (−1,0 pp). 62 Informații și comunicații are cea mai mare
marjă mediană dintre cele 12 (54,5% în Galați, 54,2% național), iar 49 Transport stă la 1,6%, față de 3,2% la nivel
național. Diviziunile 45, 46 și 47 sunt marcate † și nu se compară cu anii anteriori. Diferențele din tabel se calculează
din valorile neRotunjite, de aceea pot diferi cu 0,05 pp de scăderea cifrelor afișate.

### 2.5 Județul Galați față de România

<!-- tabel:08_galati_vs_national_2025 -->
| Indicator | Galați | România | Pondere Galați |
|---|---:|---:|---:|
| Firme (nr.) | 13.755 | 689.666 | 1,99% |
| Profitabile (% din firme) | 71,7% | 72,1% | — |
| Cifra de afaceri (mld. lei) | 34,52 | 2.701,44 | 1,28% |
| Profit net (mld. lei) | 2,49 | 171,08 | 1,46% |
| Marjă netă agregată | 7,2% | 6,3% | — |
<!-- /tabel -->

La același perimetru (firme active, 2025), județul Galați are 1,99% din firmele țării, 1,28% din cifra de afaceri și
1,46% din profit. Marja netă agregată a județului (7,2%) este peste cea națională (6,3%), iar ponderea firmelor
profitabile este aproape identică (71,7% vs 72,1%). Diferența dintre ponderea în firme (1,99%) și cea în cifra de afaceri
(1,28%) arată că firmele din județ sunt, în medie, mai mici decât cele din restul țării — nu că sunt mai puțin
profitabile.

---

## 3. Ce lipsește în Galați

*Cifrele din acest capitol sunt pentru **municipiul Galați** și compară municipiul cu 7 orașe benchmark: Iași, Constanța,
Brăila, Bacău, Craiova, Cluj-Napoca, Timișoara. Sursele: fișierele E5 din `date/output/` (livrate 16.12.2026):
`indicator_local__2025__v1.csv`, `indicator_local__stabilitate__2025__v1.csv`,
`indicator_local__evolutie__2020_2025__v1.csv`, `recensamant__populatie_municipii__2021__v1.csv`.*

### 3.1 Topul oportunităților: 62 (IT) conduce detașat, urmat de servicii și de sănătate

Din cele 88 de diviziuni CAEN evaluate pentru municipiul Galați, **54 intră în clasament** (au benchmark și cel puțin
100 de firme în cele 7 orașe de comparație), iar **47 au gap pozitiv** (municipiul e sub densitatea medie a celor 7
orașe) și primesc scor de oportunitate peste 0. Dintre cele 54, 33 au încredere ridicată, 17 medie și 4 scăzută —
cele din urmă sunt diviziunile 45, 46, 47 și 95, afectate de schimbarea CAEN. Niciuna dintre cele 4 nu intră în top 10.

Scorul este **provizoriu**: `gap / benchmark × marja mediană națională a diviziunii`, adus la 0–1 prin împărțirea la
scorul maxim al municipiului (deci se compară doar diviziuni din același oraș; nu se compară scoruri între orașe).
**Nu include încă factorul forță de muncă** — acesta vine cu E4. Pragul de volum este **D3 = 100 de firme** în cele 7
orașe de comparație, iar benchmark-ul este media densităților din celelalte 7 orașe.

![Figura 10 — Galați 2025: top 10 diviziuni CAEN după scorul de oportunitate](grafice/fig10_oportunitati_galati_2025.png)

**Figura 10.** Municipiul Galați, 2025: top 10 diviziuni CAEN după scorul de oportunitate provizoriu (0–1), cu gap-ul
față de benchmark și numărul de firme din municipiu. Verde = stabil în toate cele 5 variante; gri = în top 10 la bază,
dar nestabil; bleumarin = 62 (IT), locul 1 la bază, dar locul 16 față de orașele similare. Sursa: Ministerul
Finanțelor (data.gov.ro) + populația RPL 2021 · `date/output/indicator_local__2025__v1.csv`.

<!-- tabel:09_top_oportunitati_galati -->
| Loc | Cod | Diviziune CAEN | Firme în Galați | Firme / 1.000 loc. | Benchmark | Gap | Marjă mediană (România) | Scor | Încredere | Firme în orașele de comparație |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 62 | Activități de programare și activități de consultanță în tehnologia informației | 277 | 1,27 | 3,55 | 2,28 | 54,2% | 1,00 | ridicata | 6.477 |
| 2 | 70 | Activități ale direcțiilor (centralelor), birourilor administrative centralizate; activități de management și de consultanță în management | 140 | 0,64 | 1,34 | 0,70 | 28,4% | 0,43 | ridicata | 2.315 |
| 3 | 69 | Activități juridice și de contabilitate | 174 | 0,80 | 1,26 | 0,46 | 37,4% | 0,39 | ridicata | 2.135 |
| 4 | 73 | Publicitate, activități de studiere a pieței și relații publice | 119 | 0,55 | 1,12 | 0,57 | 24,0% | 0,35 | ridicata | 1.948 |
| 5 | 59 | Activități de producție cinematografică, video și de programe de televiziune; înregistrări audio și activități de editare muzicală | 23 | 0,11 | 0,22 | 0,11 | 22,8% | 0,34 | medie | 385 |
| 6 | 86 | Activități referitoare la sănătatea umană | 428 | 1,96 | 3,77 | 1,81 | 23,4% | 0,32 | ridicata | 6.313 |
| 7 | 72 | Cercetare-dezvoltare | 9 | 0,04 | 0,11 | 0,07 | 17,8% | 0,32 | medie | 196 |
| 8 | 58 | Activități de editare | 24 | 0,11 | 0,28 | 0,17 | 17,6% | 0,31 | ridicata | 509 |
| 9 | 71 | Activități de arhitectură și inginerie; activități de testări și analiză tehnică | 305 | 1,40 | 2,46 | 1,06 | 24,2% | 0,30 | ridicata | 4.259 |
| 10 | 68 | Tranzacții imobiliare | 312 | 1,43 | 2,87 | 1,44 | 20,1% | 0,29 | ridicata | 4.910 |
<!-- /tabel -->

**Ce spune topul.** Pe primul loc, detașat, este **62 — Activități de programare și activități de consultanță în
tehnologia informației**, cu scorul maxim 1,00: 277 de firme în municipiu, adică 1,27 firme la 1.000 de locuitori, față
de un benchmark de 3,55 (gap 2,28); marja mediană națională a diviziunii este 54,2%, iar în cele 7 orașe de comparație
sunt 6.477 de firme. La populația municipiului, gap-ul de 2,28 firme/1.000 loc. înseamnă aproximativ **497 de firme** în
plus pentru a ajunge la densitatea medie a celor 7 orașe. Urmează **70 — Activități ale direcțiilor (centralelor),
birourilor administrative centralizate; management și consultanță în management** (0,43; 140 de firme; 0,64 față de
1,34 firme/1.000 loc.), **69 — Activități juridice și de contabilitate** (0,39; 174 de firme; 0,80 față de 1,26;
marjă mediană 37,4%), **73 — Publicitate, studierea pieței și relații publice** (0,35; 119 firme; 0,55 față de 1,12),
**86 — Activități referitoare la sănătatea umană** (0,32; 428 de firme; 1,96 față de 3,77 — al doilea gap absolut din
top 10, după 62) și **68 — Tranzacții imobiliare** (0,29; 312 firme; 1,43 față de 2,87).

Topul 10 mai cuprinde **59** (23 de firme în municipiu), **72 — Cercetare-dezvoltare** (doar 9 firme în Galați, 196 în
orașele de comparație), **58 — Activități de editare** (24 de firme) și **71 — Arhitectură și inginerie** (305 firme).
La primele trei volumele locale sunt mici, deci concluziile despre ele se confirmă abia după ce vin datele de forță de
muncă (E4). **Interpretarea de business:** topul arată unde municipiul e cel mai departe de densitatea orașelor
benchmark, ponderată cu marja diviziunii; nu spune că acolo e ușor — spune unde merită analizată concurența și ce
tip de firmă ar avea loc. *(Tabelul 9)*

### 3.2 Cât de stabil e topul: 5 dintre cele 10 domenii rezistă în toate variantele

Am recalculat topul în 5 variante de benchmark: media celor 7 orașe (baza), mediana densităților, fără Cluj-Napoca,
doar orașele similare (fără Cluj-Napoca, Iași, Timișoara) și după gap-ul absolut. **70, 69, 73, 86 și 68 sunt în top 10
în toate cele 5 variante** — pe ele se poate construi mesajul. **62 (IT) e locul 1 în 4 din 5 variante** (bază, mediană,
fără Cluj, gap absolut), dar **cade pe locul 16 când comparația se face doar cu orașele similare**: gap-ul lui e mare
mai ales față de Cluj-Napoca, Iași și Timișoara, unde sectorul IT e mult mai dens. De aceea 62 rămâne oportunitatea
cea mai mare, dar **nu stabilă**. 72 iese complet din top 10 la orașele similare (volum prea mic), iar 59 și 58 stau
și ele pe volume mici. *(Tabelul 10)*

<!-- tabel:10_stabilitate_top_2025 -->
| Cod | Diviziune CAEN | Loc bază (medie) | Loc mediană | Loc fără Cluj | Loc orașe similare | Loc gap absolut | Variante în top 10 | Stabil |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 70 | Activități ale direcțiilor (centralelor), birourilor administrative centralizate; activități de management și de consultanță în management | 2 | 3 | 2 | 4 | 5 | 5 | da |
| 69 | Activități juridice și de contabilitate | 3 | 2 | 3 | 3 | 6 | 5 | da |
| 73 | Publicitate, activități de studiere a pieței și relații publice | 4 | 6 | 5 | 6 | 7 | 5 | da |
| 86 | Activități referitoare la sănătatea umană | 6 | 4 | 4 | 2 | 2 | 5 | da |
| 68 | Tranzacții imobiliare | 10 | 9 | 6 | 9 | 3 | 5 | da |
| 62 | Activități de programare și activități de consultanță în tehnologia informației | 1 | 1 | 1 | 16 | 1 | 4 | nu |
| 59 | Activități de producție cinematografică, video și de programe de televiziune; înregistrări audio și activități de editare muzicală | 5 | 7 | 10 | 5 | 18 | 4 | nu |
| 58 | Activități de editare | 8 | 10 | 7 | 8 | 16 | 4 | nu |
| 72 | Cercetare-dezvoltare | 7 | 5 | 8 | — | 23 | 3 | nu |
| 71 | Activități de arhitectură și inginerie; activități de testări și analiză tehnică | 9 | 8 | 12 | 14 | 4 | 3 | nu |
| 64 | Intermedieri financiare, cu excepția activităților de asigurări și ale fondurilor de pensii | 14 | 14 | 9 | 1 | 22 | 2 | nu |
| 81 | Activități de peisagistică și servicii pentru clădiri | 11 | 13 | 11 | 10 | 12 | 1 | nu |
| 82 | Activități de secretariat, servicii suport și alte activități de servicii prestate în principal întreprinderilor | 13 | 18 | 13 | 15 | 9 | 1 | nu |
| 74 | Alte activități profesionale, științifice și tehnice | 18 | 19 | 20 | 19 | 8 | 1 | nu |
| 33 | Repararea, întreținerea și instalarea mașinilor și echipamentelor | 20 | 20 | 19 | 7 | 21 | 1 | nu |
| 41 | Construcții de clădiri | 23 | 22 | 21 | 17 | 10 | 1 | nu |
<!-- /tabel -->

### 3.3 Gap-ul rămâne, nu se închide (2020–2025)

Uitându-ne la cei 6 ani, cele 5 diviziuni stabile plus 62 (IT) rămân sub orașele benchmark în fiecare an. Gap-ul relativ
— cât la sută din densitatea benchmark lipsește municipiului — a fost:

- **62 (IT):** 62,4% în 2020 → 67,2% în 2024 → **64,9% în 2025** (cel mai mare gap din grupă);
- **70:** 51,3% → 47,7% (2022) → **52,2% în 2025**;
- **69:** 39,1% → 36,6% (2021) → **36,7% în 2025**;
- **73:** 52,8% → 55,9% (2024) → **51,5% în 2025**;
- **86:** 54,0% → **48,3% în 2025** — singurul cu o scădere vizibilă (aproape 6 puncte procentuale);
- **68:** 45,4% → **50,2% în 2025** (maximul seriei).

![Figura 11 — Galați 2020–2025: gap-ul relativ față de orașele benchmark, 5 diviziuni stabile + 62 (IT)](grafice/fig11_evolutie_gap_galati_2020_2025.png)

**Figura 11.** Municipiul Galați, 2020–2025: gap-ul relativ (%) față de celelalte 7 orașe, pe cele 5 diviziuni stabile
în top (70, 69, 73, 86, 68) și pe 62 (IT). Gap relativ = (benchmark − densitatea Galațiului) / benchmark; cu cât e mai
mare, cu atât municipiul e mai departe de densitatea medie a orașelor benchmark. Sursa: Ministerul Finanțelor
(data.gov.ro) + populația RPL 2021 · `date/output/indicator_local__evolutie__2020_2025__v1.csv`.

<!-- tabel:11_evolutie_gap_2020_2025 -->
| Cod | Diviziune CAEN | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | Statut |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 62 | Activități de programare și activități de consultanță în tehnologia informației | 62,4% | 62,5% | 64,0% | 64,6% | 67,2% | 64,9% | nestabil (loc 16 la orașe similare) |
| 70 | Activități ale direcțiilor (centralelor), birourilor administrative centralizate; activități de management și de consultanță în management | 51,3% | 53,1% | 47,7% | 49,9% | 52,9% | 52,2% | stabil |
| 69 | Activități juridice și de contabilitate | 39,1% | 36,6% | 39,7% | 38,2% | 36,7% | 36,7% | stabil |
| 73 | Publicitate, activități de studiere a pieței și relații publice | 52,8% | 49,5% | 51,9% | 52,4% | 55,9% | 51,5% | stabil |
| 86 | Activități referitoare la sănătatea umană | 54,0% | 53,0% | 51,1% | 51,1% | 50,5% | 48,3% | stabil |
| 68 | Tranzacții imobiliare | 45,4% | 45,7% | 46,6% | 47,4% | 46,4% | 50,2% | stabil |
<!-- /tabel -->

În tabelul 11, coloana 2025 vine din fișierul de evoluție (toate firmele cu bilanț, ca seria 2020–2025), deci diferă
puțin de `indicator_local` (unde intră doar firmele active): la 62, 64,9% față de 64,2%. Diferența nu schimbă concluzia:
**gap-urile nu se închid de la sine**, iar 86 (sănătatea) e singurul domeniu din grupă care se apropie vizibil de
benchmark. Ce lipsește pentru o concluzie completă: factorul forță de muncă (E4), care poate schimba ordinea între
domeniile cu marjă mare și cele cu salarii mari. *(Tabelul 11)*

---

## 4. Forța de muncă — **de completat (E4)**

> ⬜ **Capitol neînceput: depinde de E4** (E — INS TEMPO / ANOFM: salariați, salariu mediu, șomaj, populație activă, pe
> județe și pe orașele benchmark). Nu conține cifre până la livrarea `date/output/ins__forta_munca__2025__v1.csv`.

Ce avem azi din E3: doar numărul de salariați declarat în bilanțuri, la firmele care îl raportează (tabelele 1–2) — o
acoperire parțială, care descrie firmele, nu piața muncii și nu înlocuiește datele INS. Ce va intra în capitol după E4:
structura salariaților pe secțiuni CAEN, salariul mediu vs media națională și vs orașele benchmark, rata șomajului,
populația activă și concluzia despre ce tip de afacere se potrivește cu forța de muncă existentă.

---

## 5. Comparația cu alte orașe

*Cifrele sunt pe **municipii** (Galați + 7 orașe benchmark), firme active cu cifră de afaceri > 0 după sediul social,
2025. Surse: `clasament_orase__2025__v1.csv` și `recensamant__populatie_municipii__2021__v1.csv` (E5, 16.12.2026).*

**Cum arată clasamentul.** Șapte criterii cu ponderi egale, fiecare cu locuri 1–8 (1 = cel mai bun, 8 = cel mai slab):
firme la 1.000 de locuitori, cifra de afaceri pe locuitor, profitul net pe locuitor, ponderea firmelor profitabile,
marja mediană, salariați declarați la 1.000 de locuitori și diversitatea domeniilor. `rang_mediu` este media celor 7
locuri, iar `loc_final` ordinea după rangul mediu. Populația este cea rezidentă la recensământul din 2021, aceeași
pentru toate cifrele „pe locuitor”. *(Tabelul 12)*

![Figura 12 — Clasamentul orașelor 2025: locul la fiecare criteriu](grafice/fig12_clasament_orase_2025.png)

**Figura 12.** Clasamentul celor 8 orașe, 2025: locul la fiecare dintre cele 7 criterii (1 = cel mai bun, 8 = cel mai
slab; verde închis = loc bun, deschis = loc slab). Rândurile sunt în ordinea locului final. Sursa: Ministerul
Finanțelor (data.gov.ro) + populația RPL 2021 · `date/output/clasament_orase__2025__v1.csv`.

<!-- tabel:12_clasament_orase_2025 -->
| Loc | Oraș | Populație | Firme | Firme / 1.000 loc. | CA / locuitor (lei) | Profit net / locuitor (lei) | Firme profitabile | Marjă mediană | Salariați / 1.000 loc. | Diversitate | Rang mediu |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Cluj-Napoca | 286.598 | 26.063 | 90,94 | 323.595 | 30.572 | 74,0% | 13,8% | 482,7 | 0,77 | 2,29 |
| 2 | Timișoara | 250.849 | 15.605 | 62,21 | 252.251 | 14.424 | 71,9% | 11,0% | 412,9 | 0,79 | 2,86 |
| 3 | Bacău | 136.087 | 6.190 | 45,49 | 324.605 | 30.182 | 78,3% | 9,4% | 386,9 | 0,79 | 3,00 |
| 4 | Iași | 271.692 | 14.482 | 53,30 | 129.667 | 12.228 | 76,3% | 11,1% | 283,0 | 0,77 | 4,14 |
| 5 | Constanța | 263.688 | 14.443 | 54,77 | 170.436 | 11.709 | 69,3% | 8,3% | 275,9 | 0,80 | 4,71 |
| 6 | Craiova | 234.140 | 11.452 | 48,91 | 209.677 | 8.231 | 75,1% | 9,8% | 273,0 | 0,76 | 5,29 |
| 7 | Galați | 217.851 | 8.508 | 39,05 | 119.882 | 8.334 | 71,7% | 6,9% | 222,5 | 0,78 | 6,29 |
| 8 | Brăila | 154.686 | 4.909 | 31,74 | 69.586 | 3.796 | 70,4% | 5,5% | 155,1 | 0,77 | 7,43 |
<!-- /tabel -->

**Cluj-Napoca conduce** cu rang mediu 2,29, urmat de Timișoara (2,86), Bacău (3,00), Iași (4,14), Constanța (4,71),
Craiova (5,29), **Galați (6,29)** și Brăila (7,43).

**Galați, locul 7 din 8.** Are 8.508 firme active și 217.851 de locuitori, adică 39,05 firme la 1.000 de locuitori
(locul 7); 119.882 lei cifră de afaceri pe locuitor (locul 7); 8.334 lei profit net pe locuitor (locul 6); 71,7% firme
profitabile (locul 6); marjă mediană 6,9% (locul 7); 222,5 salariați declarați la 1.000 de locuitori (locul 7); și
diversitate 0,78 (locul 4, cu 76 de diviziuni). Singurul criteriu unde intră în prima jumătate este **diversitatea
domeniilor** — economia municipiului e variată, dar sub-densă și cu marje mici. Galați devansează Brăila la toate cele
7 criterii (de exemplu 119.882 față de 69.586 lei cifră de afaceri pe locuitor; marjă mediană 6,9% față de 5,5%), deci
locul 7 nu e accidental.

**Cluj-Napoca**, liderul, are 26.063 de firme, 90,94 firme la 1.000 de locuitori (de 2,3 ori Galați), 323.595 lei cifră
de afaceri pe locuitor (de 2,7 ori), 30.572 lei profit net pe locuitor (de 3,7 ori), marjă mediană 13,8% și 482,7
salariați declarați la 1.000 de locuitori (de 2,2 ori); la diversitate e însă locul 6 (0,77), sub Galați — Clujul e
lider la scară, nu la varietate.

**Bacău** arată de ce cifrele pe locuitor se citesc cu prudență: 324.605 lei cifră de afaceri pe locuitor (locul 1) și
30.182 lei profit net pe locuitor (locul 2), dar doar 45,49 firme la 1.000 de locuitori (locul 6) — o singură firmă mare
cu sediul în oraș poate ridica media (vezi nota figurii 12). De aceea clasamentul dă pondere egală și marjei mediane și
ponderii firmelor profitabile, nu doar cifrelor pe locuitor.

**Limite:** clasamentul e descriptiv, nu cauzal; cifrele folosesc sediul social, nu locul de desfășurare a activității;
salariații vin din bilanțuri (firmele care raportează), nu din INS; populația este cea din RPL 2021 (constantă). Forța
de muncă oficială — salarii, șomaj, populație activă — rămâne capitolul 4, după livrarea E4.

---

## 6. Surse și limite

### 6.1 Surse, perimetre și metodă

**Surse.** Bilanțurile anuale depuse la Ministerul Finanțelor (data.gov.ro): cifra de afaceri `I13`, profit net
`I18 − I19`, număr mediu de salariați `I20`, cod CAEN — pentru 2020–2025; plus identificarea plătitorilor MF 2026
(denumire, județ, localitate, stare). Inventarul surselor, cu linkuri și jurnalul descărcărilor:
[`../documentatie/surse.md`](../documentatie/surse.md). Nu intră în analiză băncile (au alt format de bilanț), PFA-urile,
întreprinderile individuale și instituțiile publice.

**Patru perimetre, toate corecte, dar de nedespărțit în aceeași comparație:**

| Perimetru | Criteriu | Firme 2025 | Unde îl folosim |
|---|---|---|---|
| **Activ (E3)** | `stare` activă (`INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE`), CA > 0, rezultat net raportat | 689.666 național · 13.755 județul Galați | top 2025, agregatul pe diviziuni 2025, tabelele 3–8 |
| **Toate firmele cu bilanț (E3)** | CA > 0 și rezultat net raportat, orice stare | 698.822 național · 13.826 județul Galați | seria 2020–2025, topurile 2020–2024, tabelele 1–2 |
| **Activ, pe municipii (E5)** | firme active cu CA > 0, după sediul social, în cele 8 municipii; populația RPL 2021; prag D3 = 100 de firme în orașele de comparație | 8.508 în municipiul Galați (din care 8.508 cu rezultat) | `indicator_local`, `clasament_orase`; tabelele 9–10, 12; capitolele 3 și 5 |
| **Toate firmele cu bilanț, municipiul Galați (E5)** | CA > 0 și rezultat net raportat, orice stare; 86 de diviziuni × 6 ani | 516 rânduri (2020–2025) | evoluția gap-ului; tabelul 11, figura 11 |

De ce: în topuri și în agregatul pe 2025 vrem doar firme active (altfel intră firme radiate); în serie, starea este cea
din 2026, iar filtrarea după ea ar scoate din anii vechi firmele care au fost active atunci și s-au închis între timp.
E5 păstrează firmele active în `indicator_local` și `clasament_orase` (cu sediul în cele 8 municipii), dar folosește
perimetrul seriei (toate firmele cu bilanț) în `indicator_local__evolutie__2020_2025__v1.csv`, ca gap-ul să fie
comparabil între ani. **Cifrele E5 pe municipii nu se amestecă cu cifrele E3 pe județ.**

**Reguli de calcul** (detalii și exemple pe fiecare coloană în dicționar):

- lipsa unei valori se scrie cu câmp gol (`null`), **niciodată `0`**; sumele sunt în lei întregi, valori nominale;
- `marja_net = profit_net / cifra_afaceri` (fracție; 0,3099 = 30,99%), `null` când CA ≤ 0;
- **marja agregată** = profit total / cifră de afaceri totală (dominată de firmele mari); **marja mediană** = mediana
  marjelor firmelor („firma mediană”); ambele apar în tabele, răspund la întrebări diferite;
- `esantion_mic` = sub 30 de firme în diviziune (marja mediană e fragilă); `afectata_rev3` = diviziunile 45, 46, 47, 95;
- topurile sunt tăiate la 100 de firme pe clasament; firmele cu marjă peste 100% se marchează (`marja_atipica`), nu se scot;
- **CAEN Rev.2 → Rev.3.** 2020–2023 sunt doar Rev.2; 2024 are încă 14 firme cu coduri Rev.3; 2025 amestecă Rev.2 și
  Rev.3. Diviziunile 45, 46, 47 și 95 sunt marcate cu † în tabele și grafice și nu se compară cu anii anteriori;
  comparațiile între ani se fac pe diviziune (2 cifre), nu pe cod CAEN (4 cifre).
- **E5, pe scurt:** `firme_la_1000_locuitori = nr_firme / populatie × 1000` (populația RPL 2021); `benchmark` = media
  densităților celorlalte 7 orașe; `gap = benchmark − densitate`; `gap_relativ = gap / benchmark`; `scor_oportunitate`
  = `max(gap, 0) / benchmark × marja mediană națională a diviziunii`, **normalizat pe municipiu** (max = 1) și fără
  factorul forță de muncă; `in_clasament` = volum ≥ 100 de firme în orașele de comparație, benchmark > 0 și marjă
  existentă; `incredere` = ridicată la volum ≥ 500, medie la 100–499, scăzută sub 100 sau la 45/46/47/95. Denumirile
  diviziunilor (câmpul `sector` din fișierul pentru frontend) sunt din nomenclatorul Rev.3; diviziunea 45 din Rev.2.

### 6.2 Limite și precauții

1. **Nu amesteca perimetrele.** Tabelele 3–8, 9–10 și 12 sunt pe firme **active**; tabelele 1–2 și 11 sunt pe **toate
   firmele cu bilanț**; tabelele 9–10 și 12 sunt pe municipii (8 orașe), restul pe județ sau național. Diferența e mică
   la nivel de țară, dar comparațiile trebuie făcute în același perimetru.
2. **Identificarea e din 2026.** Firmele închise între timp pot să nu aibă nume/județ; în 2020, 10,9% din firmele cu
   bilanț nu aveau identificare, în 2025 0,5%. Numărul de firme din județul Galați în anii vechi e subestimat, iar
   creșterea județului ușor supraevaluată.
3. **CAEN Rev.2 + Rev.3 în 2025.** 2020–2023 sunt doar Rev.2, 2024 are 14 firme cu coduri Rev.3, iar 2025 amestecă cele
   două versiuni. Diviziunile 45, 46, 47, 95 (†) nu se compară cu anii anteriori; în 2025, 46 și 47 sunt printre cele
   mai mari diviziuni, deci orice comparație „2024 vs 2025” pe comerț trebuie evitată.
4. **Liberty Galați (CUI 1639739)** nu are bilanț în setul 2025; orice serie a județului se citește cu și fără ea.
5. **Sume nominale.** Lei curenți, fără deflatare; creșterea 2020 → 2025 nu este câștig real de putere de cumpărare.
6. **Lipsuri în sursă:** 20,5% din firme nu au cifra de afaceri, 36,9% nu au numărul de salariați. Ele nu intră în calcule;
   „numărul de firme” din tabele nu este numărul total de firme din județ.
7. **Sediul social**, nu locul de desfășurare a activității: lanțurile naționale apar în orașul sediului.
8. **Excluși:** băncile (format separat, fără salariați), PFA, întreprinderile individuale, instituțiile publice, firmele
   cu CA ≤ 0 sau fără rezultat net. Valorile aberante din sursă au fost excluse după reguli documentate.
9. **Eșantioane mici:** sub 30 de firme într-o diviziune (marcate \*) marja mediană e fragilă și nu se folosește pentru
   concluzii. Topurile sunt tăiate la 100 de firme pe clasament.
10. **Marja agregată ≠ marja mediană.** Agregatul e tras de firmele mari; mediana descrie firma tipică. Nu le compara
    direct și nu amesteca „marja județului” (agregată) cu „marja diviziunii” (mediană) fără să spui care e care.
11. **Datele sunt descriptive.** Nu susțin afirmații cauzale („pentru că…”). „Ce lipsește în Galați” are un răspuns
    **provizoriu** din E5 (cap. 3), fără factorul forță de muncă; nu conțin adresă completă în E3, salarii pe angajat din
    sursă oficială sau date INS. Fișierul pentru frontend are adresă completă, dar nu se folosește la calcule.
12. **Scorul de oportunitate e provizoriu și relativ.** Se normalizează pe municipiu (maximul orașului = 1), deci **nu se
    compară între orașe**; pragul D3 = 100 de firme în cele 7 orașe de comparație, iar `incredere` depinde de volum și de
    `afectata_rev3`. Topul e o listă de candidați, nu o recomandare de afacere. 62 (IT) e locul 1 la bază, dar locul 16
    față de orașele similare; 72 are doar 9 firme în municipiu, 59 are 23, 58 are 24.
13. **Clasamentul orașelor** folosește sediul social și populația RPL 2021 (constantă); cifrele pe locuitor sunt trase de
    firmele foarte mari cu sediul în oraș (Bacău, Craiova) — se citesc împreună cu marja mediană și ponderea firmelor
    profitabile. `salariati_la_1000_locuitori` vine din bilanțuri (firmele care raportează), nu din INS; nu înlocuiește
    capitolul 4 (E4). Locurile 4–7 sunt apropiate (rang mediu 4,14 – 6,29), deci diferențele mici nu se supra-interpretează.
14. **Evoluția gap-ului 2020–2025** are perimetrul „toate firmele cu bilanț” (ca seria) și anii vechi sunt subestimați în
    toate orașele; se citește ca tendință (gap relativ), nu ca nivel absolut. În 2025 diferă puțin de `indicator_local`
    (doar firme active): la 62, 64,9% față de 64,2%.

---

## 7. Legătura cu celelalte echipe

**Backend / DB.** Corespondența câmp → coloană → API este în dicționar §7. Din date putem confirma: **D1 — sumele sunt
în RON, lei întregi** (verificat pe Dacia, CUI 160796: CA 2025 = 29.919.900.100 lei); **D4 — nu avem adresă** în E3
(doar județ și localitate: `address: null` în v1), dar fișierul pregătit pentru frontend
(`frontend__firme_judet_galati__2020_2025__v1.json`) are adresă completă pentru toate firmele în afară de 144;
**D6 — 2020–2023 sunt doar Rev.2, 2024 are 14 firme cu coduri Rev.3, iar 2025 amestecă Rev.2 cu Rev.3** (de aceea marcăm
45/46/47/95). **D3 — pragul de volum pentru
„domeniu oportun” este 100 de firme** în cele 7 orașe de comparație (specificația E5, 16.12.2026). D2 (definiția „firmă
profitabilă”) rămâne deschisă; cifrele de aici folosesc `profit_net > 0` ca prag de profitabilitate.

**E5 — datele pentru „Ce lipsește în Galați” sunt livrate** (16.12.2026): `indicator_local__2025__v1.csv` + `.json`
(704 rânduri, 8 orașe × 88 de diviziuni; 54 de diviziuni în clasament la Galați), `indicator_local__stabilitate__2025__v1.csv`
(16 diviziuni × 5 variante), `indicator_local__evolutie__2020_2025__v1.csv` (516 rânduri), `clasament_orase__2025__v1.csv`
+ `.json` (8 orașe × 7 criterii) și `recensamant__populatie_municipii__2021__v1.csv`. Backend-ul are prevăzută ruta
`/opportunities` (încă neimplementată); trebuie stabilită forma răspunsului, cu scorul păstrat **normalizat pe
municipiu**, și de adăugat o rută/pagină pentru clasamentul orașelor (acum nu există nici în API, nici în frontend).
Numele diviziunilor sunt în `sector` din fișierul pentru frontend și, ca nomenclator, în `date/output/caen_nomenclator_v1.csv`
(E2: Rev.2 + Rev.3, cu schimbările dintre versiuni).

Validarea ETL-ului backend față de setul derivat (2025) e acum în `date/output/validare__etl_backend__2025__v2.csv` / `.json`
(backend la `d4f3508` + PR #16): **918.334 din 918.334 de firme trec**, 0 respinse, iar la financiare, CAEN, marjă și
denumiri sunt **0 diferențe**; top 50 după profit are aceleași poziții. Rămân **3.101** de localități diferite (toate
„Tîrgu Mureș”, scris corect de ETL) și 19 județe `1.Eroare` devenite `null`; stările sunt mapate
(`stare_mapare_v1.csv`), iar 126 de firme cu stări rare rămân `necunoscut`. Diferențele rămase sunt de scriere/curățenie,
nu de cifre; de urmărit încă decizia pe localități și importul în baza de date.

**Frontend și QA.** Mesajele pentru fiecare sunt în [`mesaje/`](mesaje/): [`mesaje/catre-frontend.md`](mesaje/catre-frontend.md)
și [`mesaje/catre-qa.md`](mesaje/catre-qa.md). Pe scurt: `sector` = denumirea diviziunii CAEN (2 cifre), iar numele sunt
deja în `frontend__firme_judet_galati__2020_2025__v1.json` (21.400 de firme, 95.726 de bilanțuri, adresă completă în
afară de 144 de firme); lipsa numărului de angajați se afișează „fără date”, nu 0; Liberty Galați nu are bilanț pe 2025
→ notă; în topuri doar firmele active; numele folosite de frontend diferă de contractul backend-ului (year/an,
profit/netProfit, profit:desc/-net_profit, reports/history, lipsește `/options`) și trebuie puse de acord; pagina „Ce
lipsește în Galați” are acum datele E5, dar backend-ul nu are încă ruta `/opportunities` și frontend-ul nu are pagina.
QA are în dicționar §8 cele 5 firme de verificat manual în sursa Ministerului Finanțelor (CA, profit, angajați, cu
CUI-uri), plus checklist-ul extins pentru E5 și `cifre-cheie.json` cu SHA-256.

**Marketing.** Pot folosi concluziile 1–10 cu referința la tabel/figură. Formatul de citare din `README-marketing.md`
§„sursa_cifra”: `Sursa: GalaBizz · date/output/<fișier> · 2025, prelucrare echipa Data Analysis`. Cifrele din capitolele
1–3 și 5 se pot folosi; capitolul 4 nu se publică până la E4. Fără date personale (cei 7 plătitori persoane fizice din
setul 2025 nu se publică), fără promisiuni de tipul „profit garantat” și fără concluzii pe eșantioane mici (\*). Pentru
capitolul 3, formulați concluziile ca „oportunitate provizorie”, nu ca recomandare fermă: scorul nu include forța de
muncă, iar 62 (IT) nu e stabil la orașele similare.

**Ce rămâne de făcut în E6:** capitolul 4 după E4; răspunsurile de la T (dicționar §6) și confirmările backend pe D2 și
pe ruta `/opportunities`; actualizarea cifrelor după integrarea PR-urilor ETL (#13–#15) și revalidarea; versiunea
finală a raportului pentru predare (la milestone E6, cu acordul echipelor).

---

## 8. Anexe

**Fișiere livrate în `data-analysis/raport/`:**

| Fișier | Conținut |
|---|---|
| `raport.md` | acest raport |
| `cifre-cheie.json` | toate cifrele citate + SHA-256 ale fișierelor sursă |
| `grafice/fig01…fig12*.png` | cele 12 figuri din raport (200 dpi) |
| `grafice/index-figuri.md` | lista figurilor: număr, fișier, ce arată, sursă |
| `tabele/01…12_*.md` | cele 12 tabele din raport, generate din `date/output/` |
| `mesaje/catre-frontend.md`, `mesaje/catre-qa.md` | mesajele de predare, gata de trimis |

**Regenerare** (din rădăcina repo-ului; `.venv` e deja în `.gitignore`):

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r data-analysis/scripts/requirements.txt
.venv/Scripts/python data-analysis/scripts/genereaza_grafice.py     # grafice + tabele + cifre-cheie.json
.venv/Scripts/python data-analysis/scripts/verifica_raport.py       # verifică cifrele și tabelele din raport
```

Scriptul citește doar fișierele din `data-analysis/date/output/` și nu recalculează indicatori: sumele pe diviziuni sunt
deja calculate în E3, iar indicatorii locali, stabilitatea, evoluția gap-ului și clasamentul orașelor vin gata calculați
din E5. Tabelele din `raport.md` sunt identice cu fișierele din `tabele/` (verificarea e automată), iar cifrele-cheie
din text sunt verificate față de `cifre-cheie.json`. Numele diviziunilor CAEN (2 cifre) din tabelele 9–11 și de pe
figurile 10–11 sunt citite din câmpul `sector` al `frontend__firme_judet_galati__2020_2025__v1.json`.

**Documente conexe:** [`dependencies.md`](../dependencies.md) (cine depinde de noi, contractul de integrare și secțiunea pentru agenți AI) · [`../documentatie/dictionar-date.md`](../documentatie/dictionar-date.md) ·
[`../documentatie/README-data.md`](../documentatie/README-data.md) · [`../documentatie/surse.md`](../documentatie/surse.md) ·
[`../documentatie/raport_acoperire.md`](../documentatie/raport_acoperire.md) · [`../../docs/mapare-date.md`](../../docs/mapare-date.md).
