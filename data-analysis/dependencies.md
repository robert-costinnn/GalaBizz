# dependencies.md — cine depinde de zona noastră și cum se integrează

> **Echipa Data Analysis** · **E6 — Raportare & interfață externă (R)** · versiune **1.1** · 16.12.2026
>
> **Da, suntem o dependență:** backend, frontend, QA, marketing și cei care produc datele din `date/output/` se bazează
> pe ce este documentat și livrat aici. Acest fișier este punctul unic de plecare pentru oricine — **om sau agent AI** —
> care vrea să conecteze ceva la livrabilele noastre fără să ghicească.
>
> **Cititorul țintă:** backend (DB + API), frontend, QA, marketing, colegii din Data Analysis (T, A, E, F) și agenții lor
> AI. Versiunile de referință: raport **v0.3**, dicționar de date **v1.3**, `cifre-cheie.json` regenerat la 16.12.2026.

---

## 0. Răspunsul scurt

| Întrebare | Răspuns |
|---|---|
| Cine depinde de noi? | **Backend** (contract câmpuri, `indicator_local`, `clasament_orase`, decizii D1–D6), **frontend** (fișierul `CompanyDetail`, numele câmpurilor, texte și reguli de afișare), **QA** (checklist, `cifre-cheie.json`, SHA-256, 5 firme de verificat), **marketing** (concluziile 1–10 + surse), **producătorii de date** T/A/E/F (fișierele lor sunt documentate aici; orice schimbare ne afectează generatorul și verificatorul). |
| Ce livrăm noi? | Raportul, cele 12 grafice, cele 12 tabele, dicționarul de date, `cifre-cheie.json`, mesajele de predare, scripturile de generare + verificare, **documentația și specificarea** pentru fișierele E5. |
| Ce **nu** livrăm? | API-ul, baza de date, paginile din frontend, ETL-ul, datele E4 (forța de muncă), arhiva mare de date. Pe branch-ul `data-analysis`, `backend/app/main.py` este doar schelet (`/health`); contractul țintă e în `backend/docs/api-contract.md`, iar rutele reale vin din branch-ul de backend. |
| Regula de aur | `data-analysis/date/output/` este **read-only** pentru noi toți: nu se editează manual, nu se recalculează în backend/frontend. Se citește așa cum e livrat. Orice schimbare de date se face de producător (T/A/F/E), într-o versiune nouă, și se anunță. |
| Unde începi? | Acest fișier → apoi `documentatie/dictionar-date.md` (definiții pe coloane) → `raport/raport.md` (concluzii) → secțiunea ta de mai jos. Pentru agenți AI: **§12**. |

---

## 1. Harta livrabilelor noastre (ce poate fi consumat)

Toate căile sunt relative la rădăcina repo-ului.

| Cale | Ce este | Cine îl consumă | Stare |
|---|---|---|---|
| `data-analysis/raport/raport.md` | Raportul v0.3: rezumat cu 10 concluzii, cap. 1–3 și 5–6 complete, cap. 4 „de completat (E4)”, 12 figuri, 12 tabele | marketing, prezentare, evaluare, toți cititorii | 🟡 v0.3 (lipsește cap. 4) |
| `data-analysis/raport/grafice/fig01…fig12*.png` + `index-figuri.md` | Cele 12 figuri (200 dpi) + indexul lor | marketing, prezentare, raport | gata |
| `data-analysis/raport/tabele/01…12_*.md` | Cele 12 tabele din raport (identice cu blocurile din `raport.md`) | raport, QA | gata |
| `data-analysis/raport/cifre-cheie.json` | Toate cifrele citate + `meta.sha256_surse` (amprente SHA-256 ale fișierelor sursă) | QA, verificator, marketing (trasabilitate) | gata |
| `data-analysis/raport/mesaje/catre-frontend.md` | Mesajul de predare pentru frontend (6 puncte + update E5) | frontend | gata |
| `data-analysis/raport/mesaje/catre-qa.md` | Mesajul de predare pentru QA (5 firme cu CUI-uri + valori) | QA | gata |
| `data-analysis/documentatie/dictionar-date.md` | Dicționarul v1.2: fiecare fișier din `date/output/` cu coloane (nume, tip, unitate, explicație, exemplu), formule, limite, întrebări pentru T, mapare DB/API/frontend, checklist QA | **toți** | gata |
| `data-analysis/documentatie/README-data.md` | Contractul și board-ul echipei; §7 metodologie, §9 contract de date, §12 board | toți | actualizat (E6 v0.3) |
| `data-analysis/documentatie/surse.md` | Proveniența datelor, linkuri, decizii | toți | sursă (E1/E5) |
| `data-analysis/documentatie/specificatie-indicator_local.md` | Specificația E5 pentru `indicator_local` (formulă, prag D3 = 100) | backend, frontend, QA | sursă (E5) |
| `data-analysis/scripts/genereaza_grafice.py` | Generator: citește `date/output/` → 12 grafice + 12 tabele + `cifre-cheie.json` + actualizează tabelele din raport | R, QA, regenerare | gata |
| `data-analysis/scripts/verifica_raport.py` | Verificator determinist (178 de verificări): tabele, figuri, SHA-256, cifre în text, cap. 4 fără cifre | R, QA | gata |
| `data-analysis/date/output/*` | Datele sursă E2 + E3 + E5 (read-only; vezi §4) | backend, frontend, raport, generator | E2, E3, E5 livrate; **E4 lipsă** |

**Nu se editează niciodată manual:** `raport/grafice/*.png`, `raport/tabele/*.md`, `raport/cifre-cheie.json` — se
regenerează cu `genereaza_grafice.py`. `raport/raport.md` se editează doar pentru text și marcaje; tabelele dintre
`<!-- tabel:... -->` și `<!-- /tabel -->` sunt rescrise de generator.

---

## 2. Cine depinde de ce — matricea de integrare

