"""Diacritice, prefixul "sat" si marja la cifra de afaceri negativa."""

from decimal import Decimal

import pytest

from app.etl.normalizers import clean_text, normalize_localitate
from app.etl.pipeline import _ratio


def test_cedilla_becomes_comma_below() -> None:
    assert clean_text("\u015e\u015f\u0162\u0163") == "\u0218\u0219\u021a\u021b"
    assert normalize_localitate("Bere\u015fti") == "Bere\u0219ti"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Sat-\u015eugatag", "Sat-\u0218ugatag"),
        ("Satul Vechi", "Satul Vechi"),
        ("Sat Costi", "Costi"),
        ("Municipiul Tecuci", "Tecuci"),
    ],
)
def test_locality_prefix(raw: str, expected: str) -> None:
    assert normalize_localitate(raw) == expected


def test_margin_is_null_when_turnover_not_positive() -> None:
    quant = Decimal("0.0001")
    assert _ratio(Decimal("100"), Decimal("-50"), quant) is None
    assert _ratio(Decimal("100"), Decimal("0"), quant) is None
    assert _ratio(Decimal("-100"), Decimal("1000"), quant) == Decimal("-0.1000")
