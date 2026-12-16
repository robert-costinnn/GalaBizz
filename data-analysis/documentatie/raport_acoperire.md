# Raport de acoperire — bilanțuri 2025

Descărcat: 02.12.2026 · Surse: vezi [`surse.md`](surse.md), secțiunile 1 și 2.
Acoperă doar anul 2025; anii anteriori nu au fost descărcați.

## Pe scurt

Avem 918.395 de firme și bănci. La 98,9% știm numele și județul.
CUI-urile sunt corecte și fără repetări. Problema principală: localitățile sunt scrise în mai multe feluri.

## 1. Câte avem

| Fișier | Rânduri | Fără nume și județ | Cifră de afaceri > 0 |
|---|---:|---:|---:|
| `web_uu` (majoritatea firmelor) | 844.207 | 9.266 | 635.419 |
| `web_bl_bs_sl` (mari și mijlocii) | 74.025 | 993 | 63.312 |
| `web_ir` (IFRS) | 102 | 0 | 96 |
| `web_instit_de_credit` (bănci) | 61 | 0 | 61 |
| **Total** | **918.395** | **10.259** | **698.888** |

## 2. Ce am verificat

| Verificare | Rezultat |
|---|---|
| CUI repetat | 0 |
| CUI cu cifra de control greșită | 0 |
| CAEN lipsă | 0 (zeroul din față lipsește în sursă: `610` = `0610`) |
| Fără nume și județ | 10.259 (1,1%) |
| Județ greșit (`1.Eroare`) | 19 |
| Cifră de afaceri necompletată | 188.322 (20,5%) |
| Cifră de afaceri = 0 | 30.782 (3,4%) |
| Cifră de afaceri negativă | 403 |
| Număr de salariați necompletat | 338.618 (36,9%) |
| Sume | în lei (verificat pe firme cunoscute) |

„Necompletat” rămâne `null`; nu se transformă în 0.
Băncile nu raportează numărul de salariați în acest fișier.

## 3. Galați

| Indicator | Valoare |
|---|---:|
| Firme în județ | 17.911 |
| Cu cifră de afaceri > 0 | 13.826 |
| Fără număr de salariați | 6.271 |
| Firme în municipiu | 10.993 |

Municipiul apare scris în 4 feluri: `Galaţi` (10.097), `Galati` (341), `GALAŢI` (311), `GALATI` (244).
Înainte de curățare, căutarea după `Galaţi` pierdea 896 de firme. După curățare, toate cele 10.993 apar ca `Galați`.

## 4. Limite

- Liberty Galați (CUI 1639739) nu are bilanț pe 2025 în set.
- PFA-urile, întreprinderile individuale și instituțiile publice nu apar.
- Firmele sunt numărate la sediul social: lanțurile naționale apar în alt oraș.
- Codurile CAEN Rev.2 și Rev.3 sunt amestecate: comparăm doar pe primele 2 cifre.

## 5. Curățare făcută (02.12.2026)

Script: [`curatare_firme_2025.awk`](../scripts/curatare_firme_2025.awk). Fișierele lui T nu se modifică.
Rezultat: `date/staging/mf__firme_curate__2025__v1_parte1..4.csv` (nu se urcă în git). Băncile nu sunt incluse.

| Ce | Rezultat |
|---|---:|
| Firme | 918.334 (niciuna pierdută) |
| Denumiri corectate | 26.583 |
| Județe rescrise | 908.075 |
| Localități rescrise | 507.263 |
| Scrieri diferite de localități | 18.932 → 11.796 |
| `1.Eroare` la județ, lăsat gol | 19 |
| `profit_net` gol (lipsesc și profitul, și pierderea) | 1.057 |
| CUI sau CAEN invalid | 0 |

Vânzările, profitul, salariații, CAEN și starea sunt identice cu fișierele lui T.
Cele 30 de firme din exemplul pentru backend apar toate.


### 2020–2024 (16.12.2026)

Același script, cu anul ca parametru (`AN=2024`); rulat din nou pe 2025, dă exact fișierele de mai sus.
Intrare: seturile identificate ale lui T din arhiva `mf__date_complete__2020_2025__v1.zip` (SHA-256 verificat).
Rezultat: `date/staging/mf__firme_curate__<an>__v1_parte*.csv` și `curatare_log__<an>.csv` (nu se urcă în git).