| Consumator | Are nevoie de | Fișiere / secțiuni | Ce trebuie să facă    | Stare |
|---|---|---|---|---|
| **Backend (DB + API)** | denumiri, tipuri, reguli de calcul, valori lipsă, perimetre, maparea câmp → API; datele pentru `/opportunities` și clasamentul orașelor | `dictionar-date.md` §2.8–§2.13, §4, §7; `README-data.md` §9; `specificatie-indicator_local.md`; `date/output/indicator_local__2025__v1.csv/.json`, `clasament_orase__2025__v1.csv/.json`, `recensamant__populatie_municipii__2021__v1.csv`, `frontend__firme_judet_galati__2020_2025__v1.json` | încarcă fișierele într-un tabel separat **fără să recalculeze**; expune `/opportunities` și o rută pentru orașe; traduce snake_case → camelCase o singură dată în `app/schemas/`; aliniază contractul cu frontend-ul | datele E5 sunt livrate; rutele și paginile lipsesc |
| **Frontend** | `CompanyDetail` gata de folosit; numele câmpurilor; ce afișează pentru valori lipsă; texte și reguli de formulare; datele pentru pagina „Ce lipsește în Galați” | `date/output/frontend__firme_judet_galati__2020_2025__v1.json`, `indicator_local__2025__v1.json`, `clasament_orase__2025__v1.json`, `dictionar-date.md` §2.8/§2.11/§2.13 + §7, `raport/mesaje/catre-frontend.md`, `raport/raport.md` cap. 3 și 5 | folosește JSON-urile ca atare; aliniază numele câmpurilor cu backend-ul; afișează „fără date” pentru `null`; pune notele și textele cerute | fișierul `CompanyDetail` e livrat; pagina `/opportunities` lipsește; `sector`/`options` de aliniat |
| **QA** | checklist de verificare, valori de control, SHA-256, 5 firme de verificat manual | `dictionar-date.md` §8 + §6, `raport/mesaje/catre-qa.md`, `raport/cifre-cheie.json`, `scripts/verifica_raport.py` | rulează verificatorul; verifică cele 5 firme în sursa MF; verifică checklist-ul E5; raportează CUI + câmpul dacă diferă | checklist disponibil |
| **Marketing / prezentare** | concluzii cu cifre, grafice, tabele, sursa de citat, limite de limbaj | `raport/raport.md` (Rezumat executiv 1–10, cap. 3, 5), `raport/grafice/`, `dictionar-date.md` §5 | folosește concluziile 1–10 cu referința la tabel/figură; citează sursa; nu publica cap. 4; nu transforma scorul provizoriu în recomandare | disponibil pentru cap. 1–3 și 5; cap. 4 blocat de E4 |
| **Producători de date din Data Analysis (T, A, E, F)** | formatul documentat al fișierelor lor, așteptările noastre de nume/coloane | `dictionar-date.md` §1–§2, §6 (întrebări), `README-data.md` §9, §12 | orice schimbare în `date/output/` se face ca versiune nouă + anunț către R; nu redenumesc coloane fără să actualizeze dicționarul | E3 și E5 livrate; **E4 lipsă** |
| **Cititorul repo-ului (GitHub)** | tot ce e mai sus, fără context intern | branch-ul `data-analysis` | — | staged local; încă necomis |

---

## 3. De ce depindem noi (intrări și status)

| Intrare | Producător | Fișier / contract | Status | Ce se întâmplă când lipsește / se schimbă |
|---|---|---|---|---|
| E3 — finante 2020–2025, topuri, agregate, bănci | T | `mf__evolutie__2020_2025__v1.csv`, `mf__evolutie_diviziuni__2020_2025__v1.csv`, `mf__agregat_diviziuni__2025__v1.csv`, `mf__top_profit__2025__v1.csv`, `mf__top_profit__2020_2024__v1.csv`, `mf__top_banci__2020_2025__v1.csv` | livrat (16.12.2026) | dacă se schimbă conținutul/coloanele: rulează din nou generatorul; SHA-256 din `cifre-cheie.json` va semnala diferența până la regenerare. Băncile (`mf__top_banci`) rămân în afara raportului E6 |
| E2 — curățare, nomenclatoare, stări | A | `caen_nomenclator_v1.csv` (Rev.2 + Rev.3, 1.441 rânduri), `stare_mapare_v1.csv` (11 rânduri), `siruta__nepotriviri_localitati__2025__v1.csv` (282 rânduri) și `siruta__nepotriviri_localitati__2020_2025__v2.csv` (1.326 rânduri; corecturile sigure aplicate în setul curățat v2 din `date/staging/`) | livrat (16.12.2026) | dicționar §2.14–§2.17; `sector` din frontend JSON folosește numele curățate; `stare_sursa → stare` se aplică la backend |
| E5 — indicator local, stabilitate, evoluție gap, clasament orașe, populație | F | `indicator_local__2025__v1.csv/.json`, `indicator_local__stabilitate__2025__v1.csv`, `indicator_local__evolutie__2020_2025__v1.csv`, `clasament_orase__2025__v1.csv/.json`, `recensamant__populatie_municipii__2021__v1.csv` | livrat (16.12.2026); prag D3 = 100 | capitolele 3 și 5 și tabelele 9–12 se regenerează din acestea |
| Fișier frontend (`CompanyDetail`) | F / Data Analysis | `frontend__firme_judet_galati__2020_2025__v1.json` | livrat (21.400 firme, 95.726 bilanțuri) | frontend-ul îl poate folosi direct; noi îl citim doar pentru numele diviziunilor (`sector`) |
| E4 — forța de muncă (INS TEMPO / ANOFM) | E | `date/output/ins__forta_munca__2025__v1.csv` (**nu există pe niciun branch**) | ⬜ lipsă | **capitolul 4 rămâne „de completat”, fără cifre**; nu se inventează; când apare, se completează cap. 4 și se ridică interdicția din §7/§6 |
| Răspunsuri T la dicționar §6 | T | întrebările 1–17 din `dictionar-date.md` §6 | deschise: #1–#3, #6–#8, #10–#17 (mai ales #1 `nr_salariati=0`, #15–#17 E5); **rezolvate: #4 nomenclator, #5 stări, #9 bănci** | rămân documentate ca întrebări; nu ghicim |
| Contractul backend / API | backend | `backend/docs/api-contract.md`, `backend/app/schemas/firma.py`, `docs/mapare-date.md` | parțial: schema `CompanyOut/DomainOut/StatisticsOut` există; rutele reale încă nu pe branch-ul `data-analysis`; `/opportunities` e prevăzut | câmpurile din §5 sunt propuneri până la confirmarea backend-ului |
| Validare ETL backend (E1) | T + backend | `validare__etl_backend__2025__v2.csv/.json` | 918.334 firme, 0 diferențe la cifre; 3.101 localități („Tîrgu Mureș”) + 19 județe rămase; PR #13–#15 + #16 integrate | diferențele rămase sunt de scriere/curățenie; de urmărit decizia pe localități (SIRUTA) și importul în DB |

**Dependențe în lanț (din `README-data.md` §12):** E3 ← E1; E2 ← E1; E5 ← E2 + E4; **E6 ← E3 + E5**. Noi nu calculăm
indicatori E3/E5; doar documentăm, verificăm și raportăm.

---

## 4. Contractul de date pe care se sprijină integrarea

Toate fișierele sunt în `data-analysis/date/output/`, UTF-8, separator `,`, linii `\n`; convenții: **câmp gol = lipsă,
niciodată `0`**; sumele sunt în **lei (RON)** întregi, lei curenți; codurile CAEN sunt text (`01`, nu `1`).

### 4.1 `indicator_local__2025__v1.csv` + `.json` (E5, 2025)

**704 rânduri = 8 municipii × 88 diviziuni CAEN (2 cifre).** Cheia: `(localitate, cod_caen)`. Orașe: Galați, Iași,
Constanța, Brăila, Bacău, Craiova, Cluj-Napoca, Timișoara. `.json` = aceleași rânduri, numere ca număr.

| Câmp | Tip | Sens / regulă |
|---|---|---|
| `localitate` | text | municipiul |
| `cod_caen` | text(2) | diviziunea CAEN (2 cifre) |
| `nr_firme` | int | firme active cu CA > 0, sediul social în municipiu, în diviziune; `0` e real |
| `firme_la_1000_locuitori` | number | `nr_firme / populatie × 1000`; populația = RPL 2021 (constantă) |
| `benchmark` | number | media densităților celorlalte 7 orașe |
| `benchmark_mediana` | number | mediana densităților celorlalte 7 orașe |
| `gap` | number | `benchmark − firme_la_1000_locuitori` (poate fi negativ) |
| `scor_oportunitate` | number 0–1 \| null | `max(gap,0)/benchmark × max(marja_mediana,0)`, **normalizat pe municipiu** (maximul fiecărui oraș = 1,00); `0.0` când gap ≤ 0; **gol (`null`)** când `in_clasament = nu`; **NU se compară între orașe** |
| `incredere` | text | `ridicata` (volum ≥ 500 firme în cele 7 orașe), `medie` (100–499), `scazuta` (< 100 sau diviziunea e 45/46/47/95) |
| `marja_mediana` | number (fracție) | mediana marjelor nete ale firmelor din diviziune, **nivel național** (din agregatul 2025) |
| `firme_orase_comparatie` | int | firmele din diviziune în cele 7 orașe de comparație (volumul) |
| `in_clasament` | `da`/`nu` | `da` dacă `firme_orase_comparatie ≥ 100` (D3), `benchmark > 0` și `marja_mediana` există |
| `afectata_rev3` | `da`/`nu` | diviziune din 45, 46, 47, 95 (CAEN Rev.2 + Rev.3 în 2025) |

