"""Ghilimelele din denumiri nu au voie sa strice randurile sau numele."""

import pytest

from app.etl.normalizers import clean_text
from app.etl.readers import iter_rows, sniff


def test_unclosed_quote_does_not_swallow_next_lines(tmp_path) -> None:
    path = tmp_path / "identificare.txt"
    path.write_text(
        "COD_FISCAL^DENUMIRE^JUDET\n"
        "160796^FIRMA UNU SRL^Arges\n"
        "52184828^\"PE DEAL HUB CAFE' S.R.L.^Cluj\n"
        "5437520^ARCADA COMPANY SA^Galati\n"
        "1590082^\"VIPERA\" SRL^Bucuresti\n",
        encoding="utf-8",
    )
    rows = [cells for _, cells in iter_rows(sniff(path))]
    assert [row[0] for row in rows] == ["160796", "52184828", "5437520", "1590082"]
    assert rows[1][1:] == ["\"PE DEAL HUB CAFE' S.R.L.", "Cluj"]
    assert rows[3][1] == "\"VIPERA\" SRL"


@pytest.mark.parametrize(
    "name",
    ['"ALPEM" EXIM SRL', 'SOCIETATEA AGRICOLA "VEROFENY"', '"TORO IMPEX" SRL'],
)
def test_clean_text_keeps_quotes(name: str) -> None:
    assert clean_text(f"  {name}  ") == name
