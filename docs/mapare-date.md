# Mapare câmpuri: contract Data Analysis → baza de date → frontend

Scop: un singur loc unde se vede ce câmp vine de la echipa de date, unde ajunge în baza de
date și cum îl vede interfața. Document de referință pentru backend, data-analysis și frontend.

**Surse:**
- contractul de date: `data-analysis` → `documentatie/README-data.md` §9 (blocurile `firma` și `indicator_local`)
- interfața: `frontend` → `frontend/src/api.ts` (tipurile `Company`, `Report`, `Sector`, `Statistics`, `Ranking`)

> ⚠️ **Numele coloanelor din baza de date sunt propuneri, de confirmat cu colegul care răspunde de
> baza de date** (Gorgan Andrei, branch `backend-database`). Ele reflectă contractul Data Analysis,
> nu schema finală aprobată.

> ℹ️ Sumele sunt în **RON (lei)**, valori întregi. Verificat pe fișierul real
> `web_bl_bs_sl_an2025.txt` (74.025 firme): mediană cifră de afaceri 6,17 mil. RON, maxim 29,9 mld. RON,
> cifră de afaceri pe angajat 200.000–1.000.000 RON.

---

## 1. Blocul `firma` (o firmă, pentru un an fiscal)

| # | Câmp contract Data Analysis | Coloană DB (propunere) | Câmp frontend (`src/api.ts`) |
|---|---|---|---|
| R1 | `cui` | `firme.cui` | `Company.cui` — **decizie deschisă în echipă** (`cui` vs `id`) |
| R2 | `denumire` | `firme.denumire` | `Company.name` |
| R3 | `cod_caen` | `firme.cod_caen` | `Company.caen` |
| R4 | `caen_descriere` | `firme.caen_descriere` | `Company.sector` — **decizie deschisă în echipă** (nivelul de detaliu) |
| R5 | `judet` | `firme.judet` | **nu există** |
| R6 | `localitate` | `firme.localitate` | `Company.city` |
| R7 | `an_fiscal` | `firma_financiar.an_fiscal` | `Report.year` |
| R8 | `cifra_afaceri` | `firma_financiar.cifra_afaceri` | `Report.revenue` |
| R9 | `profit_net` | `firma_financiar.profit_net` | `Report.profit` |
| R10 | `marja_net` | `firma_financiar.marja_net` | **nu există** câmp dedicat (se calculează în interfață) |
| R11 | `nr_salariati` | `firma_financiar.nr_salariati` | `Report.employees` |
| R12 | `profit_per_angajat` | `firma_financiar.profit_per_angajat` | **nu există** |
| R13 | `stare` | `firme.stare` | **nu există** |

## 2. Blocul `indicator_local` (analiza de oportunitate pe localitate + cod CAEN)

| # | Câmp contract Data Analysis | Coloană DB (propunere) | Câmp frontend (`src/api.ts`) |
|---|---|---|---|
| R14 | `localitate` | `indicator_local.localitate` (tabel nou) | **nu există** |
| R15 | `cod_caen` | `indicator_local.cod_caen` (tabel nou) | **nu există** |
| R16 | `firme_la_1000_locuitori` | `indicator_local.firme_la_1000_locuitori` (tabel nou) | **nu există** |
| R17 | `benchmark` | `indicator_local.benchmark` (tabel nou) | **nu există** |
| R18 | `gap` | `indicator_local.gap` (tabel nou) | **nu există** |
| R19 | `scor_oportunitate` | `indicator_local.scor_oportunitate` (tabel nou) | **nu există** |

## 3. Câmpuri care există doar în frontend (nu vin din contract)

| # | Câmp frontend | Coloană DB (propunere) | Observație |
|---|---|---|---|
| R20 | `Company.id` | `firme.id` (sau `firme.cui`) | **decizie deschisă în echipă** (`cui` vs `id`) |
| R21 | `Company.address` | **nu există** | sursele de date nu oferă adresă completă |
| R22 | `CompanyDetail.reports[]` | derivat din `firma_financiar` (un rând per an) | nu e coloană, e listă |
| R23 | agregate: `Sector.*`, `Statistics.*`, `Ranking.value`, `/options` | **nu există** (se calculează în `app/services/`) | valori calculate la cerere, nu stocate |

---

## 4. Explicații, rând cu rând

**R1 — `cui` / `firme.cui` / `Company.cui`.** CUI-ul este identificatorul oficial al firmei, deci
cheia naturală pentru orice legătură. Interfața îl afișează sub denumire, dar **nu îl folosește ca
identificator în adresele paginilor** — acolo folosește `id`. De aici decizia deschisă.

**R2 — `denumire` / `firme.denumire` / `Company.name`.** Numele firmei, exact cum îl dă sursa
oficială. Interfața îl afișează în tabele, titluri și clasamente.

**R3 — `cod_caen` / `firme.cod_caen` / `Company.caen`.** Codul de activitate CAEN, păstrat ca text
(4 cifre, cu zero la început dacă e cazul). Interfața îl folosește la filtrare și îl afișează lângă
domeniu.