| An | Firme (niciuna pierdută) | Denumiri corectate | Localități rescrise | Fără județ | `1.Eroare` golit | `profit_net` gol |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 815.879 | 21.899 | 392.912 | 128.658 | 4 | 1.263 |
| 2021 | 781.578 | 20.861 | 386.555 | 102.229 | 11 | 979 |
| 2022 | 862.663 | 23.960 | 434.761 | 89.067 | 12 | 1.144 |
| 2023 | 944.655 | 26.470 | 488.720 | 72.621 | 13 | 1.365 |
| 2024 | 968.704 | 27.593 | 516.793 | 43.957 | 15 | 1.333 |

CUI și CAEN invalide: 0 în toți anii. „Fără județ” = firme care lipsesc din identificarea 2026 (închise între timp).
Municipiul Galați apare peste tot ca `Galați` (8.629 de firme în 2020 … 11.115 în 2024); 42 de județe în toți anii.

## 6. Starea firmei (16.12.2026)

Tabel: [`date/output/stare_mapare_v1.csv`](../date/output/stare_mapare_v1.csv) (`stare_sursa`, `stare`, `observatii`),
făcut cu [`corespondenta_stare.awk`](../scripts/corespondenta_stare.awk) din fișierele de identificare MF 2026 și seturile identificate 2020–2025.
Leagă fiecare valoare brută de `stare` din contract (README-data.md §9). Scriptul se oprește dacă apare o valoare nouă.

| `stare_sursa` | `stare` | 2020 | 2024 | 2025 |
|---|---|---:|---:|---:|
| `INREGISTRAT` | `activa` | 558.800 | 784.861 | 783.292 |
| `TRANSFER(SOSIRE)` | `activa` | 61.002 | 70.785 | 64.919 |
| `RELUARE ACTIVITATE` | `activa` | 31.639 | 32.950 | 30.001 |
| `SUSPENDARE ACTIVITATE` | `suspendata` | 34.130 | 35.630 | 29.715 |
| `RADIERE` | `radiata` | 11 | 25 | 22 |
| `DIZOLVARE FARA LICHIDARE(FUZIUNE)` | `radiata` | 1.629 | 499 | 109 |
| `DIZOLVARE FARA LICHIDARE(DIVIZARE)` | `radiata` | 1 | 1 | 0 |
| `LICHIDAT` | `radiata` | 0 | 1 | 1 |
| `DIZOLVARE CU LICHIDARE(INCEPUT LICHIDARE)` | `necunoscut` | 12 | 12 | 10 |
| `MODIFICARE PUBLICI` | `necunoscut` | 5 | 4 | 6 |
| gol (CUI-ul lipsește din identificare) | `necunoscut` | 128.650 | 43.936 | 10.259 |

- În toți anii apar aceleași 10 valori; `insolventa` și `faliment` nu apar niciodată.
- Primele 5 rânduri sunt cele din PR #13 al backend-ului; celelalte 5 au fost decise pe 16.12.2026 (motivul e în `observatii`).
- Un rând din fișierul de identificare `b` (CUI 38487826) e rupt de un salt de linie în adresă; scriptul îl sare.

## 7. Nomenclatorul CAEN (16.12.2026)

Tabel: [`date/output/caen_nomenclator_v1.csv`](../date/output/caen_nomenclator_v1.csv)
(`versiune`, `nivel`, `cod`, `denumire`, `sectiune`, `sursa`, `schimbare_rev2_rev3`), făcut cu
[`nomenclator_caen.awk`](../scripts/nomenclator_caen.awk). Surse și SHA-256: `surse.md`, jurnalul din 16.12.2026.

| | Diviziuni | Clase |
|---|---:|---:|
| Rev.2 (Ordin INS 337/2007) | 88 | 615 |
| Rev.3 (Ordin INS 377/2024) | 87 | 651 |

`schimbare_rev2_rev3` vine din tabelul de corespondență INS: `identic` (309 clase), `partial` (170: același cod, dar
o parte pleacă sau vine din alte clase), `alt_sens` (26: același cod, alt conținut, de ex. 3512–3514, 4671–4673,
4763–4764, 4781–4782, 5812–5813), `doar_rev2` (110), `doar_rev3` (146). La diviziuni: 33 identice, 54 cu mutări, 45 doar în Rev.2.

Acoperire:

| Set | Coduri | Cu denumire |
|---|---:|---:|
| 2025 curățat, diviziuni | 88 | 88 |
| 2025 curățat, coduri | 757 | 757 (504 în ambele versiuni, 143 doar Rev.3, 110 doar Rev.2) |
| 2025, județul Galați | 547 | 547 |
| seria 2020–2023 (Rev.2) | 613–614 pe an | toate |
| seria 2024 (Rev.2) | 628 | 615; 13 coduri (14 firme) sunt coduri Rev.3 |

