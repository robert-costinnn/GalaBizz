"""Teste pentru curatarea datelor (numere romanesti, CUI, CAEN, judet)."""

from decimal import Decimal

import pytest

from app.etl import caen
from app.etl.normalizers import (
    caen_division,
    clean_text,
    normalize_caen,
    normalize_judet,
    normalize_localitate,
    normalize_stare,
    parse_cui,
    parse_decimal,
    parse_int,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1234", Decimal("1234")),
        ("1234,56", Decimal("1234.56")),
        ("1.234,56", Decimal("1234.56")),
        ("1.234.567", Decimal("1234567")),
        ("1 234,56", Decimal("1234.56")),
        ("-500", Decimal("-500")),
        ("(500)", Decimal("-500")),
        ("1,5", Decimal("1.5")),
    ],
)
def test_parse_decimal_romanian_formats(raw: str, expected: Decimal) -> None:
    assert parse_decimal(raw) == expected


@pytest.mark.parametrize("raw", ["", "-", "  ", "N/A", "null", None, "abc"])
def test_parse_decimal_missing_values_are_none(raw: object) -> None:
    """Regula din contract: lipsa de date e None, niciodata zero."""
    assert parse_decimal(raw) is None


def test_parse_int_and_clean_text() -> None:
    assert parse_int("1.234,7") == 1234
    assert parse_int(None) is None
    assert clean_text("  EXEMPLU   S.A.  ") == "EXEMPLU S.A."
    assert clean_text("\ufeffDENUMIRE") == "DENUMIRE"
    assert clean_text("   ") is None


@pytest.mark.parametrize("raw", ["12345678", "RO12345678", " ro 12 345 678 ", "RO 12345678"])
def test_parse_cui_strips_prefix_and_spaces(raw: str) -> None:
    assert parse_cui(raw) == 12345678


def test_parse_cui_rejects_non_numeric() -> None:
    assert parse_cui("RO-ABC") is None
    assert parse_cui("") is None
    assert parse_cui("0") is None


def test_normalize_caen() -> None:
    assert normalize_caen("2410") == "2410"
    assert normalize_caen(62) == "0062"
    assert normalize_caen(" 6201 ") == "6201"
    assert normalize_caen("") is None
    assert caen_division("2410") == "24"


def test_caen_section_resolution() -> None:
    assert caen.resolve("2410", "24").domeniu == "Industria prelucratoare"
    assert caen.resolve("6201", "62").sectiune == "J"
    assert caen.resolve("0111", "01").sectiune == "A"
    assert caen.resolve(None, None).domeniu is None


@pytest.mark.parametrize("raw", ["Galati", "GALAȚI", "galati", "Galați"])

def test_normalize_judet_is_diacritics_insensitive(raw: str) -> None:
    assert normalize_judet(raw) == "Galați"


def test_normalize_judet_unknown_returns_none() -> None:
    assert normalize_judet("Judet Ibanesc") is None
    assert normalize_judet("") is None


def test_normalize_localitate_strips_admin_prefix() -> None:
    assert normalize_localitate("Municipiul Galați") == "Galați"
    assert normalize_localitate("Comuna X") == "X"
    assert normalize_localitate("orasul Tecuci") == "Tecuci"
    assert normalize_localitate("Bucuresti") == "București"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("INMATRICULAT", "activa"),
        ("RADIAT", "radiata"),
        ("SUSPENDAT", "suspendata"),
        ("REORGANIZARE", "insolventa"),
        ("INREGISTRAT", "activa"),
        ("TRANSFER(SOSIRE)", "activa"),
        ("RELUARE ACTIVITATE", "activa"),
        ("SUSPENDARE ACTIVITATE", "suspendata"),
        ("RADIERE", "radiata"),
        ("LICHIDAT", "necunoscut"),
        ("", "necunoscut"),
        ("ceva necunoscut", "necunoscut"),
    ],
)
def test_normalize_stare(raw: str, expected: str) -> None:
    assert normalize_stare(raw) == expected
