# ETL — Data Integration & ETL (Membrul 4)

Pipeline-ul care transformă fișierele oficiale (MF/ANAF) în date curate, conform
contractului de date agreat cu echipa `data-analysis`.

```
data/raw/ (oficial, imutabil)      date/staging/ (normalizat)      date/output/ (contract)
        │                                  │                              │
        ├─ web_..._an2025.txt ──┐          │                              │
        │                       ├─ readers ─ normalizers ─ validators ─ pipeline
        └─ identificare.txt ────┘          │                              │
                                           └──────────────────────────────┴─ loaders ─> PostgreSQL
```

## Rulare

```bash
cd backend
python -m venv .venv && .venv/Scripts/activate
pip install -r requirements.txt

# 1. Inspecteaza un fisier sursa (E1: separatoare, encoding, header)
python -m app.etl.cli sniff --file data/raw/2025/web_bl_bs_sl_an2025.txt

# 2. Smoke test pe primele 5000 de randuri
python -m app.etl.cli run \
  --bilant data/raw/2025/web_bl_bs_sl_an2025.txt \
  --identificare data/raw/2025/date_identificare_platitori_2026.txt \
  --year 2025 --limit 5000

# 3. Import complet + incarcare in PostgreSQL (idempotent)
python -m app.etl.cli run --bilant ... --identificare ... --year 2025 --db

# 4. Teste
python -m pytest
```

## Module

| Modul | Responsabilitate |
|---|---|
| `readers.py` | detectează encoding (utf-8 / cp1250 / latin-1), separator (`^`, tab, `;`, `\|`, `,`), header; mapare coloane prin nume (`I13`, `I18`…) sau pozițional, cu warning explicit când ghicește |
| `normalizers.py` | numere românești (`1.234,56`, `(500)`, `-`), CUI (`RO123456` → `123456`), CAEN (zero-padded), județ (listă închisă INS, diacritice-insensitiv), localitate (fără `Municipiul`/`Comuna`), stare (vocabular închis) |
| `validators.py` | CUI mod 11 (validat pe OMV Petrom 1590082, Hidroelectrica 13267213), plafoane de bun simț pe valori financiare |
| `caen.py` | cod CAEN → diviziune (2 cifre) → secțiune A–U → denumire domeniu pentru UI |
| `pipeline.py` | orchestrare, deduplicare pe CUI, indicatori derivați, raport de calitate, scriere livrabile |
| `loaders.py` | fișier de respinse + upsert idempotent în PostgreSQL (`ON CONFLICT`) |
| `cli.py` | `sniff` și `run` |

## Reguli implementate (trasabile la contract)

1. **Un CUI = o firmă = o intrare.** Duplicatele sunt eliminate păstrând rândul cel mai
   complet; numărul de duplicate eliminate apare în raport.
2. **Lipsa de date = `null`, niciodată `0`.** `parse_decimal` nu inventează valori.
3. **CUI invalid = respins, dar cu dovadă.** Rândul ajunge în `firme_respinse_<an>.csv`
   cu motivul, iar un eșantion (50 de rânduri) în raportul de calitate.
4. **Indicatori derivați defensivi.** `marja_net` și `profit_per_angajat` sunt `null`
   dacă numitorul e `0` sau lipsă — nu `inf`, nu `0`.
5. **Nivel sigur de comparație = diviziunea CAEN** (2 cifre), pentru că sursele 2025
   amestecă Rev.2 cu Rev.3.
6. **Idempotență.** `--db` face upsert pe `cui` și pe `(cui, an_fiscal)`; rularea de
   două ori nu produce duplicate.

## Livrabile

| Fișier | Conținut |
|---|---|
| `data/output/firme_<an>.csv` | un rând per firmă, coloanele din contract |
| `data/output/firme_<an>.json` | `{meta, firme[]}` — formatul din contractul de date |
| `data/output/raport_calitate_<an>.json` | audit: fișiere sursă, linii citite, respingeri, anomalii, acoperire, reconciliere, avertismente |
| `data/output/firme_respinse_<an>.csv` | rândurile eliminate + motivul (pentru QA) |
| `data/staging/firme_<an>_staging.csv` | stadiul intermediar, pentru reprocesare/debug |

### Structura raportului de calitate

```json
{
  "an_fiscal": 2025,
  "fisiere_sursa": [{"fisier": "...", "encoding": "utf-8", "separator": "^", "header": true}],
  "citite": {"bilant_linii": 0, "bilant_cui_unice": 0, "identificare_potriviri": 0},
  "respingeri": {"cui_cifra_control_invalida": 0, "judet_nerecunoscut": 0},
  "anomalii": {"cifra_afaceri_valoare_aberanta": 0},
  "duplicate": 0,
  "acoperire": {"firme_output": 0, "firme_cu_profit": 0, "firme_profitabile": 0},
  "reconciliere": {"suma_cifra_afaceri": "0", "unitate": "RON (de confirmat in E1)"},
  "avertismente": ["..."],
  "esantion_respins": [{"motiv": "...", "linie": 12, "cui_brut": "..."}]
}
```

## De ce fără pandas în pipeline

Fișierele MF au ~80 MB / ~450 MB și milioane de rânduri. `csv` + `Decimal` din
biblioteca standard: zero dependințe, memorie controlată (streaming), aritmetică exactă
pe bani (`float` ar introduce erori de rotunjire în marje). Pandas rămâne permis pentru
explorare în `notebooks/`, nu pentru livrabile.

## Limitări cunoscute / pas următor

- [ ] Parser pentru anul **N−1**, ca să putem calcula `creștere_ca` (formula din §7 data-analysis).
- [ ] Confirmarea unității (RON vs mii RON) pe eșantion — avertismentul automat e doar un semnal.
- [ ] Mapare completă CAEN Rev.2 → Rev.3 (tabel explicit, nu presupuneri).
- [ ] Normalizare strictă la SIRUTA pentru localități (azi doar curățare de prefix).
- [ ] Script de descărcare + `sha256sum` pentru `data/raw/` (reproductibilitate E1).
- [ ] Snapshot anonimizat pentru `staging`, folosit de teste și de QA.
