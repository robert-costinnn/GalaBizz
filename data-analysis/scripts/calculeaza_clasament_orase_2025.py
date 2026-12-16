"""E5 / R6: clasamentul multi-criteriu al celor 8 orașe (Galați + benchmark), 2025.

Intrări : date/staging/mf__firme_curate__2025__v1_parte*.csv   (4 părți, din arhiva lui T)
          date/output/recensamant__populatie_municipii__2021__v1.csv
Ieșiri  : date/output/clasament_orase__2025__v1.csv și .json

Rulare (din data-analysis/):
    python -I scripts/calculeaza_clasament_orase_2025.py date/staging date/output

Firmele: aceleași ca în indicator_local (cifra_afaceri > 0, stare activă, după județ și localitate = sediul social).
Criteriile (toate „mai mare = mai bine”):
  firme_la_1000_locuitori      nr_firme / populație × 1000
  cifra_afaceri_pe_locuitor    lei; suma cifrei de afaceri / populație
  profit_net_pe_locuitor       lei; suma rezultatului net (profit − pierdere) / populație
  pondere_profitabile          firme cu profit_net > 0 / firme cu rezultat raportat
  marja_mediana                mediana marjelor nete ale firmelor (nu e trasă de firmele mari)
  salariati_la_1000_locuitori  suma salariaților din bilanț / populație × 1000 (firmele care raportează)
  diversitate_domenii          indicele Shannon pe diviziuni CAEN, împărțit la ln(numărul de diviziuni), 0–1
Fiecare oraș primește locul 1–8 la fiecare criteriu (egalitate = același loc); rang_mediu = media locurilor,
cu ponderi egale; loc_final după rang_mediu. Cifrele pe locuitor sunt trase de firmele foarte mari cu sediul
în oraș: se citesc împreună cu marja mediană și ponderea profitabilelor.
Lipsă = câmp gol / null. Doar bibliotecă standard.
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ACTIVE = {"INREGISTRAT", "TRANSFER(SOSIRE)", "RELUARE ACTIVITATE"}
CONTROL = {
    "Galați": 8508, "Iași": 14482, "Constanța": 14443, "Brăila": 4909,
    "Bacău": 6190, "Craiova": 11452, "Cluj-Napoca": 26063, "Timișoara": 15605,
}
CRITERII = [
    "firme_la_1000_locuitori", "cifra_afaceri_pe_locuitor", "profit_net_pe_locuitor", "pondere_profitabile",
    "marja_mediana", "salariati_la_1000_locuitori", "diversitate_domenii",
]


def citeste(staging, populatie):
    fisiere = sorted(staging.glob("mf__firme_curate__2025__v1_parte*.csv"))
    if len(fisiere) != 4:
        sys.exit(f"Aștept 4 fișiere mf__firme_curate__2025__v1_parte*.csv în {staging}, am găsit {len(fisiere)}")
    chei = {(judet, oras): oras for oras, (judet, _) in populatie.items()}
    firme = defaultdict(list)
    for cale in fisiere:
        with open(cale, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                oras = chei.get((r["judet"], r["localitate"]))
                ca = r["cifra_afaceri"]
                if oras and ca != "" and int(ca) > 0 and r["stare"] in ACTIVE:
                    firme[oras].append((int(ca), None if r["profit_net"] == "" else int(r["profit_net"]),
                                        None if r["nr_salariati"] == "" else int(r["nr_salariati"]),
                                        r["caen_diviziune"]))
    return firme


def indicatori(oras, judet, pop, lista):
    cu_rezultat = [(ca, p) for ca, p, _, _ in lista if p is not None]
    sal = [s for _, _, s, _ in lista if s is not None]
    div = Counter(d for *_, d in lista)
    shannon = -sum(n / len(lista) * math.log(n / len(lista)) for n in div.values())
    return {
        "localitate": oras, "judet": judet, "populatie": pop, "nr_firme": len(lista),
        "nr_firme_cu_rezultat": len(cu_rezultat), "nr_firme_cu_salariati": len(sal),
        "firme_la_1000_locuitori": len(lista) / pop * 1000,
        "cifra_afaceri_pe_locuitor": sum(ca for ca, *_ in lista) / pop,
        "profit_net_pe_locuitor": sum(p for _, p in cu_rezultat) / pop,
        "pondere_profitabile": sum(p > 0 for _, p in cu_rezultat) / len(cu_rezultat),
        "marja_mediana": median(p / ca for ca, p in cu_rezultat),
        "salariati_la_1000_locuitori": sum(sal) / pop * 1000,
        "diversitate_domenii": shannon / math.log(len(div)),
        "nr_diviziuni": len(div),
    }


def clasament(randuri):
    for c in CRITERII:
        for r in randuri:
            r["loc_" + c] = 1 + sum(o[c] > r[c] for o in randuri)
    for r in randuri:
        r["rang_mediu"] = sum(r["loc_" + c] for c in CRITERII) / len(CRITERII)
    for r in randuri:
        r["loc_final"] = 1 + sum(o["rang_mediu"] < r["rang_mediu"] for o in randuri)
    return sorted(randuri, key=lambda r: (r["loc_final"], r["localitate"]))


def scrie(out, randuri):
    zecimale = {"cifra_afaceri_pe_locuitor": 0, "profit_net_pe_locuitor": 0, "rang_mediu": 2}
    rotunde = [{k: round(v, zecimale.get(k, 4)) if isinstance(v, float) else v for k, v in r.items()} for r in randuri]
    for r in rotunde:
        for k in ("cifra_afaceri_pe_locuitor", "profit_net_pe_locuitor"):
            r[k] = int(r[k])
    with open(out / "clasament_orase__2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rotunde[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rotunde)
    with open(out / "clasament_orase__2025__v1.json", "w", encoding="utf-8") as f:
        json.dump(rotunde, f, ensure_ascii=False, indent=1)
    return rotunde


def main():
    staging, out = Path(sys.argv[1]), Path(sys.argv[2])
    with open(out / "recensamant__populatie_municipii__2021__v1.csv", newline="", encoding="utf-8") as f:
        populatie = {r["localitate"]: (r["judet"], int(r["populatie"])) for r in csv.DictReader(f)}
    firme = citeste(staging, populatie)
    gresite = [o for o, n in CONTROL.items() if len(firme[o]) != n]
    if gresite:
        sys.exit(f"STOP: totalurile nu se potrivesc pentru {', '.join(gresite)}. Nu am scris nimic.")
    randuri = clasament([indicatori(o, j, p, firme[o]) for o, (j, p) in populatie.items()])
    for r in scrie(out, randuri):
        print(r["loc_final"], r["localitate"], r["rang_mediu"], *(r["loc_" + c] for c in CRITERII))


if __name__ == "__main__":
    main()
