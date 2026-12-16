# Specificația `indicator_local` (propunere, E5)

Pentru backend: tabelul `indicator_local`, un rând pe **localitate × diviziune CAEN**, anul 2025.
Contract: [README-data.md](README-data.md) §9 și `backend/docs/api-contract.md`, `GET /opportunities`.
Fișierele livrate: `date/output/indicator_local__2025__v1.csv` și `.json`.

## Exemplu (cifre INVENTATE, doar pentru format)

> ⚠️ Toate valorile de mai jos sunt **exemple**. Nu le folosiți în aplicație sau în raport.

| marcaj | localitate | cod_caen | nr_firme | firme_la_1000_locuitori | benchmark | gap | scor_oportunitate | incredere |
|---|---|---|---|---|---|---|---|---|
| EXEMPLU | Galați | 01 | 120 | 0.5508 | 0.8000 | 0.2492 | 0.64 | medie |
| EXEMPLU | Galați | 10 | 150 | 0.6885 | 0.9500 | 0.2615 | 0.51 | ridicata |
| EXEMPLU | Galați | 56 | 610 | 2.8001 | 3.4000 | 0.5999 | 0.58 | ridicata |
| EXEMPLU | Galați | 62 | 500 | 2.2951 | 3.1000 | 0.8049 | 1.00 | ridicata |
| EXEMPLU | Galați | 86 | 900 | 4.1313 | 3.9000 | -0.2313 | 0.00 | ridicata |

Coloana `marcaj` există doar în acest document, nu și în fișierul livrat.

## Câmpuri

| Câmp | În API | Tip | Explicație |
|---|---|---|---|
| `localitate` | parametrul `localitate` | text | Municipiul, cu diacritice (ș, ț cu virgulă). |
| `cod_caen` | `caenDivision` | text(2) | Diviziunea CAEN, mereu 2 caractere: `01`, nu `1`. |
| `nr_firme` | `companiesCount` | int | Firme cu sediul în municipiu, active, cu cifra de afaceri > 0 în 2025. `0` e valoare reală. |
| `firme_la_1000_locuitori` | `companiesPer1000` | number | `nr_firme / populație × 1000`; populația rezidentă, RPL 2021. |
| `benchmark` | `benchmark` | number | Media simplă a densităților din celelalte 7 orașe (fără orașul de pe rând). |
| `gap` | `gap` | number | `benchmark − firme_la_1000_locuitori`. Negativ = peste benchmark. |
| `scor_oportunitate` | `opportunityScore` | number 0–1 sau `null` | Vezi formula. `null` dacă domeniul nu intră în clasament sau nu are marjă. |
| `incredere` | `confidence` | text | `scazuta`, `medie`, `ridicata` (regulă mai jos). |

`domain` din API îl derivă backend-ul din diviziune (maparea din ETL).

## Scorul (provizoriu)

```
gap_normalizat = max(gap, 0) / benchmark          (cât lipsește din nivelul celorlalte orașe, 0–1)
brut           = gap_normalizat × max(marja_mediana, 0)     (marja: nivel „national”)
scor           = brut / max(brut din domeniile care intră în clasament)
```

Factorul forței de muncă (E4) lipsește deocamdată, deci scorul se va schimba.

## Încredere (propunere)

După numărul total de firme din cele 7 orașe de comparație: `ridicata` de la 500, `medie` de la 100, altfel `scazuta`.
Diviziunile 45, 46, 47 și 95 primesc mereu `scazuta` (amestec CAEN Rev.2 / Rev.3 în 2025).

## Pragul minim (D3)

Un domeniu intră în clasament (`in_clasament = da`) dacă are **cel puțin 100 de firme în cele 7 orașe de comparație, la un loc**.
Pragul nu se pune pe numărul din Galați, ca să rămână vizibile domeniile cu 0 firme în Galați.
Verificat pe datele 2025: cu pragul 30, 50 sau 100 topul 10 e identic; la 200 și 500 ies doar domeniile mici (59, 72).
Domeniile mici rămân în clasament, dar cu `incredere = medie`.

## Câmpuri suplimentare în fișier (backend-ul le poate ignora)

`benchmark_mediana`, `marja_mediana`, `firme_orase_comparatie`, `in_clasament` (`da`/`nu`), `afectata_rev3` (`da`/`nu`).

## De confirmat cu backend-ul

- Valorile fără diacritice pentru `incredere` (exemplul din API arată doar `medie`).
