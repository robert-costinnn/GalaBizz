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

#### Stabilitatea topului

Topul 10 din `indicator_local` se recalculează în 5 variante: media celor 7 orașe (baza), mediana, fără Cluj-Napoca,
doar orașele fără marile centre universitare și IT (Constanța, Craiova, Brăila, Bacău) și gap-ul nenormalizat.
Un domeniu e **stabil** dacă intră în top 10 în toate cele 5. Pe 2025 sunt stabile 70, 69, 73, 86 și 68;
IT-ul (62) e primul în 4 variante, dar coboară pe locul 16 față de orașele similare: gap-ul lui vine din Cluj-Napoca, Iași și Timișoara.
Livrabil: `date/output/indicator_local__stabilitate__2025__v1.csv` (`scripts/testeaza_stabilitate_top_2025.py`).

#### Evoluția gap-ului 2020–2025

Același gap, pe fiecare an, din seria lui T (`staging/mf__firme_serie__2020_2025__v1.csv` + identitatea 2026), cu populația RPL 2021.
Intră firmele cu cifră de afaceri > 0 și rezultat raportat, fără filtru de stare (ca în serie), deci 2025 diferă puțin de `indicator_local`.
Anii vechi sunt subestimați în toate orașele (firme închise fără identificare); de aceea se citește `gap_relativ` (gap / benchmark), nu densitatea.
Pe 2025 diviziunile 45, 46, 47, 95 au `comparabil = nu`.
Livrabil: `date/output/indicator_local__evolutie__2020_2025__v1.csv` (`scripts/calculeaza_evolutie_gap_2020_2025.py`).

### Comparație orașe (R6)

Galați și cele 7 orașe benchmark, pe 2025, aceleași firme ca în `indicator_local` (sediul social). Șapte criterii, toate „mai mare = mai bine”:
firme la 1.000 de locuitori, cifra de afaceri și profitul net pe locuitor, ponderea firmelor profitabile, marja mediană,
salariați (din bilanț) la 1.000 de locuitori și diversitatea domeniilor (indice Shannon pe diviziuni, 0–1).
Fiecare oraș primește locul 1–8 la fiecare criteriu; clasamentul final e după media locurilor, cu ponderi egale.
Livrabil: `date/output/clasament_orase__2025__v1.csv` + `.json` (`scripts/calculeaza_clasament_orase_2025.py`).
Cifrele pe locuitor sunt trase de firmele mari cu sediul în oraș (o singură firmă are 43% din cifra de afaceri a Craiovei și 30% din a Bacăului).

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
| `cod_caen` | text(2) | diviziunea CAEN, ca text (`01`, nu `1`) |
| `nr_firme` | int | firme active cu cifra de afaceri > 0, cu sediul în localitate; `0` e valoare reală (în API: `companiesCount`) |
| `firme_la_1000_locuitori` | number | densitatea din §7; populația rezidentă, RPL 2021 |
| `benchmark` | number | media densităților din celelalte 7 orașe (mediana e în câmpul `benchmark_mediana`) |
| `gap` | number | `benchmark − firme_la_1000_locuitori` |
| `scor_oportunitate` | number | formula din §7, normalizată 0–1; provizoriu, fără forța de muncă; `null` sub pragul minim |
| `incredere` | text | `scazuta` / `medie` / `ridicata`, după volumul din orașele de comparație (în API: `confidence`) |

Îl calculăm noi și îl livrăm ca fișier; backend-ul îl încarcă într-un tabel separat, fără să-l recalculeze.
Specificația completă (exemple, reguli, pragul minim D3 = 100 de firme): [`specificatie-indicator_local.md`](specificatie-indicator_local.md).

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

### Datele locale: arhiva completă 2020–2025 (nu e în git, se primește separat)

Bilanțurile MF brute, seturile cu numele firmelor și seria pe toți anii (~1,7 GB) **nu se urcă în git**.
Le distribuie **T**, într-o singură arhivă: `mf__date_complete__2020_2025__v1.zip` (~673 MB).
Ea înlocuiește arhivele `mf__date__2025__v1.zip` și `mf__bilanturi__2020_2025__v1.zip`; cine le are deja nu trebuie
să șteargă nimic, fișierele comune sunt identice.