Codurile Rev.3 din 2024: 1421, 3031, 3032, 4682, 4911, 4912, 5226, 6210, 6220, 6421, 6812, 7020, 7210.
Toate au denumire în Rev.3. Pentru codurile `partial` și `alt_sens`, denumirea depinde de versiune:
în 2025 nu se poate ști din date ce versiune a folosit fiecare firmă.

## 8. Localități comparate cu SIRUTA (16.12.2026)

Listă: [`date/output/siruta__nepotriviri_localitati__2025__v1.csv`](../date/output/siruta__nepotriviri_localitati__2025__v1.csv)
(`judet`, `localitate`, `nr_firme_2025`, `tip_nepotrivire`, `propunere_siruta`, `cod_siruta`), făcută cu
[`verifica_siruta.awk`](../scripts/verifica_siruta.awk) din setul curățat 2025 și SIRUTA S1 2026 (INS).
Conține doar nepotrivirile; datele **nu** au fost corectate. Propunerea e o sugestie de verificat.

| Județ | Denumiri distincte | Nepotrivite | Firme afectate | `scriere` | `grafie_veche` | `lipsa` |
|---|---:|---:|---:|---:|---:|---:|
| Galați | 168 | 2 | 8 | 1 | 0 | 1 |
| Iași | 363 | 51 | 618 | 42 | 8 | 1 |
| Constanța | 198 | 10 | 46 | 5 | 3 | 2 |
| Brăila | 120 | 19 | 373 | 18 | 1 | 0 |
| Bacău | 386 | 11 | 148 | 5 | 6 | 0 |
| Dolj | 345 | 59 | 1.367 | 52 | 4 | 3 |
| Cluj | 397 | 74 | 1.331 | 62 | 9 | 3 |
| Timiș | 306 | 56 | 786 | 54 | 2 | 0 |

- Cele 7 orașe benchmark (Iași, Constanța, Brăila, Bacău, Craiova, Cluj-Napoca, Timișoara) se potrivesc exact și nu au alte scrieri.
- Galați: `Nămoloasa Sat` (7 firme) = `NĂMOLOASA-SAT` în SIRUTA; `Cosmești Vale` (1 firmă) nu există; cel mai probabil `COSMEȘTII-VALE`, sat al comunei Cosmești.
- `scriere`: diacritice sau cratime lipsă (ex. `Filiasi` → `FILIAȘI`, 362 de firme). `grafie_veche`: î în loc de â (ex. `Cimpeni` → `CÂMPENI`); SIRUTA însuși păstrează uneori grafia veche (`RIŞCA` în Cluj).
- `lipsa` (10): `Basarabi` (redenumit `Murfatlar`), `Sorogari` (Iași), `Izvoru Rece`, `Răcarii de Jos`, `Bazdina` (Dolj), `02.Mai` (Constanța), două adrese stricate în sursă (`Cuble?u Some?an`, `Sat Hășdate - Com. Săvădisla`) și `Insulele Marshall` (adresă din străinătate).


### 8.1 Toate județele și corecturile aplicate (setul v2)

Lista pe toate cele 42 de județe și pe toți anii:
[`date/output/siruta__nepotriviri_localitati__2020_2025__v2.csv`](../date/output/siruta__nepotriviri_localitati__2020_2025__v2.csv)
(1.326 de denumiri; `nr_randuri_2020_2025` = rânduri firmă-an). Față de v1 are două coloane noi: `corectura_sigura` și `localitate_corectata`.
Aceeași denumire scrisă doar cu alte majuscule nu mai e socotită nepotrivire.

O corectură e **sigură** (`da`) doar dacă: există o singură denumire SIRUTA candidată în județ și corectura doar adaugă
diacritice sau cratime ori trece i/î în â (ex. `Popești Leordeni` → `Popești-Leordeni`, `Sarasau` → `Sarasău`).
Orice corectură care ar scoate sau schimba un diacritic existent rămâne `nu`, pentru că SIRUTA însuși scrie unele denumiri
fără diacritice (`ILVA MICA`, `RIȘCA`). Cele `nu` și `lipsa` rămân în listă, necorectate.

