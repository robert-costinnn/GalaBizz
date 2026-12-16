"""Test end-to-end pe fisiere mici, cu date reale ca structura.

Verifica exact promisiunile pe care le facem in contractul de date:
deduplicare, validare CUI, None in loc de zero, indicatori derivati,
raport de calitate si formatul livrabilelor.
"""

from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path

import pytest

from app.etl import pipeline
from app.etl.pipeline import OUTPUT_COLUMNS

FIXTURES = Path(__file__).parent / "fixtures"
BILANT = FIXTURES / "bilant_sample.txt"
IDENTIFICARE = FIXTURES / "identificare_sample.txt"


@pytest.fixture(scope="module")
def result(tmp_path_factory: pytest.TempPathFactory):
    out_dir = tmp_path_factory.mktemp("output")
    staging_dir = tmp_path_factory.mktemp("staging")
    records, report, rejected = pipeline.run(
        bilant_path=BILANT,
        identificare_path=IDENTIFICARE,
        an_fiscal=2025,
        out_dir=out_dir,
        staging_dir=staging_dir,
    )
    return records, report, rejected, out_dir


def test_deduplicates_by_cui(result) -> None:
    records, report, _, _ = result
    cuis = [record.cui for record in records]
    assert len(cuis) == len(set(cuis)) == 5
    assert report.duplicate == 1


def test_drops_invalid_cui_but_keeps_evidence(result) -> None:
    _, report, rejected, _ = result
    assert 1234567 not in [record.cui for record in result[0]]
    assert report.respingeri["cui_cifra_control_invalida"] == 1
    assert [raw.cui for raw in rejected] == ["1234567"]
    assert report.esantion_respins[0]["motiv"] == "cui_cifra_control_invalida"


def test_missing_financials_are_none_not_zero(result) -> None:
    records, _, _, _ = result
    by_cui = {record.cui: record for record in records}
    assert by_cui[1006].cifra_afaceri is None
    assert by_cui[1006].profit_net is None
    assert by_cui[1006].marja_net is None
    assert by_cui[5555].profit_net is None


def test_profit_is_profit_minus_loss(result) -> None:
    records, _, _, _ = result
    by_cui = {record.cui: record for record in records}
    assert by_cui[1590082].profit_net == Decimal("120000")
    assert by_cui[13267213].profit_net == Decimal("-300000")


def test_derived_indicators(result) -> None:
    records, _, _, _ = result
    by_cui = {record.cui: record for record in records}
    studio = by_cui[12340]
    assert studio.cifra_afaceri == Decimal("250000.50")
    assert studio.profit_net == Decimal("10000.25")
    assert studio.marja_net == Decimal("0.0400")
    assert studio.profit_per_angajat == Decimal("3333.42")


def test_enrichment_from_identificare(result) -> None:
    records, report, _, _ = result
    by_cui = {record.cui: record for record in records}
    assert by_cui[1590082].denumire == "EXEMPLU PETROM S.A."
    assert by_cui[1590082].judet == "Galați"
    assert by_cui[1590082].localitate == "Galați"
    assert by_cui[1590082].stare == "activa"
    assert by_cui[1006].stare == "radiata"
    assert by_cui[1006].stare_sursa == "RADIAT"
    assert by_cui[5555].judet is None
    assert report.respingeri["judet_nerecunoscut"] == 1


def test_caen_domain_is_resolved(result) -> None:
    records, _, _, _ = result
    by_cui = {record.cui: record for record in records}
    assert by_cui[1590082].cod_caen == "0610"
    assert by_cui[1590082].domeniu == "Industria extractiva"
    assert by_cui[12340].caen_diviziune == "01"


def test_output_is_sorted_by_profit_desc_nulls_last(result) -> None:
    records, _, _, _ = result
    assert [record.cui for record in records] == [1590082, 12340, 13267213, 1006, 5555]


def test_files_written_with_contract_shape(result) -> None:
    records, _, _, out_dir = result
    csv_path = out_dir / "firme_2025.csv"
    json_path = out_dir / "firme_2025.json"
    report_path = out_dir / "raport_calitate_2025.json"
    assert csv_path.exists() and json_path.exists() and report_path.exists()

    with csv_path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert tuple(rows[0].keys()) == OUTPUT_COLUMNS
    assert len(rows) == len(records)

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["meta"]["an_fiscal"] == 2025
    assert len(payload["firme"]) == len(records)
    assert payload["firme"][0]["cui"] == 1590082
    assert payload["firme"][0]["judet"] == "Galați"

    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["citite"]["bilant_linii"] == 7
    assert report["acoperire"]["firme_output"] == len(records)
    assert report["fisiere_sursa"][0]["separator"] == "^"


def test_sniff_detects_format() -> None:
    profile = pipeline.readers.sniff(BILANT)
    assert profile.delimiter == "^"
    assert profile.encoding in {"utf-8", "utf-8-sig"}
    assert profile.has_header is True