**Descărcare:** [SwissTransfer](https://www.swisstransfer.com/dl/01a27f52-595f-7a9f-815b-fa4b35f40679) (urcată pe 16.12.2026, **expiră în jur de 31.12.2026**). După expirare,
cere link nou de la **T**. Nu regenera datele singur fără să anunți, ca toată echipa
să lucreze pe aceeași versiune. Pentru grafice și scor nu ai nevoie de arhivă: cifrele calculate sunt în `date/output/`.

Verifică întâi că e exact arhiva trimisă de T:

```powershell
(Get-FileHash .\mf__date_complete__2020_2025__v1.zip -Algorithm SHA256).Hash
```

Trebuie să iasă `A4C5BD0FF2F5798784B179B0C5E515865DC51284576D99F2E627971395A21CE6`.
Dacă iese altceva, nu o folosi și cere-o din nou. Apoi dezarhiveaz-o în `data-analysis/date/` (din rădăcina repo-ului):

```powershell
Expand-Archive .\mf__date_complete__2020_2025__v1.zip -DestinationPath .\data-analysis\date -Force
```

| În arhivă | Ce conține |
|---|---|
| `raw/<an>/` | bilanțurile brute 2020–2025 (4 fișiere pe an) și descriptorii coloanelor |
| `staging/mf__firme_identificate__<an>__v1_parte*.csv` | toate firmele din an, cu nume, județ, localitate, stare și cele 20 de coloane; același format în toți anii |
| `staging/mf__banci_identificate__<an>__v1.csv` | băncile, separat; coloanele diferă între ani (vezi jurnalul din [`surse.md`](surse.md)) |
| `staging/mf__firme_curate__2025__v1_parte*.csv` | 2025 curățat (E2) |
| `staging/mf__firme_serie__2020_2025__v1.csv` + `mf__firme_identitate__2020_2025__v1.csv` | toți anii la un loc, coloanele esențiale; se leagă prin `cui` |
| `output/` | livrabilele E3, aceleași ca în git |
| `staging/CITESTE.txt`, `staging/SHA256SUMS_arhiva.txt` | explicații și hash-ul fiecărui fișier |

Verificarea fișierelor, în Git Bash: `cd data-analysis/date && sha256sum -c staging/SHA256SUMS_arhiva.txt` → toate `OK`.

Numele, județul și starea sunt din identificarea 2026. Firmele închise între timp pot să nu aibă nume
(15,8% din firme în 2020, 4,5% în 2024, 1,1% în 2025); bilanțul lor e complet.
Când T trimite o versiune nouă, o anunță pe grup.

#### Pentru agenți AI care lucrează cu datele

1. **Ai nevoie de arhivă?** Pentru topuri, domenii și evoluție, nu: citește CSV-urile din `data-analysis/date/output/`.
   Arhiva trebuie doar pentru calcule noi la nivel de firmă (de exemplu firme pe oraș și domeniu).
2. **Descărcarea** se face din pagina de mai sus, cu un browser; accesul direct la API-ul SwissTransfer răspunde 403.
   Dacă nu ai browser, cere-i utilizatorului să o descarce. Sunt ~673 MB arhivați și ~1,7 GB dezarhivați.
3. **Verifică SHA-256** (valoarea de mai sus) înainte de dezarhivare. Dacă diferă, oprește-te.
4. **Dezarhivează în `data-analysis/date/`.** `raw/` și `staging/` sunt ignorate de git: nu le adăuga cu `git add -f`.
5. **De unde începi:**
   - un singur an, toate coloanele: `staging/mf__firme_identificate__<an>__v1_parte*.csv` (citește toate părțile);
   - mai mulți ani: `staging/mf__firme_serie__2020_2025__v1.csv`, legat prin `cui` de `mf__firme_identitate__2020_2025__v1.csv`;
   - orașe, pe 2025: `staging/mf__firme_curate__2025__v1_parte*.csv`, singurul set cu localitățile curățate complet.
6. **Reguli de citire** (greșelile frecvente):
   - UTF-8, separator `,`; codul CAEN se citește ca **text** (`0111`, nu `111`);
   - câmp gol = lipsă, **nu 0**; sume în lei, nu în mii de lei;
   - în seturile `identificate`, rezultatul net = `profit_net − pierdere_neta`; în `curate` și în serie, `profit_net` e deja calculat;
   - în serie, sari peste rândurile cu `valoare_suspecta = cifra_afaceri`, iar la `nr_salariati` ignoră doar salariații;
   - numele, județul și starea sunt din 2026; lipsa lor nu înseamnă că firma nu a existat;
   - comparațiile pe domenii se fac pe diviziune (2 cifre), dar nu pentru 45, 46, 47 și 95 între 2024 și 2025;
   - pentru Galați în timp, arată și varianta fără Liberty (CUI 1639739), care nu are bilanț pe 2025;
   - băncile sunt separate, iar coloanele lor diferă între ani.
7. **Refacerea datelor:** `scripts/construieste_seturi_identificate.py`, `curatare_firme_2025.awk`, `construieste_serie_2020_2025.py` și
   `calculeaza_indicatori_2025.py`; intrările și regulile sunt în antetul fiecăruia. Fișierele MF de identificare nu sunt în arhivă
   (linkurile sunt în [`surse.md`](surse.md), secțiunea 2).
8. Nu publica nume de persoane fizice: în setul 2025 există 7 plătitori marcați PF în identificare.

---

## 12. Board de etape

| Etapa | Ce facem | Owner | Livrează | Termen | Status |
|---|---|---|---|---|---|
| E1 | Validare surse, descărcare, set derivat, definire schemă | **T** | `date/raw/2025/SHA256SUMS.txt`, `surse.md` §1, eșantionul `date/output/exemplu__firme_galati__2025.*`, arhiva `mf__date_complete__2020_2025__v1.zip` | de stabilit | 🟡 date, set derivat, eșantion și validarea ETL-ului backend (v2, `validare__etl_backend__2025__v2`: 0 diferențe la cifre) gata; rămâne verificarea importului în baza de date |
| E2 | Curățare + normalizare CUI/CAEN/localitate | **A** | raport de acoperire 2025; tabelul `stare_sursa` → `stare` (îl așteaptă backend-ul); denumirile diviziunilor CAEN; nomenclatoarele CAEN (Rev.2, Rev.3) și de localități | de stabilit | 🟡 gata: curățarea 2020–2025, raportul de acoperire 2025, `date/output/stare_mapare_v1.csv`, `date/output/caen_nomenclator_v1.csv` (Rev.2 + Rev.3, cu schimbările dintre versiuni), localitățile comparate cu SIRUTA pe toate județele (`date/output/siruta__nepotriviri_localitati__2020_2025__v2.csv`), corecturile de localitate și `caen_versiune` în setul curățat v2 (local, intră în următoarea arhivă); rămân raportul de acoperire pe 2020–2024 și curățarea băncilor |
| E3 | Indicatori profitabilitate + topuri | **T** | `date/output/mf__top_profit__2025__v1.csv`, `mf__agregat_diviziuni__2025__v1.csv`, `mf__evolutie__2020_2025__v1.csv`, `mf__evolutie_diviziuni__2020_2025__v1.csv`, `mf__top_profit__2020_2024__v1.csv`, `mf__top_banci__2020_2025__v1.csv`, `frontend__firme_judet_galati__2020_2025__v1.json` | de stabilit | ✅ topuri firme și bănci, agregate și evoluție 2020–2025, firmele din județ pentru frontend |
| E4 | Date INS + profil forță de muncă Galați | **E** | `date/output/ins__forta_munca__2025__v1.csv` (salarii, șomaj, salariați pe județe) | de stabilit | ⬜ |
| E5 | Gap analysis + benchmark orașe + scor oportunitate | **F** | populația pe municipii (Recensământ 2021, Galați + benchmark); specificația `indicator_local` cu 5 rânduri exemplu (o așteaptă backend-ul); apoi `date/output/indicator_local__2025__v1.csv` + `.json` (blocul din §9) | de stabilit | 🟡 populația, specificația, `indicator_local__2025__v1` (prag D3 = 100) clasamentul orașelor (R6), testul de stabilitate și evoluția gap-ului 2020–2025 gata; rămâne factorul forței de muncă (după E4) |
| E6 | Grafice, text raport, dicționar de date, predare backend/QA | **R** | `documentatie/dictionar-date.md`, `raport/` | de stabilit | 🟡 v0.3: dicționar v1.3 (include E2/E3/E5, §2.8–§2.18, întrebările #4/#5/#9 rezolvate), raport cu 12 grafice + 12 tabele (cap. 1–3 și 5–6 complete, cap. 4 „de completat” după E4), `dependencies.md` (ghid de integrare + secțiune agenți AI), mesaje actualizate pentru frontend și QA, `scripts/genereaza_grafice.py` + `scripts/verifica_raport.py` (178 verificări); rămân cap. 4 (E4) și versiunea finală |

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