| Tip | Sigură | Denumiri | Rânduri 2020–2025 |
|---|---|---:|---:|
| `scriere` | da | 886 | 115.380 |
| `grafie_veche` | da | 249 | 2.243 |
| `scriere` | nu | 101 | 4.274 |
| `grafie_veche` | nu | 7 | 731 |
| `lipsa` | nu | 83 | 1.256 |

Corecturile sigure sunt aplicate în setul curățat v2 (`date/staging/mf__firme_curate__<an>__v2_parte<n>.csv`, local),
făcut cu [`normalizeaza_firme_v2.awk`](../scripts/normalizeaza_firme_v2.awk). `localitate` are forma corectată;
denumirea din sursă e păstrată în coloana nouă `localitate_originala`. Restul coloanelor și numărul de rânduri sunt identice cu v1.

| An | Rânduri | Localități corectate |
|---|---:|---:|
| 2020 | 815.879 | 16.749 |
| 2021 | 781.578 | 16.012 |
| 2022 | 862.663 | 18.855 |
| 2023 | 944.655 | 21.422 |
| 2024 | 968.704 | 22.633 |
| 2025 | 918.334 | 22.124 |

Galați: se corectează doar `Nămoloasa Sat` → `Nămoloasa-Sat`; `Cosmești Vale` rămâne în listă.

**Decizie (16.12.2026, cu echipa):** denumirile neclare și cele `lipsa` (190, 6.255 de rânduri din ~5,3 milioane, niciuna în județul Galați)
rămân ca în sursă, cu două corecturi manuale incluse în tabelul de mai sus: `Ha_eg` → `Hațeg` (Hunedoara, 118 rânduri, literă stricată în sursă)
și `Basarabi` → `Murfatlar` (Constanța, 54 de rânduri, orașul a fost redenumit). SIRUTA are și ea greșeli de scriere (ex. `ALBEȘTII PAMÂNTENI`),
de aceea nu se aplică automat nimic dincolo de corecturile sigure. Setul v2 nu schimbă scorul și topurile (orașele mari și județul Galați nu sunt afectate);
intră în următoarea versiune a arhivei.

### 8.2 Versiunea CAEN pe fiecare firmă (`caen_versiune`)

Coloană nouă în setul v2, după `caen_nomenclator_v1.csv`:

| An | Regulă | Rev.2 | Rev.3 | `ambiguu` |
|---|---|---:|---:|---:|
| 2020–2023 | toate Rev.2 | toate | 0 | 0 |
| 2024 | Rev.3 doar pentru codurile care există numai în Rev.3; restul Rev.2 (Rev.3 se aplică din 01.01.2025) | 968.690 | 14 | 0 |
| 2025 | Rev.2 / Rev.3 dacă codul există doar într-una; `ambiguu` dacă există în amândouă | 211.828 | 99.984 | 606.522 |

Nu există coduri goale sau inexistente în ambele versiuni.
Cele 14 firme din 2024 cu cod Rev.3: 12 au în 2023 codul Rev.2 echivalent și păstrează codul Rev.3 în 2025 (trecere reală la Rev.3).
Două revin în 2025 la codul vechi:
- CUI 655: 6420 (Rev.2) și 6421 (Rev.3) înseamnă amândouă activități ale holdingurilor; nu e o greșeală, nu se schimbă nimic.
- CUI 1590236: 7120 (testări tehnice) în toți ceilalți ani, 7210 (cercetare) doar în 2024; cel mai probabil greșeală în bilanț. **Decizie:** codul din sursă rămâne;
  efect de știut: în 2024 cifra de afaceri a firmei (~592 mil. lei) apare la diviziunea 72 în loc de 71.

## 9. Rămas de făcut

- [x] Localitățile din Galați și din județele benchmark comparate cu SIRUTA (secțiunea 8)
- [x] Toate județele față de SIRUTA; corecturile sigure aplicate în setul v2 (secțiunea 8.1)
- [x] Decizia pe denumirile neclare și `lipsa`: rămân ca în sursă, în afară de Hațeg și Murfatlar (secțiunea 8.1)
- [x] Nomenclatorul CAEN Rev.2 + Rev.3 și marcajul schimbărilor (secțiunea 7)
- [x] `caen_versiune` pe fiecare firmă (secțiunea 8.2)
- [ ] Curățarea băncilor (61)
- [x] Curățarea 2020–2024 (secțiunea 5)
- [ ] Raport de acoperire complet pe 2020–2024 (secțiunile 1–3 sunt doar pe 2025)
- [x] Valorile pentru `stare` (secțiunea 6)
