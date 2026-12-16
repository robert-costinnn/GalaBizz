"""Incarcarea datelor: fisier de respinse + scriere in PostgreSQL (schema din migrations/)."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

from app.etl import caen, normalizers, readers
from app.etl.pipeline import FirmaRecord
from app.etl.judete import JUDETE
from app.utils.logging import get_logger

logger = get_logger(__name__)


def write_rejected(rejected: Iterable[readers.RawBilant], path: str | Path) -> Path:
    """Salveaza randurile respinse - QA trebuie sa poata verifica ce am aruncat."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["linie", "cui_brut", "caen_brut", "cifra_afaceri", "profit", "pierdere", "salariati"])
        for raw in rejected:
            writer.writerow(
                [raw.linie, raw.cui, raw.caen, raw.cifra_afaceri, raw.profit, raw.pierdere, raw.salariati]
            )
    return path


CAEN_CSV = Path(__file__).parent / "nomenclatoare" / "caen_nomenclator_v1.csv"
SURSA_MF = "Ministerul Finantelor - situatii financiare anuale"

# starea din ETL -> denumirea din stari_firma; "necunoscut" ramane NULL
STARI = {
    "activa": "Activa",
    "suspendata": "Suspendata",
    "radiata": "Radiata",
    "insolventa": "Insolventa",
    "faliment": "Faliment",
    "lichidare": "Lichidare",
}

# Datele firmei (denumire, localitate, CAEN, stare) vin din cel mai recent an: un an mai vechi
# importat ulterior doar completeaza golurile. Astfel ordinea importurilor nu conteaza.
_UPDATE_FIRME = """
WITH nou AS (
    SELECT f.id_firma,
           NOT EXISTS (SELECT 1 FROM firma_financiar ff
                       WHERE ff.id_firma = f.id_firma AND ff.an_fiscal > %(an)s) AS recent,
           t.denumire, t.id_localitate, t.cod_caen, t.id_stare
    FROM tmp_etl t JOIN firme f ON f.cui = t.cui
), ales AS (
    SELECT n.id_firma,
        CASE WHEN n.recent THEN COALESCE(n.denumire, f.denumire) ELSE f.denumire END AS denumire,
        CASE WHEN n.recent THEN COALESCE(n.id_localitate, f.id_localitate)
             ELSE COALESCE(f.id_localitate, n.id_localitate) END AS id_localitate,
        CASE WHEN n.recent THEN COALESCE(n.cod_caen, f.cod_caen)
             ELSE COALESCE(f.cod_caen, n.cod_caen) END AS cod_caen,
        CASE WHEN n.recent THEN COALESCE(n.id_stare, f.id_stare)
             ELSE COALESCE(f.id_stare, n.id_stare) END AS id_stare
    FROM nou n JOIN firme f ON f.id_firma = n.id_firma
)
UPDATE firme f SET
    denumire = a.denumire, id_localitate = a.id_localitate, cod_caen = a.cod_caen, id_stare = a.id_stare,
    id_import = %(id_import)s, data_actualizare = now()
FROM ales a
WHERE f.id_firma = a.id_firma
  AND (f.denumire, f.id_localitate, f.cod_caen, f.id_stare) IS DISTINCT FROM
      (a.denumire, a.id_localitate, a.cod_caen, a.id_stare)
"""

_INSERT_FIRME = """
INSERT INTO firme (cui, denumire, id_localitate, cod_caen, id_stare, id_import)
SELECT cui, denumire, id_localitate, cod_caen, id_stare, %(id_import)s
FROM tmp_etl WHERE denumire IS NOT NULL
ON CONFLICT (cui) DO NOTHING
"""

_UPSERT_FINANCIAR = """
INSERT INTO firma_financiar AS ff (id_firma, an_fiscal, cifra_afaceri, profit_net, nr_salariati, id_import)
SELECT f.id_firma, %(an)s, t.cifra_afaceri, t.profit_net, t.nr_salariati, %(id_import)s
FROM tmp_etl t JOIN firme f ON f.cui = t.cui
ON CONFLICT (id_firma, an_fiscal) DO UPDATE SET
    cifra_afaceri = COALESCE(EXCLUDED.cifra_afaceri, ff.cifra_afaceri),
    profit_net    = COALESCE(EXCLUDED.profit_net, ff.profit_net),
    nr_salariati  = COALESCE(EXCLUDED.nr_salariati, ff.nr_salariati),
    id_import     = EXCLUDED.id_import
WHERE (ff.cifra_afaceri, ff.profit_net, ff.nr_salariati) IS DISTINCT FROM
      (COALESCE(EXCLUDED.cifra_afaceri, ff.cifra_afaceri), COALESCE(EXCLUDED.profit_net, ff.profit_net),
       COALESCE(EXCLUDED.nr_salariati, ff.nr_salariati))
"""


