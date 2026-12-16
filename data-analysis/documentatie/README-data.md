# Echipa Data Analysis — GalaBizz

> Manualul intern al echipei. Pentru contextul general al proiectului vezi [README-ul din rădăcină](../../README.md).
> Tot ce ține de echipa noastră stă în folderul `data-analysis/`; căile din acest document sunt relative la el
> (ex. `date/output/` = `data-analysis/date/output/` din rădăcina repo-ului).

---

## 1. Context proiect

Proiect master · FEEA Galați · E-Business · **Tema 2**: cele mai profitabile firme din România, ce lipsește în Galați și ce ar avea succes, specificul forței de muncă din Galați, cu verificare pe alte orașe.

Rezultatul final e o aplicație web (frontend + backend pe API-uri). **Noi producem datele** pe care se sprijină restul.

---

## 2. Misiunea echipei

### Livrăm

- Seturi de date curate, documentate și versionate (`date/output/`).
- Indicatori de profitabilitate și de oportunitate locală.
- Contractul de date către backend (secțiunea 9).
- Raport de acoperire + dicționar de date pentru QA.
- 5–10 concluzii-cheie cu cifre verificabile, pentru marketing și raport.

### NU livrăm

- UI, design vizual, hosting, infrastructură.
- Schema bazei de date a aplicației (doar propunem ce câmpuri avem nevoie).
- Interpretări fără date în spate.

### Regula de aur

> Fiecare cifră din aplicație trebuie să poată fi urmărită până la sursa primară.

---

## 3. Componența echipei

5 membri, identificați prin inițiale (anonimizat în repository).

| Membru | Rol principal | Ce face concret | Etapa |
|---|---|---|---|
| **T** | Inginerie de date | descarcă sursele, scrie parserii pentru bilanțuri, calculează indicatorii de profitabilitate | E1 + E3 |
| **A** | Calitatea datelor | curăță și normalizează (CUI, CAEN, județ, localitate), ține `surse.md` la zi, raport de acoperire | E2 |
| **E** | Forță de muncă & context local | INS TEMPO, profilul economic al Galațiului, comparații județene | E4 |
| **F** | Piețe & benchmark | populația orașelor, gap analysis, scor de oportunitate, comparația cu orașele benchmark | E5 |
| **R** | Raportare & interfață externă | grafice, textul raportului, dicționar de date, legătura cu QA/backend/marketing | E6 |

> Identitățile reale nu se trec în repo. Fiecare membru își asumă contribuția prin inițiala din tabel.

**Reguli de colaborare între roluri:**
- Fiecare rol e **owner**, nu singurul care poate lucra la etapa lui — dar răspunde de ea.
- T livră date parsate → A le curăță → E și F le folosesc → R le publică.
- Nimeni nu modifică formula unui indicator fără să anunțe owner-ul etapei.
- Când cineva e blocat, anunță în grup; nu stă cu etapa pe loc.

---

## 4. Flux intern de lucru

### Branch-uri

```
main                  ← doar integrări finale (nu lucrăm direct)
└── data-analysis     ← branch-ul echipei, integrare continuă
    ├── data/colectare-<subiect>
    ├── data/curatare-<subiect>
    └── data/indicatori-<subiect>
```

- Lucrăm pe `data-analysis`; sub-task-uri pe branch-uri scurte `data/...`.
- **Nu** facem push pe `main` și nu atingem branch-ul `frontend`.
- `data-analysis → main` se face doar la milestone (E3, E6), cu acordul celorlalte echipe.

### Commit-uri

Format: `tip: descriere la prezent`

| Tip | Când |
|---|---|
| `feat` | script nou, indicator nou, sursă nouă |
| `fix` | corectare de calcul, parser, date greșite |
| `docs` | documentație, dicționar de date |
| `data` | actualizare livrabile în `date/output/` |
| `chore` | config, `.gitignore`, structură |

Exemplu: `feat: parser bilanț MF pentru anul 2023`

### Review intern

