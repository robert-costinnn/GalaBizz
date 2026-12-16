"""Reguli de validare a datelor (data quality testing).

Fiecare regula intoarce un motiv, nu doar True/False, ca sa putem raporta
*de ce* un rand a fost respins. Raportul de calitate conteaza pentru QA.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

MAX_REASONABLE_VALUE = Decimal("1_000_000_000_000")  # 1 trilion RON - plafon de bun simt


# Cheia oficiala de control, aliniata la dreapta peste cifrele CUI-ului fara ultima.
CUI_CONTROL_KEY = "753217532"


def cui_control_digit(cui: int) -> int:
    """Intoarce cifra de control daca CUI-ul este valid, altfel -1.

    Cifrele (fara cea de control) se completeaza cu zerouri la stanga pana la 9,
    se inmultesc cu cheia 753217532, suma se inmulteste cu 10 si se ia restul
    impartirii la 11 (restul 10 inseamna cifra de control 0).
    """
    text = str(abs(int(cui)))
    if not 2 <= len(text) <= 10:
        return -1
    body = text[:-1].rjust(len(CUI_CONTROL_KEY), "0")
    total = sum(int(digit) * int(weight) for digit, weight in zip(body, CUI_CONTROL_KEY))
    expected = total * 10 % 11 % 10
    return expected if expected == int(text[-1]) else -1


def is_valid_cui(cui: int | None) -> bool:
    if not cui or cui <= 0:
        return False
    return cui_control_digit(cui) != -1


def validate_cui(cui: int | None) -> str | None:
    """None = valid, altfel motivul respingerii."""
    if cui is None:
        return "cui_lipsa"
    if cui <= 0:
        return "cui_nepozitiv"
    if len(str(cui)) < 2:
        return "cui_prea_scurt"
    if not is_valid_cui(cui):
        return "cui_cifra_control_invalida"
    return None


def validate_financial(value: Decimal | None, field_name: str) -> str | None:
    """Verifica plaje absurde. Valoarea lipsa NU este eroare (este `null`)."""
    if value is None:
        return None
    if abs(value) > MAX_REASONABLE_VALUE:
        return f"{field_name}_valoare_aberanta"
    return None


@dataclass
class Rejection:
    """Un rand respins, cu motivul si datele minime pentru investigatie."""

    motiv: str
    linie: int
    cui: int | None = None
    detalii: dict[str, str] = field(default_factory=dict)


def collect_issues(*reasons: str | None) -> list[str]:
    return [reason for reason in reasons if reason]
