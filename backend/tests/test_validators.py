"""Teste pentru regulile de validare (CUI mod 11, plaje de valori)."""

from decimal import Decimal

import pytest

from app.etl.validators import (
    cui_control_digit,
    is_valid_cui,
    validate_cui,
    validate_financial,
)


@pytest.mark.parametrize(
    "cui",
    [
        1590082,  # OMV Petrom
        13267213,  # Hidroelectrica
        160796,  # Dacia
        5437520,  # Arcada Company
        1006,
        12340,
        5555,
    ],
)
def test_cui_valid(cui: int) -> None:
    assert is_valid_cui(cui) is True
    assert validate_cui(cui) is None


@pytest.mark.parametrize("cui", [1234567, 1590083, 1009])
def test_cui_invalid(cui: int) -> None:
    assert is_valid_cui(cui) is False
    assert validate_cui(cui) == "cui_cifra_control_invalida"


def test_cui_control_digit_matches_known_companies() -> None:
    assert cui_control_digit(1590082) != -1
    assert cui_control_digit(13267213) != -1


def test_validate_cui_missing_or_zero() -> None:
    assert validate_cui(None) == "cui_lipsa"
    assert validate_cui(0) == "cui_nepozitiv"


def test_validate_financial_allows_missing_but_flags_absurd() -> None:
    assert validate_financial(None, "cifra_afaceri") is None
    assert validate_financial(Decimal("1000"), "cifra_afaceri") is None
    assert validate_financial(Decimal("9e15"), "cifra_afaceri") == "cifra_afaceri_valoare_aberanta"
