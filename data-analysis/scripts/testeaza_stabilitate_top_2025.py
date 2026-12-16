"""E5: testul de stabilitate al topului domeniilor care lipsesc în Galați, 2025.

Intrări : aceleași ca scripts/calculeaza_indicator_local_2025.py (refolosește numărarea și regulile de acolo)
Ieșire  : date/output/indicator_local__stabilitate__2025__v1.csv

Rulare (din data-analysis/):
    python -I scripts/testeaza_stabilitate_top_2025.py date/staging date/output

Variante (toate cu pragul D3 = 100 de firme în orașele de comparație și marja mediană națională):
  baza            media celor 7 orașe, gap normalizat = gap / benchmark   (= indicator_local__2025__v1)
  mediana         mediana celor 7 orașe în loc de medie
  fara_cluj       media celor 6 orașe, fără Cluj-Napoca
  orase_similare  media orașelor fără marile centre universitare și IT (fără Cluj-Napoca, Iași, Timișoara)
  gap_absolut     gap-ul nenormalizat (firme la 1.000 de locuitori) × marjă: favorizează domeniile mari
Un domeniu e „stabil” dacă intră în top 10 în toate variantele. Varianta de bază trebuie să reproducă
exact topul din indicator_local__2025__v1.csv, altfel scriptul se oprește.
"""
import csv
import importlib.util
import sys
from pathlib import Path
from statistics import mean, median

AICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("il", AICI / "calculeaza_indicator_local_2025.py")
il = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(il)

TOP = 10
VARIANTE = {
    "baza": (None, mean, True),
    "mediana": (None, median, True),
    "fara_cluj": ({"Cluj-Napoca"}, mean, True),
    "orase_similare": ({"Cluj-Napoca", "Iași", "Timișoara"}, mean, True),
    "gap_absolut": (None, mean, False),
}


def scoruri(firme, populatie, marje, excluse, agregare, relativ, prag=il.PRAG_PROPUS):
    """diviziune -> scor brut pentru Galați (doar domeniile care lipsesc și intră în clasament)."""
    comparatie = [o for o in populatie if o != il.TINTA and o not in (excluse or ())]
    diviziuni = sorted(set(marje) | {d for _, d in firme})
    dens = lambda o, d: firme[o, d] / populatie[o][1] * 1000
    rezultat = {}
    for d in diviziuni:
        bench = agregare([dens(o, d) for o in comparatie])
        gap, marja = bench - dens(il.TINTA, d), marje.get(d)
        volum = sum(firme[o, d] for o in comparatie)
        if volum >= prag and bench > 0 and marja is not None and gap > 0 and marja > 0:
            rezultat[d] = (gap / bench if relativ else gap) * marja
    return rezultat


def locuri(s):
    ordine = sorted(s, key=lambda d: (-s[d], d))
    return {d: i for i, d in enumerate(ordine, 1)}


def main():
    staging, out = Path(sys.argv[1]), Path(sys.argv[2])
    with open(out / "recensamant__populatie_municipii__2021__v1.csv", newline="", encoding="utf-8") as f:
        populatie = {r["localitate"]: (r["judet"], int(r["populatie"])) for r in csv.DictReader(f)}
    with open(out / "mf__agregat_diviziuni__2025__v1.csv", newline="", encoding="utf-8") as f:
        marje = {r["caen_diviziune"]: float(r["marja_mediana"]) for r in csv.DictReader(f)
                 if r["nivel"] == "national" and r["marja_mediana"] != ""}
    firme = il.numara(staging, populatie)
    il.verifica(firme)

    loc = {v: locuri(scoruri(firme, populatie, marje, *p)) for v, p in VARIANTE.items()}
    asteptat = [r["cod_caen"] for r in il.top(il.indicatori(firme, populatie, marje, il.PRAG_PROPUS))]
    if [d for d, i in sorted(loc["baza"].items(), key=lambda x: x[1]) if i <= TOP] != asteptat:
        sys.exit("STOP: varianta de bază nu reproduce topul din indicator_local. Nu am scris nimic.")

    toate = sorted({d for v in loc.values() for d, i in v.items() if i <= TOP})
    randuri = []
    for d in toate:
        in_top = sum(loc[v].get(d, TOP + 1) <= TOP for v in VARIANTE)
        randuri.append({
            "cod_caen": d, **{"loc_" + v: loc[v].get(d) for v in VARIANTE},
            "variante_in_top10": in_top, "stabil": "da" if in_top == len(VARIANTE) else "nu",
            "afectata_rev3": "da" if d in il.AFECTATE_REV3 else "nu",
        })
    randuri.sort(key=lambda r: (-r["variante_in_top10"], r["loc_baza"] or 999, r["cod_caen"]))
    with open(out / "indicator_local__stabilitate__2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(randuri[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(randuri)
    print("diviziune", *VARIANTE, "in_top10", sep="\t")
    for r in randuri:
        print(r["cod_caen"], *(r["loc_" + v] or "-" for v in VARIANTE), r["variante_in_top10"], sep="\t")


if __name__ == "__main__":
    main()
