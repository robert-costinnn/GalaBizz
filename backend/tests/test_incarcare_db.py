"""Scrierea in PostgreSQL. Testul cu baza reala ruleaza doar daca TEST_DATABASE_URL e setat.

Baza de test trebuie sa fie goala si sa aiba aplicate migrations/001 si 002.
"""

import os
from decimal import Decimal

import pytest

from app.etl import loaders
from app.etl.pipeline import FirmaRecord


def test_locality_spellings_share_one_key() -> None:
    assert loaders._cheie_localitate("BERESTI-MERIA") == loaders._cheie_localitate("Berești Meria")
    assert loaders._cheie_localitate("Blînzi") == loaders._cheie_localitate("Blânzi")


def test_every_county_has_its_own_code() -> None:
    assert len(loaders.JUDETE) == len({cod for cod, _ in loaders.JUDETE.values()}) == 42


def test_caen_names_come_from_the_nomenclature() -> None:
    assert loaders._nomenclator_caen(2025)["0111"].startswith("Cultivarea cerealelor")


@pytest.mark.skipif(not os.getenv("TEST_DATABASE_URL"), reason="fara baza de test")
def test_reimport_updates_values_and_never_erases(monkeypatch) -> None:
    from sqlalchemy import create_engine, text

    import app.database

    engine = create_engine(os.environ["TEST_DATABASE_URL"])
    monkeypatch.setattr(app.database, "engine", engine)

    def firma(**valori) -> FirmaRecord:
        return FirmaRecord(cui=160796, an_fiscal=2025, **valori)

    plina = firma(denumire="DACIA", judet="Argeș", localitate="Mioveni", stare="activa",
                  cod_caen="2910", cifra_afaceri=Decimal(100), profit_net=Decimal(10), nr_salariati=5)
    assert loaders.load_to_db([plina], 2025)["firme_noi"] == 1
    assert loaders.load_to_db([plina], 2025)["randuri_financiare_scrise"] == 0
    partiala = firma(stare="necunoscut", cifra_afaceri=Decimal(200))
    loaders.load_to_db([partiala], 2025)
    with engine.connect() as connection:
        rand = connection.execute(text(
            "SELECT firma, localitate, stare, cifra_afaceri, profit_net, nr_salariati FROM vw_situatie_financiara"
        )).one()
    assert tuple(rand) == ("DACIA", "Mioveni", "Activa", 200, 10, 5)


@pytest.mark.skipif(not os.getenv("TEST_DATABASE_URL"), reason="fara baza de test")
@pytest.mark.parametrize("ani", [(2020, 2025), (2025, 2020)])
def test_company_data_comes_from_newest_year_in_any_order(monkeypatch, ani) -> None:
    from sqlalchemy import create_engine, text

    import app.database

    engine = create_engine(os.environ["TEST_DATABASE_URL"])
    monkeypatch.setattr(app.database, "engine", engine)
    cui = 5437520 if ani[0] == 2020 else 1590082
    date = {2020: ("Tecuci", "4781"), 2025: ("Liesti", "2910")}
    for an in ani:
        localitate, cod = date[an]
        firma = FirmaRecord(cui=cui, an_fiscal=an, denumire="TEST", judet="Galați",
                            localitate=localitate, cod_caen=cod, cifra_afaceri=Decimal(an))
        loaders.load_to_db([firma], an)
    with engine.connect() as connection:
        randuri = connection.execute(text(
            "SELECT localitate, cod_caen, an_fiscal, cifra_afaceri FROM vw_situatie_financiara "
            "WHERE cui = :cui ORDER BY an_fiscal"
        ), {"cui": str(cui)}).all()
    assert [tuple(r) for r in randuri] == [("Liesti", "2910", 2020, 2020), ("Liesti", "2910", 2025, 2025)]
