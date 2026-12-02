# GalaBizz Backend — direcție de lucru (v1)

> Document de coordonare pentru echipa Backend (5 membri).
> Scop: să nu scriem cod în direcții diferite în primele 2 săptămâni.
> Autor: Membrul 4 (Data Integration & ETL) · actualizat la data primei ședințe.

---

## 0. De unde plecăm (starea reală a repo-ului)

Pe `main` există **doar 3 fișiere**: `README.md`, `backend/README.md`, `backend/requirements.txt`.
Branch-urile `frontend`, `testing`, `data-analysis`, `Marketing` conțin **doar documentație**.
**Nu există nicio linie de cod funcțional.** Asta e un avantaj: putem stabili standardele
înainte să apară conflicte.

⚠️ De rezolvat la primul PR: `backend/README.md` descrie endpoint-uri `/api/events`
(evenimente gală) — rămășiță din alt proiect. Domeniul real este **analiza firmelor**.

---

## 1. Principiul director: **contract-first**

Nu pornim de la cod, pornim de la 3 contracte. Fiecare membru scrie cod *împotriva*
contractului, nu împotriva presupunerilor.

| # | Contract | Cine îl deține | Consumatori | Unde stă |
|---|---|---|---|---|
| C1 | **Date** (ETL → DB) | M4 + data-analysis | M1, M3 | `backend/app/etl/`, `data-analysis/documentatie` |
| C2 | **API** (DB → HTTP) | M2 | Frontend, QA | `backend/app/schemas/`, Swagger, `docs/api-contract.md` |
| C3 | **Agregări** (definiții de business) | M3 | M2, Frontend | `backend/app/services/` |

Regula: **nicio schimbare de contract fără anunț în grup**. Un contract se schimbă
înainte de cod, nu după.

---

## 2. Ce e deja pus la punct (baseline tehnic)

Am construit fundația ETL + scheletul care deblochează toți ceilalți membri:

```
backend/
├── app/
│   ├── config.py          # settings din .env (M1)
│   ├── database.py        # engine + session_scope (M1)
│   ├── main.py            # schelet FastAPI + /health (M2 îl extinde)
│   ├── models/firma.py    # Firma + FirmaFinanciar (M1 validează)
│   ├── schemas/firma.py   # contractul API v1, camelCase pentru frontend (M2)
│   ├── etl/               # ✅ funcțional: readers, normalizers, validators, caen, pipeline, loaders, cli
│   └── utils/logging.py
├── tests/                 # 56 teste verzi (validare + pipeline end-to-end)
├── requirements.txt
├── pyproject.toml         # pytest + ruff
└── .env.example
```

Concret, azi funcționează:

```bash
cd backend
python -m app.etl.cli sniff --file data/raw/2025/web_bl_bs_sl_an2025.txt
python -m app.etl.cli run --bilant ... --identificare ... --year 2025 --limit 5000
python -m pytest          # 56 passed
```

Ce face pipeline-ul: detectează separator/encoding/header, validează CUI (mod 11),
deduplică pe CUI, normalizează CAEN/județ/localitate, calculează `marja_net` și
`profit_per_angajat` (defensive: numitor 0 → `null`), mapează CAEN → diviziune → domeniu,
scrie `firme_<an>.csv/json` + `raport_calitate_<an>.json` și poate face upsert idempotent în PostgreSQL.

---

## 3. C1 — Contractul de date (înghețat pentru v1)

Sursa de adevăr: MF (bilanțuri anuale) + MF/ANAF (identificare plătitori).
Cheia de legătură: **CUI** (întreg, fără `RO`, validat cu cifra de control).

| Câmp DB (ETL) | Sursă | Tip | Reguli |
|---|---|---|---|
| `cui` | `CUI` / `COD_FISCAL` | int (PK) | validat mod 11; invalide → `firme_respinse_<an>.csv` |
| `denumire` | `DENUMIRE` | text | spații normalizate, diacritice păstrate |
| `cod_caen` | `CAEN` | text(4) | zero-padded; păstrăm și `caen_diviziune` (2 cifre) |
| `domeniu` | derivat | text | secțiune CAEN A–U (mapare explicită în `etl/caen.py`) |
| `judet`, `localitate` | `JUDET`, `LOCALITATE` | text | județ în listă închisă (41+capitală); necunoscut → `null` + raportat |
| `stare` | `STARE` | enum | `activa / radiata / suspendata / insolventa / faliment / desconoscut` |
| `an_fiscal` | parametru | int | 4 cifre |
| `cifra_afaceri` | `I13` | numeric | `null` dacă lipsește (NU 0) |
| `profit_net` | `I18 − I19` | numeric | profit net − pierdere netă |
| `marja_net` | derivat | numeric | `profit_net / cifra_afaceri`, doar dacă CA > 0 |
| `nr_salariati` | `I20` | int | `null` dacă lipsește |
| `profit_per_angajat` | derivat | numeric | `profit_net / nr_salariati`, doar dacă salariați > 0 |