**Invariantă importantă:** la rândurile `in_clasament = nu`, `benchmark`, `gap`, `incredere`, `marja_mediana` și
`benchmark_mediana` **rămân calculate**; doar `scor_oportunitate` e gol. La cele `in_clasament = da`, scorul e prezent
(poate fi `0.0`). Pragul D3 = 100 este deja aplicat în date — backend-ul **nu** trebuie să-l re-aplice altfel.

**Valori de control** (Galați, 2025):

| cod | nr_firme | firme/1.000 loc. | benchmark | gap | marjă med. | scor | încredere | firme orașe comp. |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 62 | 277 | 1,2715 | 3,5521 | 2,2806 | 0,5419 | 1,0000 | ridicata | 6.477 |
| 70 | 140 | 0,6426 | 1,3447 | 0,702 | 0,2841 | 0,4263 | ridicata | 2.315 |
| 69 | 174 | 0,7987 | 1,2578 | 0,459 | 0,3741 | 0,3924 | ridicata | 2.135 |
| 73 | 119 | 0,5462 | 1,1184 | 0,5722 | 0,2397 | 0,3525 | ridicata | 1.948 |
| 59 | 23 | 0,1056 | 0,2169 | 0,1113 | 0,2283 | 0,3367 | medie | 385 |
| 86 | 428 | 1,9646 | 3,7738 | 1,8092 | 0,2335 | 0,3217 | ridicata | 6.313 |
| 72 | 9 | 0,0413 | 0,1087 | 0,0674 | 0,1778 | 0,3169 | medie | 196 |
| 58 | 24 | 0,1102 | 0,2837 | 0,1735 | 0,1764 | 0,3101 | ridicata | 509 |
| 71 | 305 | 1,4000 | 2,4620 | 1,0619 | 0,2425 | 0,3006 | ridicata | 4.259 |
| 68 | 312 | 1,4322 | 2,8690 | 1,4369 | 0,2007 | 0,2889 | ridicata | 4.910 |

*(Sursa canonică a cifrelor rotunjite: `raport/tabele/09_top_oportunitati_galati.md`; nu copia valori de aici fără să verifici față de CSV.)*

**Rezumatul anului:** pentru Galați, 88 de diviziuni evaluate, 54 `in_clasament = da`, 47 cu scor > 0, 33 `ridicata`,
17 `medie`, 4 `scazuta` (45, 46, 47, 95); 7 rânduri în clasament au scor `0`. Top 10 după scor: **62, 70, 69, 73, 59,
86, 72, 58, 71, 68**. Stabile în toate variantele: **70, 69, 73, 86, 68**; 62 e locul 1 la bază (media celor 7 orașe) dar
locul 16 la orașele similare; 72 iese din top 10 la orașe similare.

### 4.2 `indicator_local__stabilitate__2025__v1.csv`

**16 rânduri = diviziuni candidate** (top 10 bază + cele care intră în top 10 în vreo variantă). Cheie: `cod_caen`.
Variantele: `loc_baza` (media celor 7 orașe), `loc_mediana`, `loc_fara_cluj`, `loc_orase_similare` (Bacău, Brăila,
Constanța, Craiova), `loc_gap_absolut`. `stabil = da` ⇔ `variante_in_top10 = 5`. `loc_orase_similare` poate fi gol
(ex. 72) când diviziunea iese din top 10 acolo. `afectata_rev3` ca mai sus. Valoare de control: rândul 70 = (2, 3, 2,
4, 5, 5, da); rândul 62 = (1, 1, 1, 16, 1, 4, nu).

### 4.3 `indicator_local__evolutie__2020_2025__v1.csv`

**516 rânduri = 6 ani (2020–2025) × 86 diviziuni**, doar `localitate = Galați`. Cheie: `(an_fiscal, cod_caen)`.
Perimetru: firme cu CA > 0 și rezultat raportat, **orice stare** (ca seria 2020–2025, nu doar active). Câmpuri:
`nr_firme`, `firme_la_1000_locuitori`, `benchmark`, `benchmark_mediana`, `gap`, `gap_relativ` (= `gap / benchmark`,
fracție; 0,6491 = 64,9% sub benchmark), `firme_orase_comparatie`, `stabil_top_2025` (`da`/`nu`), `comparabil`
(`nu` doar pentru 45/46/47/95 în 2025). **Nu confunda cu `indicator_local__2025__v1`:** aici 2025 are toate firmele cu
bilanț (ex. la 62: gap relativ 64,9%), acolo doar firmele active (64,2%). Valorile anuale se folosesc pentru tendință.

### 4.4 `clasament_orase__2025__v1.csv` + `.json` (E5 / R6, 2025)

**8 rânduri = municipiile** (Galați + 7 benchmark). Cheie: `localitate`. Toate criteriile au **pondere egală**; fiecare
criteriu dă un loc 1–8 (1 = cel mai bun; egalitate = același loc); `rang_mediu` = media celor 7 locuri; `loc_final` = 1 +
câte orașe au rang mediu mai mic. Câmpuri:

| Câmp | Tip | Sens |
|---|---|---|
| `localitate`, `judet` | text | municipiul, județul |
| `populatie` | int | populația rezidentă RPL 2021 (constantă pentru toate cifrele „pe locuitor”) |
| `nr_firme` | int | firme active cu CA > 0, după sediul social |
| `nr_firme_cu_rezultat`, `nr_firme_cu_salariati` | int | dintre ele, cu rezultat net / cu salariați raportați |
| `firme_la_1000_locuitori` | number | `nr_firme / populatie × 1000` |
| `cifra_afaceri_pe_locuitor` | int lei | `Σ cifra_afaceri / populatie` |
| `profit_net_pe_locuitor` | int lei | `Σ profit_net / populatie` |
| `pondere_profitabile` | fracție | firme cu profit net > 0 / firme cu rezultat |
| `marja_mediana` | fracție | mediana marjelor nete ale firmelor din oraș |
| `salariati_la_1000_locuitori` | number | `Σ nr_salariati (firmele care raportează) / populatie × 1000` — **din bilanțuri, nu INS** |
| `diversitate_domenii` | number 0–1 | Shannon pe diviziuni CAEN / `ln(nr_diviziuni)` |
| `nr_diviziuni` | int | diviziuni CAEN prezente în oraș |
| `loc_<criteriu>` (7 coloane) | int 1–8 | locul la fiecare criteriu: `firme_la_1000_locuitori`, `cifra_afaceri_pe_locuitor`, `profit_net_pe_locuitor`, `pondere_profitabile`, `marja_mediana`, `salariati_la_1000_locuitori`, `diversitate_domenii` |
| `rang_mediu` | number | media celor 7 locuri |
| `loc_final` | int 1–8 | locul final |