- Orice script care produce livrabile e citit de încă un membru înainte de merge.
- Cine modifică formula unui indicator anunță înainte, nu după.

---

## 5. Ce acoperim: întrebările de cercetare

| # | Întrebare | Indicator | Owner |
|---|---|---|---|
| R1 | Top firme profitabile din RO | profit net, CA, marjă, CAEN, județ | **T** |
| R2 | Cele mai profitabile domenii | profit agregat + marjă mediană pe diviziune CAEN | **T** |
| R3 | Ce lipsește în Galați | densitate firme / 1.000 locuitori vs. benchmark | **F** |
| R4 | Ce ar avea succes în Galați | scor de oportunitate (gap × profitabilitate × forță de muncă) | **F** + **E** |
| R5 | Specificul forței de muncă | structură salariați, salariu mediu, șomaj | **E** |
| R6 | Comparație orașe | clasament multi-criteriu | **F** |

Orașe benchmark propuse: Iași, Constanța, Brăila, Bacău, Craiova, Cluj-Napoca, Timișoara.

---

## 6. Surse & unelte

Inventarul complet, cu status de validare: **[`surse.md`](surse.md)**.

Pe scurt, în ordinea importanței:
1. **MF/ANAF** — situații financiare anuale (sursa de adevăr).
2. **ONRC / ANAF** — identificare firmă, CAEN, stare.
3. **INS TEMPO** — salariați, salarii, șomaj, populație.
4. Agregatoare comerciale — **doar cross-check**, niciodată sursă primară.

Unelte: Python (`requests`, `pandas`, `lxml`), SQL pentru explorare, Jupyter pentru grafice, Git pentru versionare. Fără transformări manuale în Excel.

---

## 7. Metodologie & formule

### Profitabilitate

| Indicator | Formulă | Condiție |
|---|---|---|
| `marja_net` | `profit_net / cifra_afaceri` | `cifra_afaceri > 0` |
| `profit_per_angajat` | `profit_net / nr_salariati` | `nr_salariati > 0` |
| `ROA` | `profit_net / total_active` | `total_active > 0` |
| `ROE` | `profit_net / capitaluri_proprii` | `capitaluri_proprii > 0` |
| `crestere_ca` | `(CA_an − CA_an-1) / CA_an-1` | doi ani disponibili |

Filtre obligatorii pentru topuri: firmă activă, `cifra_afaceri > 0`, excluderea valorilor aberante documentate. Firmele fără bilanț depus = `null`, **nu** zero.

### Gap analysis Galați

```
densitate = nr_firme_caen / populatie * 1000
gap       = densitate_benchmark − densitate_galati
oportunitate = gap_normalizat × marja_medie_caen × factor_forta_munca
```

1. Densitate pe cod CAEN, la 1.000 locuitori, pentru Galați.
2. Aceeași densitate pentru benchmark (media urbană + orașe comparabile).
3. Gap mare + domeniu profitabil + forță de muncă disponibilă ⇒ **oportunitate**.

### Specificul forței de muncă

- Structura salariaților pe secțiuni CAEN.
- Salariu mediu vs. media națională și vs. orașele benchmark.
- Rată șomaj, populație activă.
- Concluzie: ce tip de afacere se potrivește cu forța de muncă existentă (Galați: metalurgie, port, construcții navale, logistică).

---

## 8. Pipeline

```mermaid
flowchart LR
    A[Surse oficiale] --> B[Colectare]
    B --> C[date/raw<br/>imutabil]
    C --> D[Curățare & normalizare]
    D --> E[date/staging]
    E --> F[Validare + cross-check]
    F --> G[Indicatori]
    G --> H[date/output<br/>CSV + JSON]
    H --> I[Backend / Frontend]
    F -.-> J[Raport QA]
```