def _cheie_localitate(nume: str) -> str:
    """Acelasi loc scris cu/fara diacritice, cu cratima sau cu i/a din i -> aceeasi cheie."""
    text = " ".join(nume.replace("-", " ").lower().split())
    text = "".join("\u00e2" if c == "\u00ee" and 0 < i < len(text) - 1 and text[i - 1] != " " else c
                   for i, c in enumerate(text))
    return normalizers.strip_diacritics(text)


def _scriere_preferata(nume: str) -> tuple[int, bool, str]:
    """Dintre variantele aceleiasi localitati: cu diacritice, apoi cu litere mici."""
    return (sum(not c.isascii() for c in nume), not nume.isupper(), nume)


def _nomenclator_caen(an_fiscal: int) -> dict[str, str]:
    """cod de 4 cifre -> denumire; din 2025 are prioritate Rev.3, inainte Rev.2."""
    preferata = "Rev.3" if an_fiscal >= 2025 else "Rev.2"
    coduri: dict[str, str] = {}
    with CAEN_CSV.open(encoding="utf-8-sig", newline="") as handle:
        for rand in csv.DictReader(handle):
            if rand["nivel"] == "clasa" and (rand["versiune"] == preferata or rand["cod"] not in coduri):
                coduri[rand["cod"]] = rand["denumire"][:255]
    return coduri


def _pregateste_nomenclatoare(cur, rows: list[FirmaRecord], an_fiscal: int):
    """Completeaza judete, localitati, stari si coduri CAEN; intoarce cum se traduc in id-uri."""
    cur.executemany(
        "INSERT INTO judete (cod_judet, denumire, regiune) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
        [(cod, nume, regiune) for nume, (cod, regiune) in JUDETE.items()],
    )
    cur.execute("SELECT cod_judet, id_judet FROM judete")
    id_dupa_cod = dict(cur.fetchall())
    id_judet = {nume: id_dupa_cod[cod] for nume, (cod, _) in JUDETE.items()}

    cur.execute("SELECT id_judet, denumire, id_localitate FROM localitati")
    localitati = {(judet, _cheie_localitate(nume)): ident for judet, nume, ident in cur.fetchall()}
    noi: dict[tuple[int, str], str] = {}
    for rec in rows:
        if rec.judet in id_judet and rec.localitate:
            cheie = (id_judet[rec.judet], _cheie_localitate(rec.localitate))
            nume = rec.localitate[:128]
            if cheie not in localitati and (cheie not in noi or _scriere_preferata(nume) > _scriere_preferata(noi[cheie])):
                noi[cheie] = nume
    for cheie, nume in noi.items():
        cur.execute(
            "INSERT INTO localitati (id_judet, denumire) VALUES (%s, %s) RETURNING id_localitate",
            (cheie[0], nume),
        )
        localitati[cheie] = cur.fetchone()[0]

    cur.executemany(
        "INSERT INTO stari_firma (denumire) VALUES (%s) ON CONFLICT DO NOTHING",
        [(STARI[stare],) for stare in sorted({rec.stare for rec in rows} & STARI.keys())],
    )
    cur.execute("SELECT denumire, id_stare FROM stari_firma")
    id_stare_dupa_nume = dict(cur.fetchall())
    id_stare = {stare: id_stare_dupa_nume.get(nume) for stare, nume in STARI.items()}

    nomenclator = _nomenclator_caen(an_fiscal)
    folosite = sorted({rec.cod_caen for rec in rows if rec.cod_caen in nomenclator})
    sectiuni = {cod: caen.section_for_division(cod[:2]) for cod in folosite}
    cur.executemany(
        "INSERT INTO sectiuni_caen (cod_sectiune, denumire) VALUES (%s, %s) ON CONFLICT DO NOTHING",
        [(lit, caen.SECTION_NAMES[lit]) for lit in sorted({l for l in sectiuni.values() if l})],
    )
    cur.execute("SELECT cod_sectiune, id_sectiune FROM sectiuni_caen")
    id_sectiune = dict(cur.fetchall())
    # denumirile Rev.3 (din 2025) le inlocuiesc pe cele puse de un import mai vechi, nu invers
    la_conflict = "(cod_caen) DO UPDATE SET descriere = EXCLUDED.descriere" if an_fiscal >= 2025 else "DO NOTHING"
    cur.executemany(
        f"INSERT INTO coduri_caen (cod_caen, id_sectiune, descriere) VALUES (%s, %s, %s) ON CONFLICT {la_conflict}",
        [(cod, id_sectiune.get(sectiuni[cod]), nomenclator[cod]) for cod in folosite],
    )
    cur.execute("SELECT cod_caen FROM coduri_caen")
    coduri = {rand[0] for rand in cur.fetchall()}
    return id_judet, localitati, id_stare, coduri


