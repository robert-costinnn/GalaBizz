"""E5: evoluția gap-ului Galați față de orașele benchmark, pe diviziuni CAEN, 2020–2025.

Intrări : date/staging/mf__firme_serie__2020_2025__v1.csv       o firmă și un an pe rând (din arhiva lui T)
          date/staging/mf__firme_identitate__2020_2025__v1.csv  județul și localitatea, legate prin cui
          date/output/recensamant__populatie_municipii__2021__v1.csv
          date/output/indicator_local__stabilitate__2025__v1.csv (ce domenii sunt stabile în topul 2025)
Ieșire  : date/output/indicator_local__evolutie__2020_2025__v1.csv   un rând pe an × diviziune, pentru Galați

Rulare (din data-analysis/):
    python -I scripts/calculeaza_evolutie_gap_2020_2025.py date/staging date/output

Reguli (aceleași ca seria lui T, scripts/construieste_serie_2020_2025.py):
  - intră firmele cu cifra_afaceri > 0 și rezultat net raportat, indiferent de stare: starea e cea din 2026 și ar scoate
    din anii vechi firmele închise între timp. Rândurile cu valoare_suspecta = cifra_afaceri nu intră;
  - județul și localitatea sunt cele din 2026 (sediul de azi); firmele închise fără identificare nu pot fi numărate
    la niciun oraș, deci anii vechi sunt subestimați în toate orașele. Gap-ul relativ (gap / benchmark) e mai puțin
    afectat decât densitățile, pentru că lipsa lovește toate orașele;
  - populația e cea din RPL 2021, aceeași în toți anii;
  - benchmark = media densităților din celelalte 7 orașe; gap_relativ = gap / benchmark (ca în indicator_local);
  - 2020–2024 sunt CAEN Rev.2, 2025 amestecă Rev.2 cu Rev.3: în 2025 diviziunile 45, 46, 47, 95 nu se compară;
  - 2025 din acest fișier diferă puțin de indicator_local__2025__v1 (acolo intră doar firmele active).
Lipsă = câmp gol. Doar bibliotecă standard.
"""
import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

ANI = range(2020, 2026)
TINTA = "Galați"
AFECTATE_REV3 = {"45", "46", "47", "95"}


def main():
    staging, out = Path(sys.argv[1]), Path(sys.argv[2])
    with open(out / "recensamant__populatie_municipii__2021__v1.csv", newline="", encoding="utf-8") as f:
        populatie = {r["localitate"]: (r["judet"], int(r["populatie"])) for r in csv.DictReader(f)}
    chei = {(j, o): o for o, (j, _) in populatie.items()}
    with open(staging / "mf__firme_identitate__2020_2025__v1.csv", newline="", encoding="utf-8") as f:
        oras_cui = {int(r["cui"]): chei[r["judet"], r["localitate"]] for r in csv.DictReader(f)
                    if (r["judet"], r["localitate"]) in chei}
    with open(out / "indicator_local__stabilitate__2025__v1.csv", newline="", encoding="utf-8") as f:
        stabil = {r["cod_caen"]: r["stabil"] for r in csv.DictReader(f)}

    firme = Counter()
    with open(staging / "mf__firme_serie__2020_2025__v1.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oras = oras_cui.get(int(r["cui"]))
            if (oras and r["cifra_afaceri"] != "" and int(r["cifra_afaceri"]) > 0 and r["profit_net"] != ""
                    and r["valoare_suspecta"] != "cifra_afaceri"):
                firme[int(r["an_fiscal"]), oras, r["cod_caen"][:2]] += 1

    diviziuni = sorted({d for _, _, d in firme})
    comparatie = [o for o in populatie if o != TINTA]
    randuri = []
    for an in ANI:
        print(an, *(f"{o} {sum(n for (a, x, _), n in firme.items() if a == an and x == o)}" for o in populatie), sep=" | ")
        for d in diviziuni:
            dens = {o: firme[an, o, d] / populatie[o][1] * 1000 for o in populatie}
            altele = [dens[o] for o in comparatie]
            bench = mean(altele)
            gap = bench - dens[TINTA]
            randuri.append({
                "an_fiscal": an, "localitate": TINTA, "cod_caen": d, "nr_firme": firme[an, TINTA, d],
                "firme_la_1000_locuitori": round(dens[TINTA], 4), "benchmark": round(bench, 4),
                "benchmark_mediana": round(median(altele), 4), "gap": round(gap, 4),
                "gap_relativ": round(gap / bench, 4) if bench > 0 else None,
                "firme_orase_comparatie": sum(firme[an, o, d] for o in comparatie),
                "stabil_top_2025": stabil.get(d, "nu"),
                "comparabil": "nu" if an == 2025 and d in AFECTATE_REV3 else "da",
            })
    with open(out / "indicator_local__evolutie__2020_2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(randuri[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(randuri)

    print("\nGap relativ (cât lipsește din benchmark) pentru domeniile din topul 2025:")
    print("CAEN", *ANI, sep="\t")
    for d in [d for d, s in sorted(stabil.items())]:
        valori = {r["an_fiscal"]: r for r in randuri if r["cod_caen"] == d}
        print(d + ("*" if stabil[d] == "da" else ""),
              *(f"{valori[a]['gap_relativ']:.0%}" if a in valori and valori[a]["gap_relativ"] is not None else "-"
                for a in ANI), sep="\t")


if __name__ == "__main__":
    main()
