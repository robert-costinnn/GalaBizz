# Surse de date

> Document canonic al echipei. Singurul loc unde ținem linkurile și statusul surselor.
> Regula: **o sursă oficială = adevăr**; agregatoarele comerciale = doar cross-check.
> Status: `⬜ de verificat` · `🟡 în lucru` · `✅ link confirmat` · `❌ indisponibil`

Căile din acest document sunt relative la folderul `data-analysis/` din rădăcina repo-ului.

Fișierele brute se descarcă în `date/raw/<an>/` și **nu se urcă în git**: T le distribuie în arhiva `mf__date_complete__2020_2025__v<n>.zip`
(vezi [README-data.md](README-data.md), secțiunea 11, „Datele locale”). În git rămâne doar `SHA256SUMS.txt`, pentru verificare
(vezi [`data-analysis/.gitignore`](../.gitignore)).

---

## 1. Bilanțuri — Ministerul Finanțelor (data.gov.ro) ✅

Set: https://data.gov.ro/dataset/situatii_financiare_2025

| Fișier | Conținut | Mărime | Descărcare |
|---|---|---|---|
| `web_uu_an2025.txt` | bilanțuri, majoritatea firmelor | ~80 MB | [link](https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/eeecc692-d914-4d3b-b7f5-d1a8a9791979/download/web_uu_an2025.txt) |
| `web_bl_bs_sl_an2025.txt` | bilanțuri, firme mari și mijlocii | ~9 MB | [link](https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/3540a9ce-6a4d-4e29-9aa1-ac909fe28ac1/download/web_bl_bs_sl_an2025.txt) |
| `web_ir_an2025.txt` | firme care raportează IFRS (Petrom, Hidroelectrica etc.) | mic | [link](https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/38a8cc80-3470-49a0-9335-7ae020d8239d/download/web_ir_an2025.txt) |
| `web_instit_de_credit_an2025.txt` | bănci | mic | [link](https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/2322b065-8e43-4cbd-b825-2f45f3718c3b/download/web_instit_de_credit_an2025.txt) |

### Structura

- Coloane: `CUI, CAEN, I1…I20`
- **Coloane esențiale:** `I13` = cifra de afaceri netă · `I18` = profit net · `I19` = pierdere netă · `I20` = număr mediu de salariați
- Explicația tuturor coloanelor: fișierele `.csv` cu același nume, din același set
- **Bănci:** coloane diferite — `I22` = profit sau pierdere, `I23` = cifra de afaceri

### Capcane cunoscute

- ⚠️ **Liberty Galați S.A. (CUI 1639739) nu are bilanț pe 2025** în setul publicat →
  nu apare în topul Galați. Trebuie menționat explicit în raport.
- ⚠️ **Bilanțurile 2025 amestecă CAEN Rev.2 cu Rev.3** → comparațiile sigure se fac pe
  **diviziuni (primele 2 cifre)**, nu pe clase (4 cifre).
- Firmele fără bilanț depus = `null`, nu zero.
- ⚠️ **CAEN fără zero în față**: codurile din diviziunile 01–09 apar cu 3 cifre (`111` = `0111`).
  Se completează la 4 cifre și se citesc ca text, niciodată ca număr.
  În `web_uu`: 24.131 de coduri cu 3 cifre, 820.076 cu 4.
- ⚠️ **Coduri Rev.3 confirmate** în date (ex. `3515`, care nu există în Rev.2).
- **Câmpuri goale** în bilanț (ex. I20 lipsește la 14.913 firme din `bl_bs_sl`): rămân `null` la parsare.
- **Valori negative** legitime: I10 (capitaluri, 14.024 de firme în `bl_bs_sl`), dar și câteva neașteptate
  (I13 cifra de afaceri < 0 la 30 de firme) → de semnalat la curățare (E2).
- Nicio firmă nu are simultan I18 > 0 și I19 > 0 → rezultat net = `I18 − I19`.

### Format confirmat (02.12.2026, pe toate cele 4 fișiere)

| Ce | Valoare |
|---|---|
| Separator | `,` |
| Encoding | ASCII (fișierele au doar CUI + cifre, fără text) |
| Sfârșit de linie | CRLF |
| Header | `CUI,CAEN,I1…I20` (bănci: `I1…I23`) |
| Unitate sume | **RON (lei)**, verificat pe Dacia (CUI 160796): I13 = 29.919.900.100 lei, consistent cu cifrele publice |
| Rânduri | `uu` 844.207 · `bl_bs_sl` 74.025 · `ir` 102 · `instit_de_credit` 61 |
| CUI duplicate | 0, nici în fișier, nici între fișiere |

Semnificația coloanelor I1–I20 (din descriptorul [`web_bl_bs_sl_an2025.csv`](https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/c4c57682-8764-4eb1-8431-0cac3ad6d7e5/download/web_bl_bs_sl_an2025.csv); `web_uu` are aceleași coloane):
I1 active imobilizate · I2 active circulante · I3 stocuri · I4 creanțe · I5 casa și conturi la bănci ·
I6 cheltuieli în avans · I7 datorii · I8 venituri în avans · I9 provizioane · I10 capitaluri – total ·
I11 capital subscris vărsat · I12 patrimoniul regiei · I13 cifra de afaceri netă · I14 venituri totale ·
I15 cheltuieli totale · I16 profit brut · I17 pierdere brută · I18 profit net · I19 pierdere netă ·
I20 număr mediu de salariați. Descriptorul nu menționează unitatea; am confirmat-o pe date.