def load_to_db(records: Iterable[FirmaRecord], an_fiscal: int, fisiere: Sequence[str] = ()) -> dict[str, int]:
    """Scrie firmele in baza de date, intr-o singura tranzactie (totul sau nimic).

    Rerularea nu creeaza duplicate, iar o valoare goala nu sterge ce exista deja.
    """
    from app.database import engine

    rows = list(records)
    raport = Counter()
    with engine.begin() as connection:
        cur = connection.connection.cursor()
        cur.execute("INSERT INTO surse_date (denumire) VALUES (%s) ON CONFLICT DO NOTHING", (SURSA_MF,))
        cur.execute("SELECT id_sursa FROM surse_date WHERE denumire = %s", (SURSA_MF,))
        cur.execute(
            "INSERT INTO importuri (id_sursa, nume_fisier, status) VALUES (%s, %s, 'in_procesare') RETURNING id_import",
            (cur.fetchone()[0], (", ".join(fisiere) or f"bilant {an_fiscal}")[:255]),
        )
        id_import = cur.fetchone()[0]

        id_judet, localitati, id_stare, coduri = _pregateste_nomenclatoare(cur, rows, an_fiscal)

        cur.execute(
            "CREATE TEMP TABLE tmp_etl (cui text PRIMARY KEY, denumire text, id_localitate bigint, cod_caen text, "
            "id_stare bigint, cifra_afaceri bigint, profit_net bigint, nr_salariati integer) ON COMMIT DROP"
        )
        with cur.copy("COPY tmp_etl FROM STDIN") as copy:
            for rec in rows:
                localitate = None
                if rec.judet in id_judet and rec.localitate:
                    localitate = localitati[(id_judet[rec.judet], _cheie_localitate(rec.localitate))]
                cod_caen = rec.cod_caen if rec.cod_caen in coduri else None
                if rec.cod_caen and cod_caen is None:
                    raport["cod_caen_necunoscut"] += 1
                cifra = None if rec.cifra_afaceri is None else int(rec.cifra_afaceri)
                if cifra is not None and cifra < 0:
                    cifra = None
                    raport["cifra_afaceri_negativa_lasata_goala"] += 1
                copy.write_row(
                    (
                        str(rec.cui),
                        (rec.denumire or "").strip()[:255] or None,
                        localitate,
                        cod_caen,
                        id_stare.get(rec.stare),
                        cifra,
                        None if rec.profit_net is None else int(rec.profit_net),
                        rec.nr_salariati,
                    )
                )
        cur.execute("ANALYZE tmp_etl")

        cur.execute(_UPDATE_FIRME, {"id_import": id_import, "an": an_fiscal})
        raport["firme_actualizate"] = cur.rowcount
        cur.execute(_INSERT_FIRME, {"id_import": id_import})
        raport["firme_noi"] = cur.rowcount
        cur.execute(_UPSERT_FINANCIAR, {"id_import": id_import, "an": an_fiscal})
        raport["randuri_financiare_scrise"] = cur.rowcount

        cur.execute("SELECT count(*) FROM tmp_etl t WHERE NOT EXISTS (SELECT 1 FROM firme f WHERE f.cui = t.cui)")
        sarite = cur.fetchone()[0]
        raport["firme_fara_denumire_sarite"] = sarite
        cur.execute(
            "UPDATE importuri SET status = %s, nr_inregistrari = %s, nr_inregistrari_importate = %s, "
            "nr_inregistrari_respinse = %s WHERE id_import = %s",
            ("finalizat_cu_erori" if sarite else "finalizat", len(rows), len(rows) - sarite, sarite, id_import),
        )
    logger.info("Scriere in baza de date terminata: %s", dict(raport))
    return dict(raport)