Reguli nenegociabile: **lipsa de date = `null`, niciodată `0`**; sume în **RON**;
un CUI = o firmă = o intrare; fiecare cifră e trasabilă la fișierul sursă.

---

## 4. C2 — Contractul API v1 (propunere de înghețat în ședința 1)

Prefix: `/api/v1`. Frontend setează `VITE_API_URL=https://<host>/api/v1`.
Convenții: **camelCase în JSON** (identic cu interfețele TS deja scrise), `id` = **CUI**,
erori standard FastAPI `{"detail": "..."}`. Doar `GET` în v1 (read-only, fără auth).

| Endpoint | Parametri principali | Răspuns | Owner |
|---|---|---|---|
| `GET /companies` | `q, judet, localitate, caen, domeniu, stare, min_profit, min_revenue, an, sort, page, page_size` | `{items: Company[], meta}` | M2 |
| `GET /companies/{cui}` | — | `Company` + istoric pe ani | M2 |
| `GET /companies/top` | `by=profit\|revenue\|margin, limit, an, judet` | `CompanyTop[]` | M2/M3 |
| `GET /companies/compare` | `cui=a,b,c` | `Company[]` + diferențe | M3 |
| `GET /domains` | `an, judet` | `Domain[]` | M3 |
| `GET /statistics` | `an, judet` | `Statistics` | M3 |
| `GET /statistics/profit` | `an, judet, grupare=domeniu\|judet\|an` | serie agregată | M3 |
| `GET /statistics/revenue` | idem | serie agregată | M3 |
| `GET /opportunities` | `localitate, an` | gap + scor oportunitate | M3 (din output data-analysis) |
| `GET /health` | — | `{status}` | M5 |

Reguli: paginare obligatorie pe liste (default `page_size=25`, max 100), `sort` doar pe
coloane din whitelist (altfel 400), toate valorile financiare **`null`-abile** în tipuri.

### Decizie importantă: două limbaje de nume, o singură traducere
- DB + ETL + data-analysis: `denumire`, `judet`, `cifra_afaceri` (snake_case românesc)
- API + frontend: `name`, `county`, `revenue` (camelCase)

Traducerea se face **o singură dată**, în `app/schemas/` (Pydantic `alias_generator`).
Nu traducem în SQL și nu traducem în React.

---

## 5. Ownership, branch-uri, PR-uri

| Zonă | Owner | Cine mai poate atinge (cu review) |
|---|---|---|
| `app/config.py`, `app/database.py`, `app/models/`, `migrations/` | M1 | M4 (câmpuri ETL) |
| `app/main.py`, `app/routes/`, `app/schemas/` | M2 | M3 |
| `app/services/` | M3 | M2 |
| `app/etl/` | **M4** | M1 |
| `tests/`, `.github/workflows/`, `Dockerfile` | M5 | toți |
| `app/utils/` | toți | — |

- Branch per sarcină: `feat/<zona>-<subiect>` (ex. `feat/etl-parser-mf-2025`), `fix/...`, `docs/...`.
- PR obligatoriu, **1 approve** (M1 pentru backend, M5 pentru CI/Docker). Fără push direct pe `main`.
- Commit-uri: `tip: descriere la prezent` — `feat`, `fix`, `docs`, `test`, `chore`, `data`.
- Niciun `.env`, parolă sau fișier din `data/raw/` în git (vezi `.gitignore`).
- Un PR = o temă. PR-ul care atinge 3 zone diferite se împarte.

---

## 6. Milestones și ce face fiecare membru (sprintul 1)

| Milestone | Rezultat verificabil | Depinde de |
|---|---|---|
| **M0** (săpt. 1) | `main` rulează: `uvicorn app.main:app` + `/health`; migrația 0001 în DB; `/companies?page_size=5` întoarce date reale importate de ETL | contracte C1+C2 |
| **M1** (săpt. 2) | ETL complet pe anul 2025 (fără `--limit`) + raport de calitate; liste + detalii + filtre + paginare | M0 |
| **M2** (săpt. 3) | top-uri, statistici, domenii (agregări SQL, nu Python per request) | M1 |
| **M3** (săpt. 4) | `opportunities` / comparație orașe + indexuri + p95 ≤ 800 ms | M2 + data-analysis E5 |
| **M4** (săpt. 5) | CI verde, Docker Compose (API+PG), deploy Render, smoke test post-deploy | M3 |

**Sprintul 1 — sarcini concrete, aliniate la roluri:**

- **M1 (Lead/DB):** `alembic init`; migrația `0001` cu `firme`, `firma_financiar`,
  indexurile `(an_fiscal, profit_net)` și `(an_fiscal, cifra_afaceri)`; aprobă PR-ul ETL;
  completează `.env.example` cu ce ai nevoie. **Deliverable:** `/companies` citește din PG.
