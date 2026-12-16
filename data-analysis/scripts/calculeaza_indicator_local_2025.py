"""E5: firme pe oraș și diviziune CAEN, gap față de orașele benchmark și scor provizoriu, 2025.

Intrări : date/staging/mf__firme_curate__2025__v1_parte*.csv   (4 părți, din arhiva lui T)
          date/output/recensamant__populatie_municipii__2021__v1.csv
          date/output/mf__agregat_diviziuni__2025__v1.csv       (marja_mediana, nivel „national”)
Ieșiri  : date/output/indicator_local__2025__v1.csv și .json

Rulare (din data-analysis/):
    python -I scripts/calculeaza_indicator_local_2025.py date/staging date/output [prag]

Reguli (documentatie/specificatie-indicator_local.md):
  - intră firmele cu cifra_afaceri > 0 și stare activă; filtru după județ și localitate (sediul social);
  - benchmark = media densităților din celelalte 7 orașe; mediana e dată alături;
  - scor = gap_normalizat × marja_mediana, adus la 0-1; fără factorul forței de muncă;
  - prag = numărul minim de firme din cele 7 orașe la un loc pentru ca domeniul să intre în clasament;
  - 0 firme = 0 real; lipsă = câmp gol / null.
Dacă totalurile pe oraș nu se potrivesc cu cele de control, nu se scrie nimic.

Doar bibliotecă standard.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

ACTIVE = {"INREGISTRAT", "TRANSFER(SOSIRE)", "RELUARE ACTIVITATE"}
TINTA = "Galați"
CONTROL = {
    "Galați": 8508, "Iași": 14482, "Constanța": 14443, "Brăila": 4909,
    "Bacău": 6190, "Craiova": 11452, "Cluj-Napoca": 26063, "Timișoara": 15605,
}
AFECTATE_REV3 = {"45", "46", "47", "95"}
PRAG_PROPUS = 100
PRAGURI_COMPARATE = (30, 50, 100, 200, 500)


def numara(staging, populatie):
    """(oraș, diviziune) -> număr de firme. `populatie` dă județul fiecărui oraș."""
    fisiere = sorted(staging.glob("mf__firme_curate__2025__v1_parte*.csv"))
    if len(fisiere) != 4:
        sys.exit(f"Aștept 4 fișiere mf__firme_curate__2025__v1_parte*.csv în {staging}, am găsit {len(fisiere)}")
    chei = {(judet, oras): oras for oras, (judet, _) in populatie.items()}
    firme = Counter()
    for cale in fisiere:
        with open(cale, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                oras = chei.get((r["judet"], r["localitate"]))
                ca = r["cifra_afaceri"]
                if oras and ca != "" and int(ca) > 0 and r["stare"] in ACTIVE:
                    firme[oras, r["caen_diviziune"]] += 1
    return firme


def verifica(firme):
    gresite = []
    for oras, asteptat in CONTROL.items():
        gasit = sum(n for (o, _), n in firme.items() if o == oras)
        print(f"  {oras}: {gasit} (control {asteptat})")
        if gasit != asteptat:
            gresite.append(oras)
    if gresite:
        sys.exit(f"STOP: totalurile nu se potrivesc pentru {', '.join(gresite)}. Nu am scris nimic.")


def incredere(div, volum):
    if div in AFECTATE_REV3 or volum < 100:
        return "scazuta"
    return "ridicata" if volum >= 500 else "medie"


def indicatori(firme, populatie, marje, prag):
    """Un rând pe oraș × diviziune, inclusiv diviziunile cu 0 firme în orașul respectiv."""
    diviziuni = sorted(set(marje) | {d for _, d in firme})
    dens = {(o, d): firme[o, d] / pop * 1000 for o, (_, pop) in populatie.items() for d in diviziuni}
    randuri = []
    for oras in populatie:
        grup = []
        for d in diviziuni:
            altele = [dens[o, d] for o in populatie if o != oras]
            volum = sum(firme[o, d] for o in populatie if o != oras)
            bench, marja = mean(altele), marje.get(d)
            gap = bench - dens[oras, d]
            intra = volum >= prag and bench > 0 and marja is not None
            grup.append({
                "localitate": oras, "cod_caen": d, "nr_firme": firme[oras, d],
                "firme_la_1000_locuitori": dens[oras, d], "benchmark": bench, "gap": gap,
                "scor_oportunitate": max(gap, 0) / bench * max(marja, 0) if intra else None,
                "incredere": incredere(d, volum), "benchmark_mediana": median(altele),
                "marja_mediana": marja, "firme_orase_comparatie": volum,
                "in_clasament": "da" if intra else "nu", "afectata_rev3": "da" if d in AFECTATE_REV3 else "nu",
            })
        maxim = max((r["scor_oportunitate"] or 0 for r in grup), default=0)
        for r in grup:
            if r["scor_oportunitate"] is not None and maxim > 0:
                r["scor_oportunitate"] /= maxim
        randuri += grup
    return randuri


def top(randuri, n=10):
    lipsa = [r for r in randuri if r["localitate"] == TINTA and r["gap"] > 0 and r["scor_oportunitate"]]
    return sorted(lipsa, key=lambda r: (-r["scor_oportunitate"], r["cod_caen"]))[:n]


def scrie(out, randuri):
    rotunde = [{k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in randuri]
    with open(out / "indicator_local__2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rotunde[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rotunde)  # None devine câmp gol
    with open(out / "indicator_local__2025__v1.json", "w", encoding="utf-8") as f:
        json.dump(rotunde, f, ensure_ascii=False, indent=1)


def main():
    staging, out = Path(sys.argv[1]), Path(sys.argv[2])
    prag = int(sys.argv[3]) if len(sys.argv) > 3 else PRAG_PROPUS
    with open(out / "recensamant__populatie_municipii__2021__v1.csv", newline="", encoding="utf-8") as f:
        populatie = {r["localitate"]: (r["judet"], int(r["populatie"])) for r in csv.DictReader(f)}
    with open(out / "mf__agregat_diviziuni__2025__v1.csv", newline="", encoding="utf-8") as f:
        marje = {r["caen_diviziune"]: float(r["marja_mediana"]) for r in csv.DictReader(f)
                 if r["nivel"] == "national" and r["marja_mediana"] != ""}
    firme = numara(staging, populatie)
    print("Totaluri de control:")
    verifica(firme)

    print("\nTop 10 în funcție de prag (diviziuni CAEN, * = afectată de Rev.3):")
    for p in PRAGURI_COMPARATE:
        t = top(indicatori(firme, populatie, marje, p))
        print(f"  prag {p}: " + ", ".join(r["cod_caen"] + ("*" if r["afectata_rev3"] == "da" else "") for r in t))

    randuri = indicatori(firme, populatie, marje, prag)
    scrie(out, randuri)
    print(f"\nScris cu pragul {prag}: {len(randuri)} rânduri. Top 10 care lipsesc în {TINTA}:")
    for r in top(randuri):
        print(f"  {r['cod_caen']}: {r['nr_firme']} firme, densitate {r['firme_la_1000_locuitori']:.3f}, "
              f"benchmark {r['benchmark']:.3f} (mediana {r['benchmark_mediana']:.3f}), "
              f"marja {r['marja_mediana']:.1%}, scor {r['scor_oportunitate']:.2f}"
              + (" [Rev.3]" if r["afectata_rev3"] == "da" else ""))


if __name__ == "__main__":
    main()