**Ordinea finală:** 1 Cluj-Napoca (2,29), 2 Timișoara (2,86), 3 Bacău (3,00), 4 Iași (4,14), 5 Constanța (4,71),
6 Craiova (5,29), **7 Galați (6,29)**, 8 Brăila (7,43). **Galați:** 8.508 firme, 217.851 locuitori, 39,0542 firme/1.000
loc., 119.882 lei CA/loc, 8.334 lei profit/loc, 71,74% profitabile, 6,90% marjă mediană, 222,5282 salariați/1.000 loc.,
diversitate 0,7837 (76 diviziuni); locuri: 7, 7, 6, 6, 7, 7, 4. **Cluj-Napoca:** 26.063 firme, 90,9392 firme/1.000 loc.,
323.595 lei CA/loc, 30.572 lei profit/loc, 482,704 salariați/1.000 loc., diversitate 0,7728 (loc 6).

### 4.5 `recensamant__populatie_municipii__2021__v1.csv`

**8 rânduri** (un municipiu pe rând): `localitate`, `judet`, `populatie` (int), `sursa` (text: INS, RPL 2021, Tabel 1.22,
populația rezidentă la 1 decembrie 2021). Galați = **217.851**. Este sursa populației pentru toate cifrele „pe locuitor”.

### 4.6 `frontend__firme_judet_galati__2020_2025__v1.json` (pentru frontend)

**Listă de 21.400 de obiecte** (o firmă = un obiect), cu **95.726 de bilanțuri** în `reports`, **169 localități**,
**144 firme fără adresă**. Perimetru: toate firmele din județul Galați cu cel puțin un bilanț 2020–2025, indiferent de
stare și de CA. **Nu se folosește la calculele din raport** (doar la etichetele cu nume de diviziuni și de frontend).

```json
{
  "id": 1109112,
  "name": "NAZAR-TRANS SRL",
  "cui": "1109112",
  "city": "Tecuci",
  "address": "Str. Muzei nr. 15, Tecuci",
  "caen": "4752",
  "sector": "Comerț cu amănuntul",
  "reports": [
    {"year": 2020, "revenue": 1319054, "profit": 111239, "employees": 3}
  ]
}
```

- `id` = CUI (int) — cheia din rutele frontend; `cui` = CUI ca string; `reports` e în ordine cronologică;
  `revenue`, `profit`, `employees` pot fi `null` (lipsă) — **a se afișa „fără date”, nu `0`**;
- `sector` = denumirea diviziunii CAEN (2 cifre), nomenclator Rev.3 (diviziunea 45 ia denumirea din Rev.2, decizia din
  `surse.md`); acoperă 80 de diviziuni; este și sursa numelor folosite în tabelele 9–11 și figurile 10–11 din raport;
- nicio firmă nu are `name` lipsă; 144 nu au `address` (`null`).

### 4.7 Documente normative pentru orice integrare

- **`documentatie/dictionar-date.md` v1.3** — sursa de adevăr pentru sensul fiecărei coloane (toate fișierele, E2 + E3 + E5).
- **`raport/cifre-cheie.json`** — toate cifrele citate în raport + `meta.sha256_surse` pentru fișierele sursă. Nu edita
  manual; se regenerează. Dacă SHA diferă de fișier, datele s-au schimbat după generare.
- **`raport/raport.md` v0.3** — textul și tabelele; cap. 4 este singurul „de completat” și nu are voie să conțină cifre.

### 4.7b Alte fișiere E2/E3 livrate (16.12.2026)

| Fișier | Rol | De știut |
|---|---|---|
| `caen_nomenclator_v1.csv` | numele CAEN Rev.2 + Rev.3 (diviziuni și clase), cu `schimbare_rev2_rev3` | 1.441 rânduri; 45 există doar în Rev.2; denumirile păstrează greșelile de tipar din sursă (etichetele noastre folosesc `sector` din frontend JSON, forma curățată) |
| `stare_mapare_v1.csv` | `stare_sursa → stare` (`activa` / `suspendata` / `radiata` / `necunoscut`) | 11 rânduri; de aplicat la încărcarea în backend; topurile păstrează `stare_sursa` |
| `mf__top_banci__2020_2025__v1.csv` | topul băncilor 2020–2025 (398 rânduri) | **nu** intră în topurile/rapoartele E6; profit din `I17`; CA doar din 2024; BRD lipsește din sursa 2021 |
| `siruta__nepotriviri_localitati__2025__v1.csv` | 282 nepotriviri de localități (scriere / grafie veche / lipsă) pentru 2025 | necorectat; `propunere_siruta` e sugestie |
| `siruta__nepotriviri_localitati__2020_2025__v2.csv` | 1.326 denumiri nepotrivite, toate județele, 2020–2025; coloane noi `corectura_sigura`, `localitate_corectata` | corecturile sigure se aplică doar în setul curățat v2 (`date/staging/`, cu `localitate_originala`); nu retrage v1 |
| `validare__etl_backend__2025__v2.csv/.json` | validarea curentă ETL vs set derivat 2025 | 3.120 diferențe rămase = 3.101 `localitate` (Tîrgu Mureș) + 19 `judet`; cifrele, CAEN, marja, denumirile: 0 diferențe; top 50 identic |

---

## 5. Integrare Backend (DB + API) — cum te cuplezi la noi

### 5.1 Ce trebuie să faci (pe scurt)

1. **Încarcă** `indicator_local__2025__v1.csv` (sau `.json`) într-un tabel separat `indicator_local` — **fără să
   recalculezi** valorile. La fel `clasament_orase__2025__v1.csv/.json` și `recensamant__populatie_municipii__2021__v1.csv`.
2. **Păstrează convenția**: snake_case în DB/ETL (ca sursa), camelCase doar la ieșirea API, prin `alias_generator` din
   `app/schemas/firma.py`; traducerea se face o singură dată, în backend.
3. **Expune `/opportunities`** cu parametrii `localitate` și `an` (contractul țintă din `backend/docs/api-contract.md`),
   folosind mapa din §5.2. Răspunsul trebuie să includă `confidence` + `companiesCount` (deja în date).
4. **Expune o rută pentru clasamentul orașelor** (nu există încă; propunere: `GET /cities/ranking?year=2025`) cu
   câmpurile din §4.4; nu inventa un câmp „rank” agregat în afara `loc_final`/`rang_mediu`.
5. **Adaugă `/options`** (ani, orașe, domenii) sau derivează-l în frontend; lipsește în API azi.
6. **Ține minte ce e nul vs zero**: `scor_oportunitate = null` ⇔ `in_clasament = nu`; `0.0` este un scor real (gap ≤ 0).
   Nu transforma `null` în `0` la API. Populația lipsă nu există în acest set.
7. **Nu amesteca normalizarea**: `scor_oportunitate` este normalizat **pe municipiu** (maximul fiecărui oraș = 1,00).
   Dacă vrei un scor comparabil între orașe, expune separat scorul brut (`gap/benchmark × marja_mediana`) sau cere
   decizia echipei — nu elimina normalizarea din câmpul existent.

### 5.2 Mapare câmp Data Analysis → API (`/opportunities`)

Contractul țintă din `backend/docs/api-contract.md` are deja: `caenDivision`, `domain`, `companiesPer1000`, `benchmark`,
`gap`, `opportunityScore`, `confidence`, `companiesCount`. Corespondența din datele noastre:

| Câmp Data Analysis | API propus / existent | Observație |
|---|---|---|
| `localitate` | parametru `localitate` (query) + `city` în răspuns (opțional) | query: `?localitate=Galați&an=2025` |
| `cod_caen` | `caenDivision` | text 2 cifre |
| `—` | `domain` | denumirea secțiunii CAEN (sau numele diviziunii din `sector`) — **de confirmat cu frontend/backend**; nu se inventează |
| `firme_la_1000_locuitori` | `companiesPer1000` | number |
| `benchmark` | `benchmark` | number |
| `gap` | `gap` | number |
| `scor_oportunitate` | `opportunityScore` | number 0–1 \| **null**; normalizat pe municipiu; **nu se compară între orașe** |
| `incredere` | `confidence` | `scazuta` / `medie` / `ridicata` |
| `nr_firme` | `companiesCount` | int |
| `firme_orase_comparatie` | `benchmarkCompaniesCount` *(propus)* | int — volumul; obligatoriu pentru a înțelege încrederea |
| `marja_mediana` | `industryMedianMargin` *(propus)* | fracție 0–1; mediana națională a diviziunii |
| `benchmark_mediana` | `benchmarkMedian` *(propus)* | number |
| `in_clasament` | `inClass` *(propus)* | `da`/`nu` (boolean în API, de confirmat) |
| `afectata_rev3` | `affectedByRev3` *(propus)* | boolean |
| `an_fiscal` / `an` | `year` | 2025 |
| join cu `stabilitate` după `cod_caen` | `stable` *(propus)* | boolean; opțional în `/opportunities` |

**Exemplu de răspuns pentru Galați (62):**

```json
{
  "caenDivision": "62",
  "companiesPer1000": 1.2715,
  "benchmark": 3.5521,
  "gap": 2.2806,
  "opportunityScore": 1.0,
  "confidence": "ridicata",
  "companiesCount": 277,
  "benchmarkCompaniesCount": 6477,
  "industryMedianMargin": 0.5419,
  "benchmarkMedian": 2.1141,
  "inClass": true,
  "affectedByRev3": false,
  "year": 2025
}
```

**Reguli de filtrare recomandate:** pentru pagina „Ce lipsește în Galați” întoarce doar `in_clasament = da` (sau
întoarce toate rândurile cu `inClass` și lasă filtrarea în frontend, dar documentează), sortate descrescător după
`scor_oportunitate`, cu `cod_caen` ca departajare. Nu include rândurile cu `scor_oportunitate = null` ca `0`.
**Nu expune** `scor_oportunitate` fără context de oraș: fie păstrezi `city` în răspuns, fie documentezi clar că e
normalizat pe oraș.

**Clasament orașe — propunere de răspuns (`GET /cities/ranking?year=2025`):** listă cu câmpurile din §4.4, în ordinea
`loc_final`; inclusiv `localitate`, `populatie`, `loc_final`, `rang_mediu`, cei 7 indicatori și cei 7 `loc_*`.
Nu adăuga câmpuri calculate în alt mod (ex. altă medie ponderată) fără decizia echipei.

**Decizii D1–D6 (detalii în dicționar §7):** D1 = RON, lei întregi (confirmat de date; așteptăm confirmare formală
backend); D2 = definiția „firmă profitabilă” (deschisă; datele folosesc `profit_net > 0`); **D3 = 100 de firme** (stabilit
prin specificația E5, aplicat în `in_clasament`); D4 = adresă: E3 nu are, `frontend__…json` are adresă completă în afară
de 144 firme; D6 = 2020–2024 Rev.2, 2025 amestec Rev.2 + Rev.3 (45/46/47/95 marcate `afectata_rev3`).

**Teste minime de acceptare pentru backend:** 704 rânduri în `indicator_local`; 8 × 88; 54 `in_clasament = da` pentru
Galați; top 10-ul din §4.1 (62, 70, 69, 73, 59, 86, 72, 58, 71, 68); Galați 62 are `companiesCount = 277`,
`opportunityScore = 1.0`, `confidence = "ridicata"`; `/opportunities?localitate=Galați` întoarce 10 rânduri dacă filtrezi top 10 după scor,
54 dacă filtrezi `in_clasament = da`, sau 88 dacă întorci tot (cu `null` păstrat); `/cities/ranking` are 8 rânduri, Cluj-Napoca 1,
Galați 7 (rang mediu 6.29). Verifică și că sumele/cifrele coincid cu `cifre-cheie.json` (nu edita valorile).

---

## 6. Integrare Frontend — ce afișezi și cum formulezi

### 6.1 Fișiere și rute

- **`frontend__firme_judet_galati__2020_2025__v1.json`** corespunde exact tipurilor `CompanyDetail` / `Report` din
  `frontend/src/api.ts` (id, name, cui, city, address, caen, sector, reports[{year, revenue, profit, employees}]).
  Poți porni pagina de firme din el fără API (mock local). Are 21.400 firme și 95.726 bilanțuri; 144 fără adresă.
- **`indicator_local__2025__v1.json`** → pagina „Ce lipsește în Galați”; **`clasament_orase__2025__v1.json`** → pagina
  de comparație a orașelor (ambele lipsesc din frontend azi).
- Contractul API real nu are încă `/opportunities` și nici ruta de orașe; folosește JSON-urile până se aliniază
  backend-ul (mesajul `mesaje/catre-frontend.md`).

### 6.2 Reguli de afișare (obligatorii)

1. **`sector` = denumirea diviziunii CAEN (2 cifre)** — folosește `sector` din JSON-ul pentru frontend (nume reale,
   Rev.3; 45 din Rev.2). Nu afișa secțiunea mare în locul diviziunii și nu inventa nume.
2. **Lipsa nu e zero:** `employees`, `revenue`, `profit`, `address` pot fi `null` → afișează **„fără date”**, nu `0`.
3. **Liberty Galați (CUI 1639739)** nu are bilanț pe 2025 → pune o notă lângă grafice/evoluții; comparațiile 2024 → 2025
   se fac pe seria fără Liberty. În topuri afișează doar firma activă (perimetrul din fișier).
4. **Numele câmpurilor diferă azi** între frontend și API: `year` vs `an`, `profit` vs `netProfit`, `profit:desc` vs
   `sort=-net_profit`, `reports/history` lipsă în API, `/options` lipsă. Orice traducere se face o singură dată, în
   backend (`app/schemas/`); frontend-ul nu trebuie să hardcodeze două seturi de nume.
5. **Text și context:**
   - „județul Galați” când cifrele sunt pe județ; „municipiul Galați” când sunt pe oraș (cap. 3 și 5 din raport sunt
     pe municipiu, restul pe județ);
   - la `indicator_local` scrie **„oportunitate provizorie”** — scorul nu include forța de muncă (E4) și e normalizat
     pe oraș; nu sugera compararea scorurilor între orașe și nu-l prezenta ca recomandare de investiție;
   - diviziunile 45/46/47/95 (†) nu se compară 2024 vs 2025;
   - topul după marjă nu se afișează fără excluderea `marja_atipica = da` (ex. UNIFARM, marjă 364,4%);
   - sumele sunt în lei; nu amesteca marja agregată cu marja mediană.