- `date/raw/` nu se modifică niciodată; se salvează cu data descărcării și cu SHA-256 în `SHA256SUMS.txt`.
- Bilanțurile MF brute (`date/raw/<an>/web_*.txt`) **nu** se urcă în git (sunt prea mari pentru push). Le distribuie T în arhivă, împreună cu setul derivat (vezi „Datele locale”, secțiunea 11). În git rămâne `SHA256SUMS.txt`, ca toată echipa să verifice că lucrează pe exact aceleași fișiere.
- Orice transformare e scriptată și reproductibilă.
- Fiecare livrabil are sursă + dată + versiune.

---

## 9. Contract de date cu backend

Formatul pe care îl livrăm (orice schimbare se anunță în avans). Backend-ul îl preia în `docs/mapare-date.md`
(rândurile R1–R19 de acolo corespund câmpurilor de mai jos), iar ETL-ul lor (`backend/app/etl/`) produce aceleași coloane.

> **Stare (02.12.2026):** am propus backend-ului ca ETL-ul lor să fie singurul import al firmelor în DB, iar noi să-l validăm
> față de setul nostru derivat și să livrăm `indicator_local` + datele INS. Așteptăm răspunsul.
> Câmpurile marcate cu *nou* sunt propuse în aceeași discuție.

### Blocul `firma` (o firmă, un an fiscal)

Exemplu real, din eșantionul `date/output/exemplu__firme_galati__2025.json` (verificabil în `web_bl_bs_sl_an2025.txt`):

```json
{
  "cui": 5437520,
  "denumire": "ARCADA COMPANY SA",
  "cod_caen": "4213",
  "caen_diviziune": "42",
  "caen_descriere": null,
  "domeniu": "Construcții",
  "judet": "Galați",
  "localitate": "Galați",
  "an_fiscal": 2025,
  "cifra_afaceri": 1666252241,
  "profit_net": 516350371,
  "marja_net": 0.3099,
  "nr_salariati": 976,
  "profit_per_angajat": 529047.51,
  "stare": "activa",
  "stare_sursa": "INREGISTRAT",
  "sursa_bilant": "bl_bs_sl"
}
```

| Câmp | Tip | Sursă | Reguli |
|---|---|---|---|
| `cui` | int | `CUI` | cheie primară; fără `RO`; validat cu cifra de control |
| `denumire` | text | identificare MF | diacriticele cu sedilă din sursă (`Ţ`) se convertesc la virgulă (`Ț`); `null` dacă CUI-ul lipsește din identificare |
| `cod_caen` | text(4) | `CAEN` | citit ca text, completat la 4 cifre (`111` → `0111`); Rev.2 și Rev.3 amestecate |
| `caen_diviziune` *nou* | text(2) | derivat | primele 2 cifre din `cod_caen`; **nivelul sigur pentru comparații** și pentru `sector` în interfață |
| `caen_descriere` | text | nomenclator CAEN | `null` până avem nomenclatorul (E2) |
| `domeniu` *nou* | text | derivat | secțiunea CAEN A–U, din diviziune (mapare în ETL-ul backend) |
| `judet`, `localitate` | text | identificare MF | normalizate la nomenclatorul INS |
| `an_fiscal` | int | parametru | anul exercițiului financiar (bilanțurile 2025 → `2025`) |
| `cifra_afaceri` | int | `I13` | RON; poate fi negativă (403 firme în 2025) |
| `profit_net` | int | `I18 − I19` | RON; negativ = pierdere |
| `marja_net` | number | derivat | `profit_net / cifra_afaceri`, fracție cu 4 zecimale (`0.3099` = 30,99%); `null` dacă `cifra_afaceri ≤ 0` |
| `nr_salariati` | int | `I20` | `null` dacă lipsește |
| `profit_per_angajat` | number | derivat | `profit_net / nr_salariati`, 2 zecimale; `null` dacă `nr_salariati` e `0` sau `null` |
| `stare` | enum | derivat | `activa / radiata / suspendata / insolventa / faliment / necunoscut` (vocabularul ETL-ului backend) |
| `stare_sursa` *nou* | text | identificare MF | valoarea brută (ex. `INREGISTRAT`), păstrată pentru trasabilitate |
| `sursa_bilant` *nou* | text | fișier | `uu`, `bl_bs_sl` sau `ir`: fișierul MF din care vine rândul |

