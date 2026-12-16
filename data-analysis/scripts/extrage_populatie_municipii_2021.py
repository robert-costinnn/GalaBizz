"""E5: populația rezidentă a municipiului Galați și a orașelor benchmark, din Recensământul 2021.

Intrare : date/raw/recensamant2021/Tabel-1.22.xlsx (linkul în documentatie/surse.md, secțiunea 4)
Ieșire  : date/output/recensamant__populatie_municipii__2021__v1.csv

Rulare (din data-analysis/):
    python -I scripts/extrage_populatie_municipii_2021.py date/raw/recensamant2021/Tabel-1.22.xlsx date/output

Se ia rândul „MUNICIPIUL ...”, care include localitățile componente. Doar bibliotecă standard.
"""
import csv
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ORASE = ["Galați", "Iași", "Constanța", "Brăila", "Bacău", "Craiova", "Cluj-Napoca", "Timișoara"]
SURSA = "INS, RPL 2021, Tabel 1.22, populația rezidentă la 1 decembrie 2021"


def randuri(cale):
    """Rândurile primei foi, ca dicționare {coloană: valoare}."""
    with zipfile.ZipFile(cale) as z:
        texte = ["".join(t.text or "" for t in si.iter(NS + "t"))
                 for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si")]
        for rand in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
            celule = {}
            for c in rand.findall(NS + "c"):
                v = c.find(NS + "v")
                if v is not None:
                    coloana = re.sub(r"\d", "", c.get("r"))
                    celule[coloana] = texte[int(v.text)] if c.get("t") == "s" else v.text
            yield celule


def main():
    intrare, out = Path(sys.argv[1]), Path(sys.argv[2])
    tabel = list(randuri(intrare))
    titlu = tabel[0]["A"]
    if "REZIDENTA" not in titlu:
        sys.exit(f"Titlu neașteptat, verifică tipul de populație: {titlu}")
    rezultat = []
    for oras in ORASE:
        gasite = [r for r in tabel if r.get("C", "").strip() == f"MUNICIPIUL {oras.upper()}"]
        if len(gasite) != 1:
            sys.exit(f"{oras}: {len(gasite)} rânduri găsite, aștept unul")
        judet = gasite[0]["A"].strip().title()
        rezultat.append([oras, judet, int(gasite[0]["D"]), SURSA])
    cale = out / "recensamant__populatie_municipii__2021__v1.csv"
    with open(cale, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["localitate", "judet", "populatie", "sursa"])
        w.writerows(rezultat)
    for r in rezultat:
        print(*r[:3], sep=", ")


if __name__ == "__main__":
    main()