6. **Pagina „Ce lipsește în Galați”** — folosește topul din `indicator_local`: 62 (1,00), 70 (0,43), 69 (0,39), 73 (0,35),
   59 (0,34), 86 (0,32), 72 (0,32), 58 (0,31), 71 (0,30), 68 (0,29); marchează 62 ca „neprostabil/instabil la orașe
   similare” (locul 16) și afișează cele 5 diviziuni stabile (70, 69, 73, 86, 68) cu `incredere`;
   pentru 62, gap-ul 2,28 firme/1.000 loc. ≈ 497 de firme lipsă la populația actuală. Dacă afișezi toate cele 88 de
   rânduri, filtrează `in_clasament = da` sau arată explicit `in_clasament = nu` ca „sub prag”.
7. **Comparație orașe** — afișează cele 7 criterii cu locuri 1–8, `rang_mediu` și `loc_final`; nota că cifrele pe
   locuitor sunt influențate de sediile firmelor mari (Bacău/Craiova) și că salariații vin din bilanțuri, nu din INS.
8. **Nu modifica** fișierele din `date/output/`; dacă vrei câmpuri noi, cere-le ca versiune nouă (`v2`) în echipa Data
   Analysis. Mesajul complet pentru frontend: `data-analysis/raport/mesaje/catre-frontend.md`.

---

## 7. Integrare QA — cum verifici

1. Rulează din rădăcina repo-ului (`.venv` există; vezi `scripts/requirements.txt`):

   ```bash
   .venv/Scripts/python data-analysis/scripts/genereaza_grafice.py   # 12 grafice + 12 tabele + cifre-cheie.json
   .venv/Scripts/python data-analysis/scripts/verifica_raport.py    # 178 verificări, exit 0
   ```
   Rezultat așteptat: `Grafice: 12`, `Tabele: 12`, `Raportul e consistent: toate verificările au trecut.` (exit 0).
2. Verifică manual **cele 5 firme** din `raport/mesaje/catre-qa.md` în sursa MF (`web_bl_bs_sl_an2025.txt`, câmpurile
   `I13`, `I18`, `I19`, `I20`): ARCADA (5437520), NEXT ENERGY PARTNERS (29156777), ARABESQUE (5340801), SANTIERUL
   NAVAL DAMEN GALAȚI (1651643), CHORUS RESEARCH ENGINEERING DISTRIBUTION (13808750) — cu valorile noastre din mesaj.
3. Rulează checklist-ul din `dictionar-date.md` §8 (extins cu E5): `indicator_local` 704 rânduri, 8 × 88; prag D3 = 100;
   `scor_oportunitate` ∈ [0,1], maximul fiecărui municipiu = 1; top 10 și cele 5 stabile; `clasament_orase` 8 rânduri
   (Cluj-Napoca 1, Galați 7 la 6,29); `recensamant` 8 rânduri (Galați 217.851); `indicator_local__evolutie` 516 rânduri
   (comparabil = nu doar 45/46/47/95 în 2025); `frontend__...json` 21.400 firme / 95.726 bilanțuri / 144 fără adresă.
4. SHA-256: `verifica_raport.py` compară amprentele din `cifre-cheie.json` cu `date/output/`. Dacă un fișier sursă s-a
   schimbat după generare, verificatorul pică — nu forța trecerea; anunță R.
5. Verifică textul: fără „orașul Galați”, fără nume de persoane (doar inițiale), cap. 4 fără cifre, sumele în lei,
   diacritice cu virgulă.

Checklist complet: `dictionar-date.md` §8. Mesaj QA: `raport/mesaje/catre-qa.md`.

---

## 8. Marketing / prezentare — ce poți folosi și cum citezi

- Poți folosi **concluziile 1–10** din Rezumatul executiv (`raport/raport.md`) cu referința la tabelul/figura indicată.
  Format citare: `Sursa: GalaBizz · date/output/<fișier> · 2025, prelucrare echipa Data Analysis`.
- **Cifre disponibile:** capitolele 1–3 și 5 și 6 (național, județ Galați 2020–2025, topuri, oportunități municipiul
  Galați, clasamentul celor 8 orașe). **Capitolul 4 nu se publică** până la E4 (forța de muncă).
- **Nu** transforma scorul de oportunitate în „recomandare de afacere”: e provizoriu, fără forța de muncă, normalizat pe
  oraș și sensibil la benchmark (62 cade pe locul 16 la orașe similare). Formulează „oportunitate provizorie”, cu
  nuanța de stabilitate.
- **Nu** compara diviziunile 45/46/47/95 între 2024 și 2025; **nu** face top după marjă fără excluderea
  `marja_atipica = da`; **nu** publica nume de persoane fizice; **nu** promite „profit garantat”; **nu** trage concluzii
  cauzale din date descriptive; **nu** folosi cifre din eșantioane mici fără mențiune.
- Graficele sunt gata de folosit în `raport/grafice/` (PNG 200 dpi): fiecare are titlu cu concluzie, unitate și sursă.

---

## 9. Dacă lucrezi la datele sursă (T, A, E, F) — protocol de schimbare

1. **Nu edita fișierele existente în loc.** Orice corecție iese ca versiune nouă (`...__v2.csv`) sau, dacă e schimbare
   de conținut în același nume, anunță-ne **înainte** — generatorul citește nume exacte și coloane exacte.
2. **Anunță R (E6):** orice schimbare în `date/output/` (coloane noi/redenumite, rânduri, praguri) ne obligă să rulăm
   generatorul, verificatorul și să actualizăm dicționarul. Nu lăsa raportul cu SHA-256 vechi.
3. **Contractul minim E4** (când e gata): `date/output/ins__forta_munca__2025__v1.csv` cu salarii, șomaj, salariați și
   populație activă pe județe/orașe; până atunci cap. 4 rămâne fără cifre.
4. **Numele diviziunilor CAEN:** `sector` din `frontend__firme_judet_galati__2020_2025__v1.json` (Rev.3; 45 din Rev.2)
   acoperă 80 de diviziuni; dacă A livrează un nomenclator separat, anunță-ne ca să-l înlocuim în dicționar și în
   etichete.
5. **Rămân deschise** întrebările din `dictionar-date.md` §6 (T), în special #4 (nomenclator), #15–#17 (E5) și #1–#3
   (salariați zero/lipsă, `profit_net` parțial, denumiri lipsă). Nu completa prin presupuneri.

---

## 10. Verificare rapidă pentru oricine

```bash
# din rădăcina repo-ului
.venv/Scripts/python data-analysis/scripts/genereaza_grafice.py
.venv/Scripts/python data-analysis/scripts/verifica_raport.py
```

Rezultat așteptat (exit 0):

```
Grafice: 12 în .../data-analysis/raport/grafice
Tabele: 12 în .../data-analysis/raport/tabele
Cifre-cheie: .../data-analysis/raport/cifre-cheie.json
OK   tabele: 12 blocate în raport, identice cu tabele/*.md
OK   figuri: 12 referințe, 12 fișiere
OK   SHA-256: sursele corespund cifre-cheie.json
OK   cifre-cheie: 178 verificări în text
Raportul e consistent: toate verificările au trecut.
```

