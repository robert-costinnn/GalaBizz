# Baza de date GalaBizz — situația patrimonială

## Migrarea `004_firma_bilant.sql`

[004](../migrations/004_firma_bilant.sql) adaugă tabelul `firma_bilant` fără să schimbe cele 10 tabele existente, view-urile sau datele. Se aplică o singură dată, după [001](../migrations/001_init_galabizz.sql), în aceeași schemă. Pe o bază nouă, `002` creează view-urile, iar `003` este opțională și încarcă **numai date sintetice, exclusiv în dezvoltare**. `004` nu importă date și poate rula și fără `003`.

```sh
# Din rădăcina repo-ului, după verificarea destinației și a drepturilor DDL:
psql -X -v ON_ERROR_STOP=1 -d "$DATABASE_URL" -f backend/migrations/004_firma_bilant.sql
```

- `id_bilant`: PK `BIGINT GENERATED ALWAYS AS IDENTITY`.
- `id_firma`: FK obligatorie către `firme.id_firma`; `an_fiscal`: `INTEGER`, între 1990 și 2100, ca în `firma_financiar`.
- Un rând per `(id_firma, an_fiscal)`. Indexul unic acoperă și căutarea după firmă; indexurile suplimentare sunt pe `an_fiscal` (filtre pe an) și `id_import` (trasabilitate și FK).
- `id_import`: FK opțională către `importuri.id_import`, asemenea `firma_financiar`. Ambele FK folosesc `RESTRICT` la actualizarea sau ștergerea cheilor referite.
- Domeniul de import este județul Galați (`firme.id_localitate → localitati.id_judet → judete.cod_judet = 'GL'`). Filtrul se aplică la import și la citire, nu printr-o constrângere pe tabel. Dacă județul nu poate fi confirmat, rândul nu se include în lotul Galați.

## Maparea sursei Ministerului Finanțelor

Descriptorii originali ai [setului 2025](https://data.gov.ro/dataset/situatii_financiare_2025) și ai [setului 2024](https://data.gov.ro/dataset/cc8de892-f661-4f6e-97c0-15f5271d8a13) confirmă aceeași mapare pentru `web_uu`, `web_bl_bs_sl` și `web_ir`. Inventarul `data-analysis/documentatie/surse.md` de pe `upstream/data-analysis` documentează aceiași descriptori standard în 2020–2025. Băncile (`web_instit_de_credit`) au alt descriptor și nu intră în această mapare.

| Coloană | Sursă și disponibilitate |
|---|---|
| `active_imobilizate` | `I1` — active imobilizate, total |
| `active_circulante` | `I2` — active circulante, total |
| `stocuri` | `I3` — stocuri (incluse în `I2`) |
| `creante` | `I4` — creanțe (incluse în `I2`) |
| `disponibilitati_banesti` | `I5` — casă și conturi la bănci (`casa_si_banci` în setul derivat) |
| `datorii` | `I7` — datorii, fără defalcare după scadență |
| `datorii_termen_scurt` | **Indisponibil** în exporturile standard analizate. Se păstrează `NULL`; nu se copiază `I7` și nu se estimează. |
| `capitaluri_proprii` | `I10` — linia publicată „Capitaluri – total” (`capitaluri_total` în setul derivat). Nu se confundă cu `I11` (capital subscris vărsat). Acceptă și valori negative. |

Sumele sunt `BIGINT`, în RON întregi; nu există valori implicite. `NULL` înseamnă necunoscut, iar `0` înseamnă zero raportat. `id_bilant` se generează local. Pentru un import, `id_firma` se rezolvă din CUI-ul normalizat, `an_fiscal` vine din anul exercițiului aferent fișierului, iar `id_import` identifică lotul sursă.

## Impactul asupra componentelor

- **ETL:** readerul actual din `backend/app/etl/readers.py` citește indicatorii financiari principali, nu pozițiile patrimoniale, iar `loaders.py` nu scrie în `firma_bilant`. La integrarea ulterioară se mapează pozițiile de mai sus și se face upsert pe `(id_firma, an_fiscal)`. Există o nealiniere anterioară între ORM/loader (date financiare legate prin `cui`) și schema SQL (`id_firma`); migrarea nu o schimbă. Pentru că nu există FK către `firma_financiar`, bilanțul patrimonial poate fi importat și independent de rezultatele financiare anuale.
- **API:** view-urile, schemele și răspunsurile existente nu se schimbă. Expunerea datelor patrimoniale va necesita un contract separat, cu sumele nullable.
- **Data Analysis:** pentru regresii, se folosesc fișierele complete pe firmă și an, nu topurile sau agregatele din Git. Legătura cu `firma_financiar` se face pe `(id_firma, an_fiscal)`, cu `LEFT JOIN` dacă trebuie păstrate firmele fără date patrimoniale. Județul din identificarea curentă nu dovedește că sediul era în Galați în fiecare an istoric.

## Test SQL

După aplicarea `001` și `004` pe o **bază de test** (fără a rula `003`), se pot verifica unicitatea, cheile externe, anul fiscal și valorile lipsă:

```sh
psql -X -v ON_ERROR_STOP=1 -d "$TEST_DATABASE_URL" -f backend/tests/sql/test_firma_bilant.sql
```

Fixture-urile testului sunt create într-o tranzacție anulată la final; secvențele de identitate pot avansa, de aceea testul se rulează doar pe o bază de test.