Băncile (`web_instit_de_credit`) au alt format (rezultat în `I22`, CA în `I23`) și nu intră în acest bloc; propunem un top separat.

### Blocul `indicator_local` (o localitate × un domeniu)

| Câmp | Tip | Reguli |
|---|---|---|
| `localitate` | text | Galați + orașele benchmark (§5) |
| `cod_caen` | text | nivelul (diviziune sau clasă) îl stabilește F odată cu formula scorului (D3 în `DIRECTIE.md` al backend-ului); recomandarea e diviziunea |
| `firme_la_1000_locuitori` | number | densitatea din §7 |
| `benchmark` | number | densitatea de referință (media orașelor benchmark) |
| `gap` | number | `benchmark − firme_la_1000_locuitori` |
| `scor_oportunitate` | number | formula din §7, normalizată |

Îl calculăm noi și îl livrăm ca fișier; backend-ul îl încarcă într-un tabel separat, fără să-l recalculeze.

### Reguli comune

- `snake_case`; numere ca `number`; **lipsă = `null`, niciodată `0`**; sume în **RON** (lei, nu mii de lei; verificat pe Dacia, CUI 160796).
- Conversia în camelCase pentru frontend o face backend-ul, o singură dată, în `app/schemas/` (cu `alias_generator` din Pydantic).
- Topuri și statistici: doar firme active, cu `cifra_afaceri > 0`. Firmele cu marjă > 100% (venituri din dividende) se marchează, nu se șterg.
- Un endpoint = un tabel normalizat; fiecare agregare se calculează într-un singur loc.

Livrabilele noastre stau în `data-analysis/date/output/` (calea din rădăcina repo-ului).

---

## 10. Convenții de lucru

- **Encoding** UTF-8, diacritice românești corecte.
- **CUI**: întreg, fără `RO`, fără spații, validat cu cifra de control.
- **CAEN**: păstrăm codul din sursă + câmp `caen_versiune`; mapare explicită Rev.2 → Rev.3, fără presupuneri.
- **Localitate/județ**: normalizate la nomenclatorul INS.
- **An fiscal**: 4 cifre; documentăm dacă e an de raportare sau de exercițiu.
- **Nume fișiere**: `sursa__continut__an__versiune.csv`.
- **Fără date personale** și fără credențiale în repo.

---

## 11. Structura folderelor noastre

Tot ce e al echipei stă sub `data-analysis/`, la fel ca `backend/` și `frontend/` pentru celelalte echipe:

```
data-analysis/
├── .gitignore        # reguli doar pentru datele noastre (raw, staging, fișiere mari)
├── .gitattributes    # LF pentru csv/json/py/awk/sh; date/raw rămâne binar
├── date/
│   ├── raw/          # descărcări brute, imutabile (locale, din arhivă; în git doar SHA256SUMS.txt)
│   ├── staging/      # date intermediare (git-ignored)
│   └── output/       # livrabile finale: CSV + JSON (în git)
├── scripts/          # colectare, curățare, indicatori + requirements.txt
├── notebooks/        # explorare, grafice
├── documentatie/     # acest fișier, surse.md, dicționar de date
└── raport/           # materialul scris
```

Mediul Python se creează în rădăcina repo-ului (`.venv/` e ignorat):
`python -m venv .venv`, apoi `.venv\Scripts\python -m pip install -r data-analysis/scripts/requirements.txt`.

### Datele locale: bilanțuri brute + set derivat (nu sunt în git, se primesc separat)

Bilanțurile MF brute pe 2025 (~88 MB) și setul derivat cu toate cele 918.334 de firme
(bilanțuri + nume, județ, localitate, stare), plus băncile (~140 MB), **nu se urcă în git**.
Le distribuie **T**, într-o singură arhivă trimisă separat.

