"""E3: băncile după profitul net, pe fiecare an, 2020–2025.

Intrări : date/raw/<an>/web_inst*de*credit*<an>.txt                bilanțurile băncilor (numele fișierului diferă între ani)
          date/staging/mf__banci_identificate__<an>__v1.csv        denumire, județ, localitate, stare
Ieșire  : date/output/mf__top_banci__2020_2025__v1.csv             toate băncile, un rând pe bancă și an

Rulare (din data-analysis/):
    python -I scripts/calculeaza_top_banci_2020_2025.py date/raw date/staging date/output

Reguli:
  - profit_net = I17 („Profit sau (-) pierdere aferent(a) exercitiului”), singurul câmp cu aceeași poziție în toți anii.
    Scriptul verifică la fiecare bancă faptul că e egal cu rezultatul din coloana finală: I21 în 2020 și 2021,
    I20 în 2022, I22 din 2023;
  - ATENȚIE la 2022: descriptorul MF spune I21, dar fișierul are în plus „Venituri totale” în I18, ca în 2023, deci
    rezultatul e în I20. I21 e „activități întrerupte”: gol sau 0;
  - banca fără rezultat raportat (CUI 13710450, 2020 și 2021) rămâne în listă, fără loc și fără profit;
  - cifra_afaceri (I23) există doar din 2024; în rest e goală, la fel și marja_net;
  - marja_net = profit_net / cifra_afaceri, fracție, doar dacă cifra de afaceri e pozitivă;
  - băncile nu intră în topul firmelor (alt format de bilanț, altă definiție a cifrei de afaceri) și nu au număr de
    salariați în sursă;
  - intră toate, și sucursalele băncilor străine și băncile cooperatiste (cooperatista = da);
  - denumirile și stările sunt cele din 2026. Băncile închise între timp pot lipsi din identificare: denumirea e goală;
  - fișierul MF pe 2021 nu conține BRD (CUI 361579), deci topul și totalul pe 2021 sunt incomplete;
  - sumele sunt în lei curenți; lipsă = câmp gol, niciodată 0.

Doar bibliotecă standard (fără pandas).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I scoate folderul scriptului din căile de import
from calculeaza_indicatori_2025 import intreg, scrie  # noqa: E402
from construieste_serie_2020_2025 import ANI, curat, normalizeaza_judet  # noqa: E402

REZULTAT_FINAL = {2020: "I21", 2021: "I21", 2022: "I20", 2023: "I22", 2024: "I22", 2025: "I22"}


def main():
    raw, staging, out = (Path(a) for a in sys.argv[1:4])
    identitate = {}
    for an in ANI:
        with open(staging / f"mf__banci_identificate__{an}__v1.csv", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["denumire"]:
                    identitate[r["cui"]] = (curat(r["denumire"]), normalizeaza_judet(r["judet"]),
                                            curat(r["localitate"]), r["stare"])
    randuri, anterior = [], {}
    for an in ANI:
        fisiere = list((raw / str(an)).glob("web_inst*credit*.txt"))
        if len(fisiere) != 1:
            sys.exit(f"{an}: aștept un singur fișier al băncilor, am găsit {len(fisiere)}")
        with open(fisiere[0], newline="", encoding="ascii") as f:
            citite = list(csv.DictReader(f))
        banci = {r["CUI"]: r for r in citite}
        assert len(banci) == len(citite), f"{an}: același CUI de două ori"
        for cui, r in banci.items():
            assert intreg(r["I17"]) == intreg(r[REZULTAT_FINAL[an]]), f"{an}, CUI {cui}: I17 diferă"
        profit = {cui: intreg(r["I17"]) for cui, r in banci.items()}
        ordine = sorted(banci, key=lambda c: (profit[c] is None, -(profit[c] or 0), int(c)))
        for loc, cui in enumerate(ordine, 1):
            denumire, judet, localitate, stare = identitate.get(cui, ("", "", "", ""))
            ca = intreg(banci[cui].get("I23", ""))
            randuri.append({
                "an_fiscal": an, "loc": loc if profit[cui] is not None else None, "cui": int(cui), "denumire": denumire, "judet": judet,
                "localitate": localitate, "cooperatista": "da" if "COOPERATIST" in denumire else "nu" if denumire else "",
                "profit_net": profit[cui], "profit_net_an_anterior": anterior.get(cui), "cifra_afaceri": ca,
                "marja_net": profit[cui] / ca if profit[cui] is not None and ca and ca > 0 else None, "stare_sursa": stare,
            })
        anterior = profit
        print(f"{an}: {len(banci)} bănci, {sum((p or 0) > 0 for p in profit.values())} cu profit, "
              f"total {sum(p or 0 for p in profit.values())} lei, fără rezultat: {sum(p is None for p in profit.values())}, "
              f"fără denumire: {sum(c not in identitate for c in banci)}")
    scrie(out / "mf__top_banci__2020_2025__v1.csv", randuri)


if __name__ == "__main__":
    main()