- [x] Descărcat `web_bl_bs_sl_an2025.txt` (9 MB) ca eșantion
- [x] Confirmat separatorul și encoding-ul
- [x] Confirmată unitatea sumelor
- [x] Descărcate și celelalte 3 fișiere (`uu`, `ir`, `instit_de_credit`), cu SHA-256 în `date/raw/2025/SHA256SUMS.txt`

### Set derivat: bilanțuri + identificare (`date/staging/`, nu se urcă în git)

Generat cu [`scripts/build_firme_identificate_2025.awk`](../scripts/build_firme_identificate_2025.awk)
din cele 4 fișiere de bilanț + `date_identificare_platitori_2026` (secțiunea 2).

| Fișier | Conținut |
|---|---|
| `mf__firme_identificate__2025__v1_parte1..4.csv` | 918.334 firme (`uu` + `bl_bs_sl` + `ir`): sursa, CUI, denumire, județ, localitate, stare, CAEN pe 4 cifre, cele 20 de coloane cu nume snake_case |
| `mf__banci_identificate__2025__v1.csv` | 61 de bănci, coloanele `i1…i23` |
| `mf__top50_profit__2025__v1.csv` | top 50 după rezultat net (bănci incluse), doar firme cu cifra de afaceri > 0 |

Verificări făcute pe 02.12.2026:
- toate rândurile din surse sunt prezente, iar valorile I1–I20 sunt identice cu fișierele brute;
- topul 50 se reproduce 50/50 din fișierele brute cu filtrul `cifra_afaceri > 0`;
- **10.259 de firme fără denumire/județ** (CUI negăsit în identificare) → intră în raportul de acoperire;
- denumirile și localitățile au **diacritice cu sedilă** (`GALAŢI`, `Galaţi`) → de normalizat în E2;
- Galați: 17.911 firme cu bilanț 2025, singura în top 50 național fiind Arcada Company (locul 27);
- în top sunt firme cu marjă > 100% (ex. CUI 11653560, 38647188: venituri financiare/dividende
  mult peste cifra de afaceri) → de decis dacă le excludem sau le marcăm;
- băncile au CA definită diferit (I23) → poate merită un top separat.

Topul rămâne în `staging/` până îl regenerează scriptul din E3; abia atunci trece în `date/output/`.

---

## 2. Identificare firme (nume, județ, localitate) — MF ✅

Set: https://data.gov.ro/dataset/date_de_identificare_platitori_actualizate_iunie_2026

