"""Incarcarea datelor: fisier de respinse + upsert in PostgreSQL."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING, Iterable

from app.etl import readers
from app.etl.pipeline import FirmaRecord
from app.utils.logging import get_logger

if TYPE_CHECKING:  # doar pentru tipuri, ca sa nu depindem de SQLAlchemy la import
    pass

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


def load_to_db(records: Iterable[FirmaRecord], an_fiscal: int, chunk_size: int = 1000) -> int:
    """Upsert idempotent in PostgreSQL: rerularea ETL nu creeaza duplicate.

    Idempotenta este o cerinta explicita in strategia QA ("adaugarea unui oras
    nou nu altereaza rezultatele existente").
    """
    from sqlalchemy.dialects.postgresql import insert

    from app.database import session_scope
    from app.models import Firma, FirmaFinanciar

    rows = list(records)
    total = 0
    with session_scope() as session:
        for start in range(0, len(rows), chunk_size):
            chunk = rows[start : start + chunk_size]

            firma_values = [
                {
                    "cui": rec.cui,
                    "denumire": rec.denumire,
                    "cod_caen": rec.cod_caen,
                    "caen_diviziune": rec.caen_diviziune,
                    "domeniu": rec.domeniu,
                    "judet": rec.judet,
                    "localitate": rec.localitate,
                    "stare": rec.stare,
                }
                for rec in chunk
            ]
            firma_stmt = insert(Firma).values(firma_values)
            firma_stmt = firma_stmt.on_conflict_do_update(
                index_elements=[Firma.cui],
                set_={
                    "denumire": firma_stmt.excluded.denumire,
                    "cod_caen": firma_stmt.excluded.cod_caen,
                    "caen_diviziune": firma_stmt.excluded.caen_diviziune,
                    "domeniu": firma_stmt.excluded.domeniu,
                    "judet": firma_stmt.excluded.judet,
                    "localitate": firma_stmt.excluded.localitate,
                    "stare": firma_stmt.excluded.stare,
                },
            )
            session.execute(firma_stmt)

            financiar_values = [
                {
                    "cui": rec.cui,
                    "an_fiscal": an_fiscal,
                    "cifra_afaceri": rec.cifra_afaceri,
                    "profit_net": rec.profit_net,
                    "marja_net": rec.marja_net,
                    "nr_salariati": rec.nr_salariati,
                    "profit_per_angajat": rec.profit_per_angajat,
                    "are_bilant": rec.are_bilant,
                    "sursa": rec.sursa,
                }
                for rec in chunk
            ]
            financiar_stmt = insert(FirmaFinanciar).values(financiar_values)
            financiar_stmt = financiar_stmt.on_conflict_do_update(
                index_elements=[FirmaFinanciar.cui, FirmaFinanciar.an_fiscal],
                set_={
                    "cifra_afaceri": financiar_stmt.excluded.cifra_afaceri,
                    "profit_net": financiar_stmt.excluded.profit_net,
                    "marja_net": financiar_stmt.excluded.marja_net,
                    "nr_salariati": financiar_stmt.excluded.nr_salariati,
                    "profit_per_angajat": financiar_stmt.excluded.profit_per_angajat,
                    "are_bilant": financiar_stmt.excluded.are_bilant,
                    "sursa": financiar_stmt.excluded.sursa,
                },
            )
            session.execute(financiar_stmt)
            total += len(chunk)
            logger.info("Upsert DB: %d/%d randuri", total, len(rows))

    return total