**Cum o obții:** cere arhiva direct lui **T**, pe grup sau în privat. Nu o lua din altă parte
și nu regenera datele singur fără să anunți, ca toată echipa să lucreze pe aceeași versiune.

**Ce primești:** `mf__date__2025__v1.zip` (~93 MB). Verifică întâi că e exact arhiva trimisă de T:

```powershell
(Get-FileHash .\mf__date__2025__v1.zip -Algorithm SHA256).Hash
```

Trebuie să iasă `7E82B232AC1AAD645BF10E2AD87F083655A7312B7CF607B662094A8934C1FE7C`.
Dacă iese altceva, nu o folosi și cere-o din nou.

**Unde o pui după ce o primești:** dezarhiveaz-o în `data-analysis/date/` (din rădăcina repo-ului).
Arhiva conține folderele `raw/` și `staging/`, care ajung direct la locul lor (ambele sunt ignorate de git):

```powershell
Expand-Archive .\mf__date__2025__v1.zip -DestinationPath .\data-analysis\date
```

Trebuie să obții exact fișierele:

```
data-analysis/date/
├── raw/2025/
│   ├── SHA256SUMS.txt                (vine din git, nu din arhivă)
│   ├── web_bl_bs_sl_an2025.txt
│   ├── web_instit_de_credit_an2025.txt
│   ├── web_ir_an2025.txt
│   └── web_uu_an2025.txt
└── staging/
    ├── mf__firme_identificate__2025__v1_parte1.csv
    ├── mf__firme_identificate__2025__v1_parte2.csv
    ├── mf__firme_identificate__2025__v1_parte3.csv
    ├── mf__firme_identificate__2025__v1_parte4.csv
    ├── mf__banci_identificate__2025__v1.csv
    └── mf__top50_profit__2025__v1.csv
```

Poți verifica și fișierele brute, față de `SHA256SUMS.txt` din git (în Git Bash):
`cd data-analysis/date/raw/2025 && sha256sum -c SHA256SUMS.txt` → toate trebuie să dea `OK`.

Verifică versiunea: `v1` din numele arhivei și al fișierelor trebuie să fie aceeași pentru toți. Când T trimite o versiune nouă,
o anunță pe grup, iar fișierele vechi se șterg din `raw/` și `staging/` înainte de dezarhivare.
Conținutul coloanelor și verificările făcute: [`surse.md`](surse.md), secțiunea 1, „Set derivat”.

### Bilanțurile pe mai mulți ani (2020–2025)

Pentru comparații în timp (`crestere_ca`, tendințe), **T** distribuie separat bilanțurile brute pe toți anii,
în `mf__bilanturi__2020_2025__v1.zip` (~217 MB). Arhiva conține doar `raw/<an>/` (cele 4 fișiere de bilanț pe an
și descriptorii coloanelor în `raw/<an>/descriptori/`), fără setul derivat și fără fișierele de
identificare. `SHA256SUMS.txt` din fiecare an vine din git, nu din arhivă.

Verifică arhiva înainte de dezarhivare:

```powershell
(Get-FileHash .\mf__bilanturi__2020_2025__v1.zip -Algorithm SHA256).Hash
```

Trebuie să iasă `2081AA311A6F94CFBD132C38A6B3167039B995E769A916DF094F318B23357FBD`.
Apoi dezarhiveaz-o tot în `data-analysis/date/` (fișierele 2025 sunt aceleași ca în arhiva `v1` de mai sus și pot fi suprascrise):

```powershell
Expand-Archive .\mf__bilanturi__2020_2025__v1.zip -DestinationPath .\data-analysis\date -Force
```

Verificarea pe fiecare an, în Git Bash: `cd data-analysis/date/raw/<an> && sha256sum -c SHA256SUMS.txt` → toate `OK`.
Atenție la bănci: în 2020–2023 au alt format (fără cifră de afaceri); detalii în jurnalul din [`surse.md`](surse.md).

---

## 12. Board de etape

