"""ETL GalaBizz (Membrul 4 - Data Integration & ETL).

Flux: raw (oficial) -> staging (normalizat) -> output (contract de date).

Module:
    readers     - citirea fisierelor oficiale (delimiter/encoding auto-detectat)
    normalizers - curatare: CUI, CAEN, judet, localitate, numere
    validators  - reguli de validare (CUI mod 11, plaje, obligativitate)
    caen        - mapare cod CAEN -> diviziune -> domeniu de afisare
    pipeline    - orchestrarea + raport de calitate a datelor
    loaders     - scriere CSV/JSON (contract) si incarcare in PostgreSQL
"""

from __future__ import annotations

__all__ = ["pipeline", "readers", "normalizers", "validators", "caen", "loaders"]