**Cifre de control (acceptanță):** 704 rânduri `indicator_local` (8 × 88); Galați 54 în clasament / 47 cu scor > 0 /
33 ridicata / 17 medie / 4 scazuta (45, 46, 47, 95); top 10 = 62, 70, 69, 73, 59, 86, 72, 58, 71, 68; scor 62 = 1,00;
gap 62 = 2,2806; stabile = 70, 69, 73, 86, 68; 62 loc 16 la orașe similare; 516 rânduri evoluție gap; 8 orașe, Cluj 1,
Galați 7 (rang mediu 6,29); populație Galați 217.851; 21.400 firme / 95.726 bilanțuri / 144 fără adresă în fișierul
frontend. Reproducerea „de la zero” a celor 26 de fișiere generate e deterministă (aceleași hashes).

---

## 11. Riscuri și întrebări deschise (nu le rezolva prin presupuneri)

| Tema | Ce e clar | Ce rămâne de decis / de primit |
|---|---|---|
| E4 forța de muncă | nu există fișier pe niciun branch | cap. 4 se scrie după `ins__forta_munca__2025__v1.csv`; nu publica cifre între timp |
| D2 „firmă profitabilă” | datele folosesc `profit_net > 0` | decizie echipă (M3 + data-analysis) |
| `/opportunities` | datele E5 sunt gata; contractul țintă în backend docs | backend: implementarea rutei; frontend: pagina; nume câmpuri de confirmat (`benchmarkCompaniesCount`, `industryMedianMargin`, `inClass`, `affectedByRev3` sunt propuneri) |
| `/options` | frontend îl cere; API nu-l are | de adăugat în API sau derivat în frontend |
| Nume câmpuri frontend/API | lista diferențelor în §6.2 și `mesaje/catre-frontend.md` | ședința de aliniere backend + frontend |
| Întrebările T | §6 din dicționar (17 întrebări); #4, #5, #9 rezolvate pe 16.12.2026 | răspunsuri; în special `nr_salariati = 0`, `populatie` viitoare, scorul normalizat |
| Validare ETL backend | v2: 0 diferențe la cifre; 3.101 localități + 19 județe rămase | decizia pe corecțiile de localități (SIRUTA) și importul în DB |
| Clasament orașe în API | CSV/JSON livrat; nu există rută/pagină | decizie dacă se expune și cum se numește |

---

## 12. PENTRU AGENȚI AI — brief executor

> **Citește mai întâi §0–§4 și fișierul `documentatie/dictionar-date.md` §7 (mapare) înainte să editezi ceva.**
> **Nu modifica** fișierele din `data-analysis/date/output/`; ele sunt sursa de adevăr și au SHA-256 în
> `data-analysis/raport/cifre-cheie.json`. Lucrezi pe repo-ul `GalaBizz`, branch-ul `data-analysis` (sau branch-ul tău
> de backend/frontend); repo-ul e public — folosește doar inițiale (T, A, E, F, R), nu nume de persoane.

### 12.1 Ce trebuie să știi în 30 de secunde

- Zona noastră = **E6 (R)**: raport, grafice, tabele, dicționar, `cifre-cheie.json`, mesaje, scripturi de generare și
  verificare. Datele E3/E5 sunt **intrări read-only** în `data-analysis/date/output/`.
- **Căi fixe** (relative la rădăcina repo): `data-analysis/date/output/indicator_local__2025__v1.csv` (704 rânduri, 8×88),
  `indicator_local__stabilitate__2025__v1.csv` (16), `indicator_local__evolutie__2020_2025__v1.csv` (516),
  `clasament_orase__2025__v1.csv` (8), `recensamant__populatie_municipii__2021__v1.csv` (8),
  `frontend__firme_judet_galati__2020_2025__v1.json` (21.400 firme / 95.726 bilanțuri); plus E2/E3:
  `caen_nomenclator_v1.csv` (1.441), `stare_mapare_v1.csv` (11), `siruta__nepotriviri_localitati__2025__v1.csv` (282),
  `mf__top_banci__2020_2025__v1.csv` (398, în afara raportului E6), `validare__etl_backend__2025__v2.csv/.json`.
- **Câmpuri cheie `indicator_local`:** `localitate, cod_caen, nr_firme, firme_la_1000_locuitori, benchmark, gap,
  scor_oportunitate, incredere, benchmark_mediana, marja_mediana, firme_orase_comparatie, in_clasament, afectata_rev3`.
- **Maparea API pentru `/opportunities`** e în §5.2 (`caenDivision=cod_caen`, `companiesPer1000=firme_la_1000_locuitori`, `benchmark=benchmark`, `gap=gap`,
  `opportunityScore=scor_oportunitate`, `confidence=incredere`, `companiesCount=nr_firme`; plus propuneri pentru restul).
- **Reguli absolute:** lipsă = `null`/câmp gol, niciodată `0` (0 real există și e diferit); scorul e **normalizat pe
  municipiu** (nu se compară între orașe); prag D3 = 100 e deja aplicat; nu recalcula indicatorii; nu inventa denumiri
  (folosește `sector` din JSON-ul frontend); 45/46/47/95 nu se compară 2024↔2025; E4 lipsește — nu inventa cifre pentru
  cap. 4.
- **Nu atinge** `frontend/` sau `backend/` dacă sarcina ta nu cere asta; nu face commit/push fără instrucțiune explicită
  de la owner (R / user). Nu edita manual `raport/grafice/*`, `raport/tabele/*`, `raport/cifre-cheie.json`.

### 12.2 Verificare obligatorie înainte și după orice modificare

```bash
# din rădăcina repo-ului (Windows, git-bash; .venv există deja)
.venv/Scripts/python data-analysis/scripts/verifica_raport.py
# trebuie: exit 0 și „Raportul e consistent: toate verificările au trecut.”
# dacă ai modificat scripturile noastre sau trebuie să regenerezi:
.venv/Scripts/python data-analysis/scripts/genereaza_grafice.py
.venv/Scripts/python data-analysis/scripts/verifica_raport.py
```

Assert-uri minime pe date (rulează-le înainte de a construi ceva peste ele):

```python
import csv, json, collections
out = "data-analysis/date/output/"
rows = list(csv.DictReader(open(out + "indicator_local__2025__v1.csv", encoding="utf-8")))
assert len(rows) == 704 and len({r["localitate"] for r in rows}) == 8
assert all(v == 88 for v in collections.Counter(r["localitate"] for r in rows).values())
gal = [r for r in rows if r["localitate"] == "Galați"]
assert sum(r["in_clasament"] == "da" for r in gal) == 54
assert sum(float(r["scor_oportunitate"] or 0) > 0 for r in gal) == 47
assert max(float(r["scor_oportunitate"]) for r in gal if r["scor_oportunitate"] != "") == 1.0
assert all(r["scor_oportunitate"] == "" for r in rows if r["in_clasament"] == "nu")
top = sorted([r for r in gal if r["scor_oportunitate"]], key=lambda r: (-float(r["scor_oportunitate"]), r["cod_caen"]))[:10]
assert [r["cod_caen"] for r in top] == ["62","70","69","73","59","86","72","58","71","68"]
assert top[0]["nr_firme"] == "277" and float(top[0]["gap"]) == 2.2806
stab = list(csv.DictReader(open(out + "indicator_local__stabilitate__2025__v1.csv", encoding="utf-8")))
assert {r["cod_caen"] for r in stab if r["stabil"] == "da"} == {"70","69","73","86","68"}
cl = list(csv.DictReader(open(out + "clasament_orase__2025__v1.csv", encoding="utf-8")))
assert [r["localitate"] for r in sorted(cl, key=lambda r: int(r["loc_final"]))][:1] == ["Cluj-Napoca"]
g = next(r for r in cl if r["localitate"] == "Galați")
assert (g["loc_final"], g["rang_mediu"], g["populatie"]) == ("7", "6.29", "217851")
d = json.load(open(out + "frontend__firme_judet_galati__2020_2025__v1.json", encoding="utf-8"))
assert len(d) == 21400 and sum(len(x["reports"]) for x in d) == 95726
assert sum(1 for x in d if not x.get("address")) == 144
```