- **M2 (API):** routere `companies` + filtrage/paginare pe modelele existente; tags Swagger;
  `PageMeta`; teste `TestClient` pe 2 endpoint-uri. **Nu inventa câmpuri** — folosește `schemas/`.
- **M3 (Business logic):** funcții **pure** în `app/services/` (clasamente, mediană marjă pe
  diviziune, statistici) + teste unitare fără DB. Cere definițiile oficiale de la data-analysis (vezi §8).
- **M4 (ETL) — făcut:** pipeline funcțional + 56 teste + `docs/etl.md`.
  **Urmează:** parser pentru anul N−1 (comparații „creștere CA”), snapshot pentru `staging`,
  script de descărcare + verificare `sha256` pentru `data/raw/`.
- **M5 (QA/DevOps):** GitHub Actions (`ruff` + `pytest`), fixture de test pentru DB,
  `Dockerfile` + `docker-compose.yml` cu PostgreSQL, logging structurat, apoi teste de contract.

---

## 7. Definition of Done pe strat

- **ETL:** rulează cap-coadă pe folder curat; `raport_calitate_<an>.json` generat; respinsele
  sunt salvate cu motiv; idempotent la rerulare.
- **DB:** migrație aplicabilă și reversibilă; constraint-uri (PK pe CUI, unic pe `cui+an`).
- **Service:** funcții pure, testate unitar, fără SQL în ele.
- **API:** în Swagger, validat cu Pydantic, paginat, `null`-abil corect, testat cu `TestClient`.
- **CI:** `ruff` + `pytest` verzi pe fiecare PR.

---

## 8. Decizii de luat în prima ședință (blochează munca!)

| # | Decizie | Cine decide | Blochează |
|---|---|---|---|
| D1 | Unitatea sumelor: RON sau mii RON | M4 + data-analysis (E1, pe eșantion) | afișarea corectă |
| D2 | Definiția „firmă profitabilă” (profit net > 0 / marjă ≥ x / ambii ani) | M3 + data-analysis | top-uri, statistici |
| D3 | Prag minim de volum pentru „domeniu oportun” | M3 + F (data-analysis) | `opportunities` |
| D4 | Avem `address`? (sursa nu oferă adresă completă azi) | M2 + data-analysis | câmpul `address` din API |
| D5 | Agregările se calculează în SQL la cerere sau materializate la import | M1 + M3 | performanță |
| D6 | Ce versiune CAEN stocăm (Rev.2 + Rev.3 + mapare) | M1 + M4 | comparații anuale |
| D7 | API public read-only în v1 (fără auth) — confirmăm? | toată echipa | securitate, frontend |

Propunerea mea (M4) pentru D1, D4, D5, D6: **D1** = confirmăm pe eșantion și, dacă e
mii RON, convertim în ETL (o singură dată, nu în fiecare consumator); **D4** = `address: null`
în v1 și îl adăugăm când apare datasetul; **D5** = agregări în SQL cu indexuri + materializare
zilnică pentru statistici grele; **D6** = păstrăm ambele versiuni + `caen_versiune` explicit.

---

## 9. Riscuri specifice nouă (dincolo de cele din documentul QA)

| Risc | Mitigare |
|---|---|
| Fiecare membru inventează nume de câmpuri diferite | C1/C2 înghețate + `schemas/` ca singura sursă |
| „Traducere” dublă RO ↔ EN în 3 locuri | o singură traducere, în Pydantic |
| ETL rulat manual, nereproductibil | CLI + raport de calitate + `sha256` pe surse |
| Agregări calculate în 4 locuri și diferite | un singur loc: `app/services/` |
| `null` confundat cu `0` în clasamente | contract explicit + teste care verifică asta |
| Confuzie CAEN Rev.2/Rev.3 în topuri | comparăm pe diviziune (2 cifre) |

---

## 10. Mesajul de dat în grup (copy-paste)

> Salut! Am pus baza backend-ului pe un branch de lucru: scheletul FastAPI, modelele
> `Firma` + `FirmaFinanciar`, contractul API în `app/schemas/` și **modulul ETL gata
> funcțional** (import MF + validare CUI + deduplicare + raport de calitate, 56 teste verzi).
>
> Propunere de regulă: lucrăm **contract-first** — nu schimbăm nume de câmpuri sau
> rute fără anunț. Detalii în `docs/DIRECTIE.md`.
>
> Ce am nevoie de la voi ca să nu ne blocăm:
> 1. **M1** — migrația 0001 (`alembic`) ca să pot încărca datele în PG (`--db`).
> 2. **M2** — confirmarea rutelor din §4 și a paginării (`page/page_size` + `meta`).
> 3. **M3** — definiția oficială a „firmei profitabile” (D2) și dacă agregările le facem în SQL.
> 4. **M5** — GitHub Actions cu `ruff` + `pytest` ca să avem PR checks de la primul commit.
> 5. **data-analysis** — confirmarea unității (RON vs mii RON) pe un eșantion: e singura
>    decizie care poate strica toate cifrele din aplicație.