**R4 — `caen_descriere` / `firme.caen_descriere` / `Company.sector`.** Denumirea activității pentru
codul CAEN respectiv. Este rândul **neclar**: în interfață, `sector` pare denumirea pe 4 cifre
(„Servicii IT" pentru 6201), nu a secțiunii mari („Informații și comunicații"). Trebuie confirmat
nivelul.

**R5 — `judet` / `firme.judet` / „nu există".** Județul vine de la echipa de date, dar interfața
nu are niciun câmp pentru el. Explicație: produsul promite comparații între orașe, deci județul va
trebui probabil adăugat în interfață — momentan lipsește.

**R6 — `localitate` / `firme.localitate` / `Company.city`.** Orașul firmei. Este câmpul pe care
interfața îl folosește la filtrare („Localitate") și îl afișează în liste și în dreptul titlului.

**R7 — `an_fiscal` / `firma_financiar.an_fiscal` / `Report.year`.** Anul pentru care există cifrele.
Stă pe tabelul de valori financiare, nu pe firmă, pentru ca o firmă să poată avea mai mulți ani.

**R8 — `cifra_afaceri` / `firma_financiar.cifra_afaceri` / `Report.revenue`.** Cifra de afaceri
netă a firmei în anul respectiv. Interfața o afișează în RON și o folosește la filtre și sortări.

**R9 — `profit_net` / `firma_financiar.profit_net` / `Report.profit`.** Profitul net al anului;
dacă firma a avut pierdere, valoarea este negativă. Interfața colorează diferit valorile negative.

**R10 — `marja_net` / `firma_financiar.marja_net` / „nu există".** Marja (profit raportat la cifra
de afaceri) este calculată de echipa de date, dar interfața nu o are ca câmp: o recalculează ea
însăși pentru „Rata profitului" și pentru clasamentul pe marjă. Rând **neclar** la unitate
(fracție 0,04 sau procent 4).

**R11 — `nr_salariati` / `firma_financiar.nr_salariati` / `Report.employees`.** Numărul mediu de
angajați pe anul respectiv. Interfața îl afișează, îl sortează și îl poate folosi ca indicator
de clasament.

**R12 — `profit_per_angajat` / `firma_financiar.profit_per_angajat` / „nu există".** Profitul pe
angajat există în contract, dar nicio pagină nu îl afișează azi. Îl păstrăm în baza de date sau
îl scoatem din contract — decizie de luat.

**R13 — `stare` / `firme.stare` / „nu există".** Starea firmei (activă, radiată, suspendată...)
vine de la echipa de date, dar interfața nu o afișează și nu filtrează după ea. Important de
clarificat dacă firmele radiate trebuie ascunse din liste și clasamente.

**R14–R19 — blocul `indicator_local`.** Acesta este rezultatul analizei de oportunitate (câte firme
pe 1.000 de locuitori, media de referință, diferența și scorul). Nu are încă nici tabel în baza de
date, nici pagină în interfață, deci ambele coloane sunt „nu există". Este partea din produs care
spune „ce lipsește în Galați" — deci va trebui construită, dar nu e necesară pentru primele ecrane.

**R20 — `Company.id` / `firme.id` / `Company.id`.** Identificatorul folosit în adresele paginilor
(`/companies/:id`) și în compararea firmelor. Interfața cere un număr stabil, iar contractul spune
că identificatorul este CUI-ul — cele două nu se potrivesc încă.

**R21 — `Company.address` / „nu există" / `Company.address`.** Interfața afișează „Sediu", dar
sursele folosite (bilanțuri + identificare plătitori) dau doar județ și localitate, nu adresă
completă. Deci câmpul există în interfață și nu are sursă de date.

**R22 — `CompanyDetail.reports[]` / derivat / `CompanyDetail.reports`.** Pagina unei firme arată
istoricul pe ani. Nu e o coloană nouă: sunt toate rândurile din tabelul de valori financiare pentru
acea firmă, grupate într-o listă.

**R23 — agregatele.** Numărul de firme pe domeniu, totalurile, media profitului, istoricul pe an,
poziția în clasament, lista de ani/localități/domenii pentru filtre — toate se calculează din
datele de bază. Nu se stochează ca și coloane, ci se obțin în logica de business.

---

## 5. Decizii deschise (rezumat)

| Decizie | Rânduri | Cine decide |
|---|---|---|
| Identificatorul firmei: CUI sau id separat | R1, R20 | toată echipa backend + frontend |
| Nivelul pentru `sector`: cod CAEN (4 cifre) sau secțiune (literă) | R4 | data-analysis + frontend |
| `marja_net` stocată ca fracție sau procent | R10 | data-analysis + business logic |
| Păstrăm `profit_per_angajat` în contract | R12 | backend |
| Adăugăm județ în interfață (promisiunea multi-oraș) | R5 | frontend + product |
| Firmele radiate/suspendate: ascunse sau afișate | R13 | business logic + data-analysis |
| Cine stochează și când se calculează `indicator_local` | R14–R19 | data-analysis + backend |
| Adresa: găsim altă sursă sau rămâne `null` | R21 | data-analysis |