### 12.3 Rețete de sarcini (fă exact atât cât cere sarcina)

**A. Backend: implementează `GET /opportunities?localitate=…&an=2025`.**
1. Citește `backend/docs/api-contract.md` §`GET /opportunities` și `backend/app/schemas/firma.py`; respectă stilul existent
   (`ApiModel`, camelCase prin alias_generator).
2. Încarcă `indicator_local__2025__v1.csv` într-un tabel nou (fără recalcul). Coloanele și tipurile: dicționar §2.8.
   Dacă tabelul există deja, verifică denumirile; nu redenumi sursa.
3. Construiește răspunsul conform §5.2. Păstrează `opportunityScore: null` pentru `in_clasament = nu`; filtrează după
   `localitate` și an; sortează descrescător după scor, apoi `cod_caen`. Includ obligatoriu `confidence` și
   `companiesCount`; adaugă și `benchmarkCompaniesCount`, `inClass`, `affectedByRev3` (propuse — confirmă cu owner-ul
   backend dacă schimbi numele).
4. Nu expune scorul fără context de oraș; documentează în răspuns/OpenAPI că e normalizat pe municipiu.
5. Testează: 62 (Galați) cu 277 / 1.2715 / 3.5521 / 2.2806 / 1.0 / ridicata / 6477; `localitate` necunoscut → listă
   goală sau 404 conform contractului; `an` altul → fără date (fișierul e doar 2025). Rulează `pytest`-ul backend-ului.
6. Opțional, dar necesar pentru pagină: adaugă `/cities/ranking` (sau echivalent) din §4.4 și `/options`.

**B. Frontend: pagina „Ce lipsește în Galați”.**
1. Folosește `indicator_local__2025__v1.json` (sau API-ul când există) filtrat pe `localitate === "Galați"` și
   `in_clasament === "da"`, sortat după `scor_oportunitate` desc. Notă: în JSON cheile sunt snake_case; dacă iei de la API
   vor fi camelCase — nu amesteca.
2. Fiecare rând: cod diviziune + denumire (`sector` din `frontend__…json` sau `domain` din API — confirmă), `scor`
   format „0,43”, `gap` cu 2 zecimale, `companiesCount`, `confidence`, `industryMedianMargin` ca procent.
3. Text obligatoriu: „oportunitate provizorie; fără forța de muncă (E4); scor normalizat pe municipiu — nu compara
   scoruri între orașe”. Marchează 62 ca instabil la orașe similare; afișează cele 5 stabile.
4. Tratează `null` ca „fără date”, nu `0`. Nu afișa rândurile cu `in_clasament = nu` în top, sau marchează-le clar.
5. Test manual: 62 primul (1,00), 70 al doilea (0,43); 10 rânduri în top; niciun `0` pentru scor lipsă; fără erori de
   tip când `scor_oportunitate` e null.

**C. Frontend: integrează firmele din JSON-ul `CompanyDetail`.**
1. Încarcă `frontend__firme_judet_galati__2020_2025__v1.json` ca mock; verifică 21.400 intrări; `id` e CUI numeric,
   `cui` e string; `reports` e listă de {year, revenue, profit, employees}.
2. `employees`/`revenue`/`profit` null → „fără date”; `address` null → ascunde rândul de adresă.
3. `sector` = denumirea diviziunii CAEN (2 cifre) — folosește-l direct; nu-l recalcula din `caen` (4 cifre).
4. Aliniază parametrii query cu backend-ul (`year` vs `an`, `sort` etc.) — vezi §6.2; nu duplica traduceri.

**D. QA: rulează verificarea și raportează.**
Rulează comenzile din §12.2; dacă trec, verifică manual cele 5 firme din `raport/mesaje/catre-qa.md` în sursa MF;
dacă un număr diferă, notează CUI-ul, câmpul, valoarea noastră și valoarea din sursă; nu „repara” fișierele sursă.

**E. Ai primit E4 (`ins__forta_munca__2025__v1.csv`)?**
Anunță R înainte de orice: cap. 4 se scrie după ce R/F/E confirmă perimetrul și forma; nu inventa cifre. Până atunci
cap. 4 trebuie să rămână fără cifre, iar verificatorul verifică asta.

### 12.4 Capcane frecvente (verificate)

- **`scor_oportunitate` e normalizat pe municipiu** — comparația între orașe e greșită; nu „repara” împărțind din nou.
- **`in_clasament = nu` are `scor_oportunitate = ""`/`null`, dar restul câmpurilor sunt calculate**; nu presupune că tot
  rândul e gol și nu înlocui `null` cu `0`.
- **Perimetre diferite:** `indicator_local` / `clasament_orase` = firme active, sediu social, 8 municipii 2025;
  `indicator_local__evolutie` = toate firmele cu bilanț, doar Galați, 2020–2025; raportul E3 = județ/național. Nu amesteca.
- **2025 are CAEN Rev.2 + Rev.3** la 45/46/47/95: nu compara cu 2024; în evoluție sunt `comparabil = nu` doar acelea.
- **`sector`** (numele diviziunii, Rev.3) ≠ `domeniu` (secțiunea mare, ex. „Construcții”).
- **`frontend__…json`** nu e filtrat pe active/CA; nu-l folosi pentru calcule de raport, doar pentru afișare.
- **README-data.md** are un link preexistent către `../../README.md` care nu există în rădăcină; nu e al nostru.
- **Nu rula comenzi de commit/push** fără instrucțiune explicită; repo-ul e public.

### 12.5 Definiția „gata”

- Pentru orice sarcină: testul/assert-urile din §12.2 trec, `verifica_raport.py` iese 0, iar schimbarea ta nu modifică
  `date/output/` decât dacă sarcina e explicit despre asta. Predai: fișierele modificate, ce ai verificat, ce a rămas
  deschis (nu ascunde eșecurile). Dacă un contract e neclar (nume de câmp API, `domain`, D2), întreabă — nu ghici.

---

## 13. Glosar minimal și versiuni

- **D3** — pragul de volum pentru un domeniu oportun: 100 de firme în cele 7 orașe de comparație.
- **benchmark** — media densităților celorlalte 7 orașe; **gap** = benchmark − densitatea Galațiului; **gap relativ** =
  gap / benchmark.
- **RPL 2021** — Recensământul Populației și Locuințelor 2021 (populația rezidentă; Tabel 1.22 INS), folosit pentru
  toate cifrele „pe locuitor”.
- **Variantele topului (5)** — bază (media celor 7 orașe), mediană, fără Cluj-Napoca, doar orașe similare, gap absolut;
  `stabil = da` dacă diviziunea e în top 10 în toate cele 5.
- **Versiuni:** raport v0.3 · dicționar v1.3 · dependencies.md v1.1 (16.12.2026).
- **Surse de referință:** `documentatie/README-data.md`, `documentatie/dictionar-date.md`, `documentatie/surse.md`,
  `documentatie/specificatie-indicator_local.md`, `raport/raport.md`, `raport/mesaje/`.
