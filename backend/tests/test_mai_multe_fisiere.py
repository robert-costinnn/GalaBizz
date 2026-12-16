"""Mai multe fisiere de bilant intr-o singura rulare, cu sursa_bilant pe fiecare firma."""

import pytest

from app.etl.pipeline import EtlPipeline, run
from app.etl.readers import FisierNepotrivit

HEADER = "CUI^CAEN^I13^I18^I19^I20\n"


def _file(tmp_path, name: str, *rows: str):
    path = tmp_path / name
    path.write_text(HEADER + "".join(row + "\n" for row in rows), encoding="utf-8")
    return path


def test_reads_all_files_and_keeps_origin(tmp_path) -> None:
    uu = _file(tmp_path, "web_uu_an2025.txt", "160796^2910^100^10^0^1")
    mari = _file(tmp_path, "web_bl_bs_sl_an2025.txt", "5437520^4213^200^20^0^2")
    ir = _file(tmp_path, "web_ir_an2025.txt", "1590082^0610^300^30^0^3")
    companies = EtlPipeline(an_fiscal=2025).read_bilanturi([uu, mari, ir])
    assert {cui: rec.sursa_bilant for cui, rec in companies.items()} == {
        160796: "uu",
        5437520: "bl_bs_sl",
        1590082: "ir",
    }


def test_same_company_in_two_files_appears_once(tmp_path) -> None:
    uu = _file(tmp_path, "web_uu_an2025.txt", "160796^2910^^^^")
    ir = _file(tmp_path, "web_ir_an2025.txt", "160796^2910^100^10^0^1")
    pipeline = EtlPipeline(an_fiscal=2025)
    companies = pipeline.read_bilanturi([uu, ir])
    assert len(companies) == 1
    assert companies[160796].sursa_bilant == "uu+ir"
    assert companies[160796].cifra_afaceri == 100
    assert pipeline.report.duplicate == 1


def test_bank_file_is_refused(tmp_path) -> None:
    bank = _file(tmp_path, "web_instit_de_credit_an2025.txt", "160796^6419^1^1^0^1")
    with pytest.raises(ValueError):
        EtlPipeline(an_fiscal=2025).read_bilanturi([bank])


def test_first_file_wins_blanks_are_filled_and_differences_are_noted(tmp_path) -> None:
    prima = _file(tmp_path, "finante_2025.txt", "160796^2910^100^10^0^")
    a_doua = _file(tmp_path, "alta_2025.txt", "RO160796^2910^999^^^5")
    pipeline = EtlPipeline(an_fiscal=2025)
    firma = pipeline.read_bilanturi([prima, a_doua])[160796]
    assert (firma.cifra_afaceri, firma.profit_net, firma.nr_salariati) == (100, 10, 5)
    assert firma.profit_per_angajat == 2
    assert [rand[1:] for rand in pipeline.conflicte] == [
        ("cifra_afaceri", 100, "finante_2025", 999, "alta_2025")
    ]


def test_wrong_year_stops_the_import(tmp_path) -> None:
    vechi = _file(tmp_path, "web_uu_an2024.txt", "160796^2910^100^10^0^1")
    with pytest.raises(FisierNepotrivit):
        EtlPipeline(an_fiscal=2025).read_bilanturi([vechi])


def test_missing_column_stops_the_import(tmp_path) -> None:
    path = tmp_path / "lista_2025.txt"
    path.write_text("CUI,CAEN,CIFRA\n160796,2910,100\n", encoding="utf-8")
    with pytest.raises(FisierNepotrivit, match="cifra_afaceri"):
        EtlPipeline(an_fiscal=2025).read_bilanturi(path)


def test_names_can_come_from_several_files(tmp_path) -> None:
    bilant = _file(tmp_path, "web_uu_an2025.txt", "160796^2910^100^10^0^1", "5437520^4213^200^20^0^2")
    nume = []
    for numar, rand in enumerate(("160796,DACIA,ARGES,Mioveni,INREGISTRAT", "5437520,ARCADA,GALATI,Galati,INREGISTRAT")):
        path = tmp_path / f"nume_parte{numar}_2025.csv"
        path.write_text("cui,denumire,judet,localitate,stare\n" + rand + "\n", encoding="utf-8")
        nume.append(path)
    records, report, _ = run([bilant], nume, 2025, out_dir=tmp_path / "out", staging_dir=tmp_path / "st")
    assert sorted(rec.denumire for rec in records) == ["ARCADA", "DACIA"]
    assert report.citite["identificare_potriviri"] == 2
