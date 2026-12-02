"""Generează eșantionul de date pentru backend: 30 de firme din Galați, în formatul din contract.

Intrare : date/staging/mf__firme_identificate__2025__v1_parte*.csv (setul derivat, din arhiva mf__date__2025__v1.zip)
Ieșire  : date/output/exemplu__firme_galati__2025.csv și .json
Selecție: top 22 după profit net + 4 firme fără nr. salariați + 4 firme cu cele mai mari pierderi.

Rulare (din data-analysis/):
    python -I scripts/genereaza_esantion_backend.py date/staging date/output

Reguli aplicate: profit_net = I18 − I19 (null dacă lipsesc ambele), lipsă = null, niciodată 0;
localitatea trece la diacritice cu virgulă și title-case; sume în lei.
Doar bibliotecă standard (fără pandas).
"""
import csv, json, sys
from pathlib import Path

st = Path(sys.argv[1]); out = Path(sys.argv[2])
rows = []
for p in sorted(st.glob("mf__firme_identificate__2025__v1_parte*.csv")):
    with open(p, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["judet"] == "GALAŢI":
                rows.append(r)
def i(v): return int(v) if v != "" else None
recs = []
for r in rows:
    ca = i(r["cifra_afaceri_neta"]); pn, pi = i(r["profit_net"]), i(r["pierdere_neta"])
    profit = None if pn is None and pi is None else (pn or 0) - (pi or 0)
    sal = i(r["nr_mediu_salariati"])
    recs.append({
        "cui": int(r["cui"]), "denumire": r["denumire"] or None, "cod_caen": r["caen"],
        "caen_diviziune": r["caen"][:2], "judet": "Galați", "localitate": r["localitate"].translate(str.maketrans("ţşŢŞ", "țșȚȘ")).title() or None,
        "an_fiscal": 2025, "cifra_afaceri": ca, "profit_net": profit,
        "marja_net": round(profit / ca, 4) if profit is not None and ca and ca > 0 else None,
        "nr_salariati": sal,
        "profit_per_angajat": round(profit / sal, 2) if profit is not None and sal else None,
        "stare": r["stare"] or None, "sursa_bilant": r["sursa_bilant"],
    })
recs.sort(key=lambda x: -(x["profit_net"] if x["profit_net"] is not None else -10**18))
sample = recs[:22] + [x for x in recs if x["nr_salariati"] is None][:4] + [x for x in recs if x["profit_net"] is not None][-4:]
cols = list(sample[0])
with open(out / "exemplu__firme_galati__2025.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n"); w.writeheader()
    for x in sample: w.writerow({k: "" if v is None else v for k, v in x.items()})
with open(out / "exemplu__firme_galati__2025.json", "w", newline="\n", encoding="utf-8") as f:
    json.dump(sample, f, ensure_ascii=False, indent=2)
print(len(sample), "randuri;", len(recs), "firme Galati")