| Fișier | Mărime |
|---|---|
| [date_identificare_platitori_2026_a_actualizat_iulie.txt](https://data.gov.ro/dataset/74d13a1a-8a0c-4ffe-805c-c9795672df83/resource/d35a8883-b2d3-40a6-be96-2611e744e5b2/download/date_identificare_platitori_2026_a_actualizat_iulie.txt) | ~430 MB |
| [date_identificare_platitori_2026_b__actualizat_iulie.txt](https://data.gov.ro/dataset/74d13a1a-8a0c-4ffe-805c-c9795672df83/resource/bd1d0d5d-a433-48f0-92a7-fff30627ed5f/download/date_identificare_platitori_2026_b__actualizat_iulie.txt) | ~450 MB |

- Separator: `^` · Encoding: UTF-8
- Cheie de legătură cu bilanțurile: `COD_FISCAL` = `CUI`
- Coloane utile: `DENUMIRE`, `JUDET`, `LOCALITATE`, `STARE`

- [x] Descărcat și verificat separatorul pe primele 5 linii
- [x] Verificat `STARE`: 9 valori (cele mai multe `INREGISTRAT`), gol la cele 10.259 de firme fără identificare

---

## 3. Forță de muncă — INS TEMPO / ANOFM 🟡

| Indicator | Cod / sursă | Status |
|---|---|---|
| Salariu mediu net pe județe | TEMPO `FOM106E` | 🟡 |
| Șomaj pe județe | TEMPO `SOM101E` | 🟡 |
| Salariați pe activități CAEN | TEMPO (de identificat codul) | ⬜ |
| Statistici lunare șomaj | ANOFM — https://www.anofm.ro/ | ⬜ |
| Date județene Galați | DJS Galați — https://galati.insse.ro/ | ⬜ |

TEMPO Online: http://statistici.insse.ro:8077/tempo-online/

- [ ] Exportate seriile pentru Galați + județele orașelor benchmark
- [ ] Confirmat ultimul an publicat (există decalaj de ~1 an)
- [ ] Confirmat nivelul geografic minim (județ, nu oraș)

---

## 4. Populație ✅

| Sursă | Ce obținem |
|---|---|
| [Recensământ 2021 — Tabel 1.22](https://www.recensamantromania.ro/wp-content/uploads/2023/05/Tabel-1.22.xlsx) | Populația pe municipii — numitorul pentru „la 1.000 locuitori” |

- [x] Confirmat numitorul folosit: **populația rezidentă** la 1 decembrie 2021 (titlul tabelului: „Populația rezidentă pe sexe, județe, municipii, orașe, comune și sate”), nu populația după domiciliu
- [x] Extrase localitățile benchmark din tabel: `date/output/recensamant__populatie_municipii__2021__v1.csv` (`scripts/extrage_populatie_municipii_2021.py`); se ia totalul municipiului, cu localitățile componente

---

## 5. Context macro / comparații (opțional) ⬜

| Sursă | Ce obținem |
|---|---|
| Eurostat | comparații regionale NUTS2 |
| BNR | curs valutar (dacă apar sume în EUR) |

---

## 6. Agregatoare comerciale (DOAR cross-check) ⬜

> Nu sunt sursă primară. Se folosesc pentru a verifica 5–10 firme de top manual.

| Site | Utilizare |
|---|---|
| listafirme.ro | cross-check top firme |
| termene.ro | cross-check stare / CAEN |

- [ ] Verificate manual 5 firme din top vs. sursa oficială

---

## 7. Nomenclatoare 🟡

| Nomenclator | Sursă | Status |
|---|---|---|
| CAEN Rev.2 (clase/diviziuni) | Ordinul INS 337/2007 (MO 293/03.05.2007), textul de pe ANAF: [CAEN2008.htm](https://static.anaf.ro/static/10/Anaf/AsistentaContribuabili_r/CAEN2008.htm) | ✅ `date/output/caen_nomenclator_v1.csv` |
| CAEN Rev.3 (clase/diviziuni) | Ordinul INS 377/2024 (MO 385/25.04.2024), structura de pe ONRC: [CAEN_Rev.3_structura_completa.pdf](https://onrc.ro/documente/caen/CAEN_Rev.3_structura_completa.pdf) | ✅ idem |
| Corespondență CAEN Rev.2 → Rev.3 | INS: [Corespondenta-CAEN-Rev.2-CAEN-Rev.3.pdf](https://insse.ro/cms/files/CAEN/Corespondenta-CAEN-Rev.2-CAEN-Rev.3.pdf) (text din copia BNR: [1917861079.pdf](https://raportari.bnr.ro/uploads/editor/1917861079.pdf)) | ✅ coloana `schimbare_rev2_rev3` |
| Județe + localități (SIRUTA) | INS, SIRUTA S1 2026 pe data.gov.ro: [siruta_s1_2026.csv](https://data.gov.ro/dataset/721c9059-5f87-4c79-9854-a1d5c18f58d5/resource/dac903f0-32b5-489a-89e7-2c80d96cf68d/download/siruta_s1_2026.csv) | 🟡 Galați + 7 județe benchmark verificate |
| CAEN Rev.2 + Rev.3, fișier tabelar | ONRC, data.gov.ro, setul [Nomenclatoare 03.12.2026](https://data.gov.ro/dataset/nomenclatoare-03-12-2026), `n_caen.csv` | ✅ descărcat (local) |

- [x] Confirmat dacă datele de bilanț folosesc Rev.2, Rev.3 sau ambele: 2020–2023 doar Rev.2; 2024 Rev.2 + 14 firme cu coduri Rev.3; 2025 amestecat

---

## Cum descărcăm (exemplu)

```bash
# din rădăcina repo-ului
mkdir -p data-analysis/date/raw/2025
cd data-analysis/date/raw/2025
curl -O <link_din_tabel>
sha256sum *.txt > SHA256SUMS.txt
```

Fiecare descărcare se notează în jurnalul de mai jos: ce, când, de unde, cât de mare.

---

## Jurnal descărcări & decizii

| Data | Ce | Detaliu |
|---|---|---|
| 02.12.2026 | `web_bl_bs_sl_an2025.txt` | descărcat de pe data.gov.ro (link din secțiunea 1), 8.611.968 B, `Last-Modified` 11.06.2026; SHA-256 `4c429645…c9a175` |
| 02.12.2026 | `web_uu`, `web_ir`, `web_instit_de_credit` (2025) | preluate dintr-o descărcare locală a echipei; SHA-256 în `date/raw/2025/SHA256SUMS.txt`. `bl_bs_sl` din aceeași descărcare are hash identic cu cel descărcat direct |
| 02.12.2026 | decizie: unitate | sumele sunt în **RON (lei)**, nu în mii de lei (verificat pe Dacia) |
| 02.12.2026 | decizie: CAEN | citit ca text, completat la 4 cifre; comparațiile se fac pe diviziuni (2 cifre) |
| 02.12.2026 | set derivat în `staging/` | bilanțuri + identificare, 918.334 firme + 61 de bănci + top 50; verificat față de sursele brute (detalii în secțiunea 1) |
| 02.12.2026 | eșantion pentru backend | `date/output/exemplu__firme_galati__2025.csv` + `.json`: 30 de firme din Galați (top 22 după profit, 4 fără nr. salariați, 4 cu cele mai mari pierderi), în formatul din contract, generate din setul derivat la cererea backend-ului (Data Integration). Sunt doar exemple de lucru până livrăm datele reale; setul complet (~918k firme) nu se pune în git. Se regenerează cu `scripts/genereaza_esantion_backend.py` |
| 02.12.2026 | restructurare | tot ce ține de Data Analysis s-a mutat sub `data-analysis/`, cu `.gitignore` și `.gitattributes` proprii |
| 02.12.2026 | decizie: date brute în afara git | bilanțurile brute nu se mai urcă în git (push-ul de ~38 MB pica cu timeout). Se distribuie împreună cu setul derivat în `mf__date__2025__v1.zip` (~93 MB, SHA-256 `7e82b232…c1fe7c`); în git rămâne `SHA256SUMS.txt` |
| 02.12.2026 | propunere către backend: import | backend-ul are un ETL MF propriu (`backend-etl`). Am propus ca el să fie singurul import în DB, iar noi să-l validăm față de setul derivat (ETL-ul ia un singur fișier `--bilant` și a fost rulat doar pe `bl_bs_sl`) și să livrăm `indicator_local` + datele INS. În așteptarea răspunsului |
| 02.12.2026 | contract de date (README-data.md §9) | exemplu real (Arcada, 2025) în loc de zerouri; câmpuri noi propuse: `caen_diviziune`, `domeniu`, `stare_sursa`, `sursa_bilant`; vocabularul `stare` aliniat cu ETL-ul backend |
| 02.12.2026 | cifre verificate pe toate fișierele (`uu + bl_bs_sl + ir`) | CAEN cu 3 cifre: 28.528 (24.131 în `uu`); cifră de afaceri negativă: 403 firme (373 în `uu`, 30 în `bl_bs_sl`); `3515` (doar Rev.3): 110 firme |
| 02.12.2026 | Curățare E2 (A) | din `mf__date__2025__v1.zip`, SHA-256 verificat; detalii în [raport_acoperire.md](raport_acoperire.md) |
| 02.12.2026 | răspuns backend | acceptă: ETL-ul lor = singurul import, noi îl validăm; D1, D2, D4, D6 (cu `sector` = denumirea diviziunii), R10, R13, `stare_sursa`. Rămân deschise D3 (F), D5, D7 și fișierul `indicator_local` |
| 02.12.2026 | validare ETL backend (PR #9, commit `65ec8e5`) | rulat pe `uu`, `bl_bs_sl`, `ir`, fiecare separat, cu un fișier de identificare în format MF construit din setul derivat (originalele de identificare nu sunt local). **Bug critic:** cifra de control CUI cu ponderi 1..9 în loc de cheia oficială `753217532` respinge 819.434 din 918.334 de firme (inclusiv Dacia, Arcada); cu algoritmul oficial toate CUI-urile sunt valide. Cu validarea corectată local: financiarele (CA, profit net, salariați, CAEN) identice la toate firmele, top 50 identic 50/50; diferențe: `stare` = `unknown` peste tot, marjă calculată la 403 firme cu CA negativă, 256 de firme fără denumire/localitate (ghilimea neînchisă înghite linii în `csv.reader`), 393 de denumiri cu ghilimele tăiate (`clean_text`), 20 de localități trunchiate (prefixul „sat” tăiat din „Sat-Şugatag”, „Satul Vechi”), sedilă rămasă. Rezultat: `date/output/validare__etl_backend__2025__v1.csv` (4.704 diferențe) + `.json`, generate cu `scripts/valideaza_etl_backend.py` |
| 02.12.2026 | proveniență | bilanțurile au fost descărcate direct de pe data.gov.ro, 02.12.2026, 17:25–17:26, din linkurile din secțiunea 1, nemodificate (SHA-256 în `date/raw/2025/SHA256SUMS.txt`). Fișierele de identificare (secțiunea 2), folosite la setul derivat, **nu mai sunt pe disc** și nu au SHA-256 înregistrat; pentru trasabilitate trebuie descărcate din nou |
| 02.12.2026 | fișiere de identificare descărcate din nou | din linkurile din secțiunea 2: `date_identificare_platitori_2026_a_actualizat_iulie.txt` (427.574.927 B, 1.290.653 linii) SHA-256 `22b96dad…7f6c17`; `date_identificare_platitori_2026_b__actualizat_iulie.txt` (447.033.823 B, 1.357.115 linii) SHA-256 `c76ac03c…6d36a6`. UTF-8 cu BOM, CRLF, separator `^`. Hash-urile coincid cu cele notate anterior și scoase ca neverificate, deci probabil sunt fișierele folosite la setul derivat (de confirmat prin reconstruire). Au și adresa (`STRADA`, `NR`, `SECTOR`, `COD_POSTAL`): de reluat decizia D4 (`address`). Fișierele sunt locale (în afara repo-ului), lângă un `SHA256SUMS.txt` propriu |
| 02.12.2026 | bilanțuri MF 2024 | din setul data.gov.ro „Situatii financiare 2024 actualizat iunie 2026” (dataset `cc8de892-f661-4f6e-97c0-15f5271d8a13`, fișiere din 24.06.2026): `web_uu_an2024.txt` (82.772.419 B), `web_bl_bs_sl_an2024.txt` (9.499.704 B), `web_ir_an2024.txt`, `web_instit_de_credit_an2024.txt`, plus descriptorii `.csv`; SHA-256 în `date/raw/2024/SHA256SUMS.txt`. **Format identic cu 2025** (separator `,`, ASCII, CRLF, același header, aceleași semnificații I1–I20, bănci I1–I23), sume în lei (Dacia: CA 27.814.242.258). Rânduri: `uu` 885.106 · `bl_bs_sl` 83.488 · `ir` 110 · bănci 66; 968.704 firme, CUI unice. Față de 2025: 836.465 de firme în ambii ani, 132.239 doar în 2024, 81.869 doar în 2025. CAEN cu 3 cifre: 31.912; `3515` (Rev.3) nu apare deloc, deci 2024 e doar Rev.2: comparațiile 2024–2025 se fac pe diviziune |
| 02.12.2026 | bilanțuri MF 2020–2023 | de pe data.gov.ro, **cea mai nouă versiune publicată a fiecărui an**: 2020 și 2021 din setul „Situații financiare 2021” (republicate 06–07.2022; 2020 are cu ~5,5 MB mai mult decât prima versiune), 2022 din „Situații financiare 2022” (08.2023), 2023 „actualizat” din „Situații financiare 2023” (07.2025). Câte 4 fișiere pe an (`uu`, `bl_bs_sl`, `ir`, bănci) + descriptorii `.csv`; SHA-256 în `date/raw/<an>/SHA256SUMS.txt`. Firme (`uu+bl_bs_sl+ir`): 2020 815.879 · 2021 781.578 · 2022 862.663 · 2023 944.655 · 2024 968.704 · 2025 918.334; CUI unice în fiecare an, toate rândurile cu 22 de câmpuri, fără zecimale, separator `,`, ASCII, CRLF. Descriptorii I1–I20 identici în toți anii; sume în lei (Dacia, CA: 18,3 → 21,4 → 25,7 → 26,0 → 27,8 → 29,9 mld.). CAEN `3515` (Rev.3) apare doar în 2025, deci 2020–2024 sunt Rev.2. **Capcană bănci:** formatul diferă: 2020–2022 au I1–I21 (rezultatul în I21, fără cifră de afaceri), 2023 are I1–I22 (I18 = venituri totale, rezultatul în I22, fără CA), 2024–2025 au I1–I23 (rezultat I22, CA I23). Topul băncilor pe ani trebuie făcut pe rezultat, nu pe CA |
| 02.12.2026 | arhivă multi-an pentru colegi | `mf__bilanturi__2020_2025__v1.zip` (216.784.113 B, SHA-256 `2081aa31…23357fbd`): `raw/2020`…`raw/2025`, 24 de fișiere de bilanț + 24 de descriptori (cei pe 2025 descărcați acum; identici cu 2024, doar la bănci o formulare ușor diferită la I5), căi cu `/` (făcută cu `zipfile`). Verificată: `testzip` fără erori, toate cele 24 de fișiere au hash-ul din `SHA256SUMS.txt`. Fără set derivat și fără identificare. Ghidul: README-data.md §11 |
| 16.12.2026 | indicatori E3, 2025 | `date/output/mf__top_profit__2025__v1.csv` (top 100 național + top 100 județul Galați) și `mf__agregat_diviziuni__2025__v1.csv` (88 de diviziuni național, 78 în județul Galați), generate cu `scripts/calculeaza_indicatori_2025.py` din setul curățat (E2) și bilanțurile 2024 (pentru `crestere_ca`). Intră 689.666 de firme (13.755 în județul Galați): active, cu cifra de afaceri > 0 și rezultat raportat; fără bănci. Excluse: 219.507 fără cifră de afaceri pozitivă, 5.742 inactive, 3.414 fără identificare, 5 fără rezultat. Recalculat independent din fișierele brute: identic. 611.671 de firme au cifra de afaceri > 0 și în 2024 |
| 16.12.2026 | decizie: stări active | `INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE`. Restul, inclusiv starea lipsă, nu intră în topuri. De aliniat cu tabelul de corespondență `stare` (E2) |
| 16.12.2026 | capcană: diviziunile 45 și 95 | în CAEN Rev.3 diviziunea 45 (auto) dispare: comerțul trece la 46/47, reparațiile la 95. Cum 2025 amestecă versiunile, 45 scade de la 33.878 de firme (2024) la 22.857, iar 95 crește de la 5.071 la 10.130. Deci nici pe diviziune comparația nu e sigură pentru 45, 46, 47 și 95; în agregat sunt marcate `afectata_rev3 = da` |
| 16.12.2026 | serie 2020–2025 | `scripts/construieste_serie_2020_2025.py` leagă toți anii de identificare. În `date/staging/` (local): `mf__firme_serie__2020_2025__v1.csv` (5.291.813 rânduri firmă × an) și `mf__firme_identitate__2020_2025__v1.csv` (1.108.058 de firme din 1.277.245). În `date/output/`: `mf__evolutie__2020_2025__v1.csv`, `mf__evolutie_diviziuni__2020_2025__v1.csv`, `mf__top_profit__2020_2024__v1.csv` (top 100 pe an, național și județul Galați). Recalculat independent din fișierele brute, pe toți anii: identic |
| 16.12.2026 | limită: identificare | fișierul de identificare e din 2026, deci unele firme închise între timp nu au nume și județ: lipsesc 10,9% dintre firmele cu cifră de afaceri în 2020, 2,4% în 2024, 0,5% în 2025. Ca sumă contează puțin (cel mult 1,2% din cifra de afaceri, în 2021). Numărul de firme din Galați în anii vechi e deci subestimat; sumele se pot folosi. Seria nu filtrează după stare, ca să nu piardă firmele închise ulterior, deci 2025 diferă puțin de `mf__agregat_diviziuni__2025__v1.csv` |
| 16.12.2026 | capcană: valori imposibile în sursă | CUI 42443305, 2020: cifră de afaceri 300.000.000.000.000 lei și profit 291.000.000.000.000 (restul țării la un loc: 1.676 mld. lei); firma e scoasă din calculele pe 2020. Numărul de salariați e absurd la 11 rânduri (ex. CUI 36091166, 2021: 777.777.777.777.777); se ignoră doar salariații. Regulile sunt în antetul scriptului, iar în serie rândurile sunt marcate în `valoare_suspecta` |
| 16.12.2026 | capcană: Liberty Galați | domină totalul județului: profit 1,36 mld. lei în 2021, pierderi 0,82 mld. (2022), 2,25 mld. (2023) și 1,62 mld. (2024), fără bilanț pe 2025. Saltul profitului pe județ din 2024 în 2025 (0,63 → 2,49 mld.) vine aproape tot din lipsa ei; fără Liberty e 2,25 → 2,49 mld. Pentru grafice se folosește nivelul `judet_galati_fara_liberty` |
| 16.12.2026 | seturi identificate 2020–2024 | `scripts/construieste_seturi_identificate.py` face pentru 2020–2024 aceleași seturi ca pentru 2025 (firme + bănci). Test: din fișierele de identificare descărcate din nou se reproduce setul 2025 v1 exact (918.334 de rânduri, 0 diferențe), deci proveniența lui e confirmată. Fără nume: 15,8% din firme în 2020, 13,1% în 2021, 10,3% în 2022, 7,7% în 2023, 4,5% în 2024 |
| 16.12.2026 | arhiva completă | `mf__date_complete__2020_2025__v1.zip` (673.319.673 B, SHA-256 `a4c5bd0f…a21ce6`): brute + descriptori, seturi identificate pe toți anii, 2025 curățat, seria, livrabilele E3. Înlocuiește cele două arhive anterioare. Verificată prin dezarhivare: toate fișierele au hash-ul corect. Ghidul: README-data.md §11 |
| 16.12.2026 | populație municipii, RPL 2021 | `Tabel-1.22.xlsx` de pe recensamantromania.ro, 810.548 B, SHA-256 `3f866efe…79f983`, în `date/raw/recensamant2021/` (local; în git doar `SHA256SUMS.txt`). Populație **rezidentă** |
| 16.12.2026 | `indicator_local` 2025 (E5, F) | `date/output/indicator_local__2025__v1.csv` + `.json`, 704 rânduri (8 orașe × 88 de diviziuni, inclusiv cele cu 0 firme), generate cu `scripts/calculeaza_indicator_local_2025.py` din `staging/mf__firme_curate__2025__v1_parte*.csv` (arhiva v1, SHA-256 verificat). Firme cu cifra de afaceri > 0 și stare activă, după județ și localitate (sediul social). Totalurile pe oraș coincid cu cele de control; renumărare independentă: identic. Scor provizoriu, fără forța de muncă |
| 16.12.2026 | decizie D3: prag minim | **100 de firme** în cele 7 orașe de comparație la un loc. Topul 10 e identic pentru pragurile 30–100; detalii în `specificatie-indicator_local.md` |
| 16.12.2026 | clasament orașe 2025 (R6, F) | `date/output/clasament_orase__2025__v1.csv` + `.json`, generate cu `scripts/calculeaza_clasament_orase_2025.py` din setul curățat 2025 și populația RPL 2021; 7 criterii, ponderi egale, media locurilor. Totalurile pe oraș coincid cu cele de control; cifra de afaceri, profitul și salariații pe locuitor recalculate independent: identic. Galați iese pe locul 7 din 8. Atenție: cea mai mare firmă are 42,9% din cifra de afaceri a Craiovei și 29,8% din a Bacăului; fără ea, Galați rămâne tot pe locul 7 la cifra de afaceri pe locuitor |
| 16.12.2026 | nomenclatoare ONRC | data.gov.ro, setul [Nomenclatoare 03.12.2026](https://data.gov.ro/dataset/nomenclatoare-03-12-2026), CC BY 4.0, în `date/raw/nomenclatoare_onrc_2026-12-03/` (local): `n_caen.csv` (276.396 B, SHA-256 `45f207eb6634eea667c8450e20ac8197743ba7ec2371d19a269b20e24f07b34f`), `n_stare_firma.csv`, `n_versiune_caen.csv`. UTF-8 cu BOM, CRLF, separator `^`, spații în câmpurile goale. `VERSIUNE_CAEN`: 2 = Rev.2 (615 clase, 88 de diviziuni), 3 = Rev.3 (651 de clase, 87 de diviziuni). `n_stare_firma.csv` are stările ONRC, nu valorile `STARE` de la MF |
| 16.12.2026 | capcană: clase CAEN cu sens schimbat | același cod de 4 cifre poate însemna altceva în Rev.3: 4781 era comerț alimentar la standuri, acum e comerț cu autovehicule; 4791 era vânzare prin internet, acum e intermediere. Cum 2025 amestecă versiunile, denumirea clasei nu e sigură. **Decizie:** `sector` = denumirea diviziunii, din Rev.3; diviziunea 45 ia denumirea din Rev.2 |
| 16.12.2026 | fișier pentru frontend | `scripts/genereaza_date_frontend.py` face `frontend__firme_judet_galati__2020_2025__v1.json`: 21.400 de firme din județul Galați cu cel puțin un bilanț în 2020–2025, 95.726 de bilanțuri, 10,5 MB, în formatul `CompanyDetail` din `frontend/src/api.ts`. Lipsă = `null`: cifra de afaceri la 13.977 de bilanțuri, salariații la 26.689. Recalculat independent din bilanțurile brute: 0 diferențe. **Decizie:** adresa se oprește la stradă, număr, bloc, localitate și cod poștal; fără scară, etaj, apartament și detalii, pentru că multe sedii sunt locuințe, iar repo-ul e public. 144 de firme nu au adresă. În `date/output/` |
| 16.12.2026 | stabilitatea topului `indicator_local` (E5, F) | `date/output/indicator_local__stabilitate__2025__v1.csv`, generat cu `scripts/testeaza_stabilitate_top_2025.py`: 5 variante (media, mediana, fără Cluj-Napoca, orașe similare, gap nenormalizat), prag D3 = 100. Varianta de bază reproduce exact topul din `indicator_local__2025__v1`; varianta „orașe similare” verificată de mână pe 62, 64 și 86. Stabile în toate variantele: 70, 69, 73, 86, 68. IT (62): locul 1 în 4 variante, 16 față de orașele similare. 64 urcă pe locul 1 față de orașele similare, dar pe volume mici (26 de firme în Galați) |
| 16.12.2026 | evoluția gap-ului 2020–2025 (E5, F) | `date/output/indicator_local__evolutie__2020_2025__v1.csv` (516 rânduri, Galați × an × diviziune), generat cu `scripts/calculeaza_evolutie_gap_2020_2025.py` din seria 2020–2025 și identitatea 2026. Verificat cu o numărare separată (awk): identic, cu excepția a 2 firme cu virgulă în nume pe care awk-ul nu le citește corect. Domeniile stabile din top au gap-ul aproape constant (68, 69, 70, 73: 37–56%); 86 se închide încet (54% → 48%), 72 se închide (80% → 62%), 62 crește ușor (62% → 65–67%), iar 33 trece de la peste benchmark (−12% în 2020) la 33% lipsă în 2025 |
| 16.12.2026 | tabel `stare` (E2) | `date/output/stare_mapare_v1.csv` (`stare_sursa`, `stare`, `observatii`), făcut cu `scripts/corespondenta_stare.awk` din identificarea 2026 și seturile identificate 2020–2025: aceleași 10 valori `STARE` în toți anii. `INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE` → `activa`, `SUSPENDARE ACTIVITATE` → `suspendata`, `RADIERE` → `radiata` (ca în PR #13 backend); **decizie**: `DIZOLVARE FARA LICHIDARE(FUZIUNE)`, `(DIVIZARE)` și `LICHIDAT` → `radiata`; `DIZOLVARE CU LICHIDARE(INCEPUT LICHIDARE)` (lichidare voluntară în curs) și `MODIFICARE PUBLICI` (instituții publice) → `necunoscut`; starea goală → `necunoscut`. Numărători pe ani în [raport_acoperire.md](raport_acoperire.md) §6 |
| 16.12.2026 | surse CAEN (E2) | descărcate pe 16.12.2026: Rev.2 = `CAEN2008.htm` de pe ANAF (textul Ordinului INS 337/2007, 1.277.817 B, SHA-256 `f9a4295c…7b7fa4`); Rev.3 = `CAEN_Rev.3_structura_completa.pdf` de pe ONRC (Ordinul INS 377/2024, 946.578 B, `df0adb1d…41656e`); corespondența INS Rev.2 → Rev.3: insse.ro respinge descărcarea automată (403), deci textul e din copia BNR (585.122 B, `30b5394a…c8e0e4`), cu același număr de pagini (29) și același conținut ca PDF-ul INS deschis în browser (`6f7a7cb4…7619a1`). Fișierele sunt locale, nu în git |
| 16.12.2026 | nomenclator CAEN (E2) | `date/output/caen_nomenclator_v1.csv`, făcut cu `scripts/nomenclator_caen.awk`: Rev.2 88 diviziuni + 615 clase, Rev.3 87 + 651 (numerele oficiale; scriptul se oprește dacă diferă). Denumirile ca în sursă (inclusiv greșelile de tipar ale ONRC, ex. „spotive”), doar diacriticele cu virgulă. Neregulă în sursa Rev.2: la diviziunea 77 lipsește codul. Rev.3 4689 nu apare în tabelul de corespondență INS. Coloana `schimbare_rev2_rev3`: 26 de clase au **alt sens** cu același cod (ex. 3512–3514, 4671–4673, 4781–4782), 170 se schimbă parțial. Acoperire: toate cele 88 de diviziuni și 757 de coduri din 2025 (547 în județul Galați) au denumire; în 2024, 14 firme au deja coduri Rev.3 |
| 16.12.2026 | Curățare E2 2020–2024 | `scripts/curatare_firme_2025.awk` primește anul (`AN=<an>`, implicit 2025; pe 2025 dă aceleași fișiere, verificat cu `cmp`). Rulat pe seturile identificate 2020–2024 din `mf__date_complete__2020_2025__v1.zip`: toate rândurile păstrate (815.879 · 781.578 · 862.663 · 944.655 · 968.704), CUI/CAEN invalide 0. Detalii în [raport_acoperire.md](raport_acoperire.md) §5 |
| 16.12.2026 | SIRUTA (E2) | INS, SIRUTA S1 2026 (`siruta_s1_2026.csv`, data.gov.ro, 892.897 B, SHA-256 `f443e49a…af72c6`, local). `scripts/verifica_siruta.awk` compară localitățile din setul curățat 2025 cu nivelurile 2 și 3 din SIRUTA, în același județ: Galați 166 din 168 de denumiri exacte; cele 7 orașe benchmark exacte; 282 de nepotriviri în total, listate în `date/output/siruta__nepotriviri_localitati__2025__v1.csv`, **necorectate**. Detalii în [raport_acoperire.md](raport_acoperire.md) §8 |
| 16.12.2026 | validare ETL backend, v2 | `backend` la `d4f3508` (PR #12–#15) și PR #16 la `1c97c33`, pe bilanțurile 2025 și fișierele originale de identificare. 918.334 din 918.334 de firme trec, 0 respinse; financiarele, CAEN, marja și denumirile: 0 diferențe; top 50 identic; stările mapate (126 de firme cu stări rare rămân `necunoscut`). Diferențe rămase: 3.101 localități, toate „Tîrgu Mureș” scris corect de ETL, și 19 județe `1.Eroare` devenite `null`. PR #16 (cele 3 fișiere într-o rulare) dă date identice. Deschis: localitățile au mai multe scrieri (24.108 doar cu majuscule). `date/output/validare__etl_backend__2025__v2.csv` + `.json` |
| 16.12.2026 | corectură: rezultatul băncilor în 2022 | în 2022 rezultatul e în **I20**, nu în I21: descriptorul MF pe 2022 e cel vechi, dar fișierul are în plus „Venituri totale” în I18, ca în 2023. I21 e gol sau 0, deci ar fi dat profit 0 la toate băncile mari. Câmpul sigur e **I17** („Profit sau pierdere aferent exercițiului”): egal cu rezultatul final la toate băncile, în toți anii 2020–2025 |
| 16.12.2026 | topul băncilor (E3) | `date/output/mf__top_banci__2020_2025__v1.csv` (398 de rânduri, toate băncile pe fiecare an), generat cu `scripts/calculeaza_top_banci_2020_2025.py`. Verificat pe fișierele brute: 0 diferențe. Cifra de afaceri există doar din 2024. Limite în sursă: BRD lipsește din fișierul pe 2021; CUI 13710450 nu are rezultat raportat în 2020 și 2021; 5 bănci nu au denumire, pentru că lipsesc din identificarea 2026 |
| 16.12.2026 | localități corectate + `caen_versiune` (E2) | `scripts/verifica_siruta.awk` rulat pe toate județele și pe 2020–2025: `date/output/siruta__nepotriviri_localitati__2020_2025__v2.csv` (1.326 denumiri, cu `corectura_sigura` și `localitate_corectata`). **Decizie:** se aplică doar corecturile sigure (un singur candidat SIRUTA; doar diacritice/cratime adăugate sau i/î → â); denumirea din sursă rămâne în `localitate_originala`; cele neclare rămân în listă. `scripts/normalizeaza_firme_v2.awk` face `mf__firme_curate__<an>__v2_parte<n>.csv` (local) cu `localitate` corectată și `caen_versiune`: 2020–2023 Rev.2; 2024 Rev.3 doar pentru codurile exclusiv Rev.3 (14 firme); 2025 `ambiguu` când codul există în ambele versiuni. Regulile au fost stabilite cu echipa. |
| 16.12.2026 | decizii E2: localități neclare și CAEN 2024 | Denumirile neclare și `lipsa` (190, 6.255 de rânduri, niciuna în Galați) rămân ca în sursă, cu două corecturi manuale în `scripts/normalizeaza_firme_v2.awk`: `Ha_eg` → `Hațeg` (Hunedoara, 118 rânduri), `Basarabi` → `Murfatlar` (Constanța, 54). CUI 655: 6420/6421 = holding în ambele versiuni, nimic de schimbat. CUI 1590236: 7210 doar în 2024 (altfel 7120), probabil greșeală în bilanț; codul din sursă rămâne, notat în raport (§8.2). Bănci: profitul se ia din I17 (același sens în 2020–2025); I21, indicat de descriptorul MF pentru 2022, e gol sau 0. Setul v2 intră în următoarea versiune a arhivei. |