| Etapa | Ce facem | Owner | Livrează | Termen | Status |
|---|---|---|---|---|---|
| E1 | Validare surse, descărcare, set derivat, definire schemă | **T** | `date/raw/2025/SHA256SUMS.txt`, `surse.md` §1, eșantionul `date/output/exemplu__firme_galati__2025.*`, arhiva `mf__date__2025__v1.zip` | de stabilit | 🟡 date, set derivat, eșantion și validarea ETL-ului backend (v1) gata; rămâne revalidarea după corecturile lor |
| E2 | Curățare + normalizare CUI/CAEN/localitate | **A** | raport de acoperire 2025; tabelul `stare_sursa` → `stare` (îl așteaptă backend-ul); denumirile diviziunilor CAEN; nomenclatoarele CAEN (Rev.2, Rev.3) și de localități | de stabilit | 🟡 curățarea 2025 și raportul de acoperire gata; rămân tabelul de stări și nomenclatoarele |
| E3 | Indicatori profitabilitate + topuri | **T** | `date/output/mf__top_profit__2025__v1.csv`, `mf__agregat_diviziuni__2025__v1.csv`, `mf__evolutie__2020_2025__v1.csv`, `mf__evolutie_diviziuni__2020_2025__v1.csv`, `mf__top_profit__2020_2024__v1.csv` | de stabilit | 🟡 2025 și evoluția 2020–2025 gata; rămân numărul de firme pe oraș și diviziune (pentru E5) și topul băncilor |
| E4 | Date INS + profil forță de muncă Galați | **E** | `date/output/ins__forta_munca__2025__v1.csv` (salarii, șomaj, salariați pe județe) | de stabilit | ⬜ |
| E5 | Gap analysis + benchmark orașe + scor oportunitate | **F** | populația pe municipii (Recensământ 2021, Galați + benchmark); specificația `indicator_local` cu 5 rânduri exemplu (o așteaptă backend-ul); apoi `date/output/indicator_local__2025__v1.csv` + `.json` (blocul din §9) | de stabilit | ⬜ |
| E6 | Grafice, text raport, dicționar de date, predare backend/QA | **R** | `documentatie/dictionar-date.md`, `raport/` | de stabilit | ⬜ |

Legendă: ⬜ de început · 🟡 în lucru · ✅ gata · ⛔ blocat

Coloana „Livrează” spune fișierul exact pe care îl așteaptă cei care depind de etapă. Numele propuse urmează convenția din §10;
owner-ul etapei le poate schimba, dar anunță. Termenele se stabilesc în echipă.

**Dependențe:** E3 are nevoie de E1 → E2 are nevoie de E1 → E5 are nevoie de E2 + E4 → E6 are nevoie de E3 + E5.
Paralel posibil din start: **E1 (T)** și **E4 (E)** — nu depind una de alta.
E5 poate porni fără E4: densitatea și gap-ul au nevoie doar de populație și de firmele pe oraș. Până vin datele INS, scorul e provizoriu, fără factorul forței de muncă.

---

## 13. Riscuri sub controlul nostru

| Risc | Mitigare |
|---|---|
| Formate MF/ANAF instabile între ani | parser versionat per an, testat pe 2 ani |
| CAEN Rev.2 vs Rev.3 | tabel de mapare explicit + câmp de versiune |
| Firme fără bilanț → topuri distorsionate | raport de acoperire, `null` în loc de zero |
| Suprapunere cu backend pe agregări | contract de date + un singur loc de calcul |
| Scraping blocat / rate-limit | preferăm bulk/API oficial, cache local, backoff |

---

## 14. Definition of Done

- [ ] Sursele documentate cu URL, licență, dată descărcare.
- [ ] Scripturile rulează cap-coadă pe un folder curat.
- [ ] `date/output/` respectă contractul de date.
- [ ] Dicționar de date complet.
- [ ] QA poate verifica manual 5 firme de top din sursa primară.
- [ ] Raport de acoperire pe fiecare an.
- [ ] Graficele din raport se regenerează din `date/output/`.
