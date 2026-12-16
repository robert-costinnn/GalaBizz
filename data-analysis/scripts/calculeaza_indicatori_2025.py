"""E3: topul firmelor după profit și agregatul pe diviziuni CAEN, pentru 2025.

Intrări : date/staging/mf__firme_curate__2025__v1_parte*.csv (din scripts/curatare_firme_2025.awk)
          date/raw/2024/web_{uu,bl_bs_sl,ir}_an2024.txt      (doar pentru crestere_ca)
Ieșiri  : date/output/mf__top_profit__2025__v1.csv           top 100 național + top 100 județul Galați
          date/output/mf__agregat_diviziuni__2025__v1.csv    un rând pe diviziune CAEN, național și județul Galați

Rulare (din data-analysis/):
    python -I scripts/calculeaza_indicatori_2025.py date/staging date/raw date/output

Reguli (README-data.md, secțiunile 7 și 9):
  - intră doar firmele active, cu cifra_afaceri > 0 și rezultat net raportat;
  - active = INREGISTRAT, TRANSFER(SOSIRE), RELUARE ACTIVITATE. Firmele fără identificare (stare goală) nu intră,
    pentru că nu știm dacă sunt active;
  - băncile nu sunt incluse (alt format de bilanț, top separat);
  - marja_net = profit_net / cifra_afaceri, fracție; crestere_ca = CA 2025 / CA 2024 - 1, fracție,
    doar dacă firma are cifra_afaceri > 0 și în 2024;
  - marja_atipica = da când profitul depășește cifra de afaceri (de obicei dividende sau alte venituri financiare);
    firma se marchează, nu se scoate;
  - lipsă = câmp gol, niciodată 0; sume în lei.

În agregat:
  - marja_mediana = mediana marjelor firmelor (nu e trasă de firmele mari sau atipice);
    marja_agregata = profit total / cifră de afaceri totală;
  - nr_salariati = suma la firmele care raportează salariați (nr_firme_cu_salariati);
  - crestere_ca_* se calculează pe firmele cu cifra_afaceri > 0 în ambii ani (nr_firme_doi_ani), grupate după
    diviziunea din 2025, deci trecerea la CAEN Rev.3 nu schimbă grupul între ani;
  - esantion_mic = da sub 30 de firme: marja mediană e fragilă;
  - afectata_rev3 = da la diviziunile 45, 46, 47 și 95: în Rev.3 diviziunea 45 (auto) dispare și se împarte între ele,
    iar bilanțurile 2025 amestecă ambele versiuni.

Doar bibliotecă standard (fără pandas).
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

AN = 2025
ACTIVE = {"INREGISTRAT", "TRANSFER(SOSIRE)", "RELUARE ACTIVITATE"}
TOP_N = 100
ESANTION_MIC = 30
AFECTATE_REV3 = {"45", "46", "47", "95"}

# Aceleași intervale ca în ETL-ul backend (backend/app/etl/caen.py)
DOMENII = [
    (1, 3, "Agricultură, silvicultură și pescuit"),
    (5, 9, "Industria extractivă"),
    (10, 33, "Industria prelucrătoare"),
    (35, 35, "Producția și furnizarea de energie"),
    (36, 39, "Alimentarea cu apă și gestionarea deșeurilor"),
    (41, 43, "Construcții"),
    (45, 47, "Comerț cu ridicata și cu amănuntul"),
    (49, 53, "Transport și depozitare"),
    (55, 56, "Hoteluri și restaurante"),
    (58, 63, "Informații și comunicații"),
    (64, 66, "Intermedieri financiare și asigurări"),
    (68, 68, "Tranzacții imobiliare"),
    (69, 75, "Activități profesionale, științifice și tehnice"),
    (77, 82, "Activități de servicii administrative"),
    (84, 84, "Administrație publică"),
    (85, 85, "Învățământ"),
    (86, 88, "Sănătate și asistență socială"),
    (90, 93, "Activități de spectacole, culturale și recreative"),
    (94, 96, "Alte activități de servicii"),
    (97, 98, "Activități ale gospodăriilor private"),
    (99, 99, "Activități ale organizațiilor extrateritoriale"),
]


def intreg(text):
    return int(text) if text != "" else None


def domeniu(diviziune):
    return next((nume for a, b, nume in DOMENII if a <= int(diviziune) <= b), None)


def citeste_ca_2024(folder):
    """CUI -> cifra de afaceri 2024 (I13)."""
    ca = {}
    for sursa in ("uu", "bl_bs_sl", "ir"):
        with open(folder / "2024" / f"web_{sursa}_an2024.txt", newline="", encoding="ascii") as f:
            for r in csv.DictReader(f):
                ca[int(r["CUI"])] = intreg(r["I13"])
    return ca


def citeste_firme(staging, ca_2024):
    """Firmele eligibile, plus motivele pentru care celelalte au rămas pe dinafară."""
    fisiere = sorted(staging.glob("mf__firme_curate__2025__v1_parte*.csv"))
    if len(fisiere) != 4:
        sys.exit(f"Aștept 4 fișiere mf__firme_curate__2025__v1_parte*.csv în {staging}, am găsit {len(fisiere)}")
    firme, motive = [], Counter()
    for cale in fisiere:
        with open(cale, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ca, profit = intreg(r["cifra_afaceri"]), intreg(r["profit_net"])
                if ca is None or ca <= 0:
                    motive["cifra_afaceri lipsă, 0 sau negativă"] += 1
                elif r["stare"] == "":
                    motive["fără identificare (stare necunoscută)"] += 1
                elif r["stare"] not in ACTIVE:
                    motive["inactivă"] += 1
                elif profit is None:
                    motive["fără rezultat net"] += 1
                else:
                    sal, ca_vechi = intreg(r["nr_salariati"]), ca_2024.get(int(r["cui"]))
                    firme.append({
                        "cui": int(r["cui"]), "denumire": r["denumire"], "cod_caen": r["cod_caen"],
                        "caen_diviziune": r["caen_diviziune"], "domeniu": domeniu(r["caen_diviziune"]),
                        "judet": r["judet"], "localitate": r["localitate"], "an_fiscal": AN,
                        "cifra_afaceri": ca, "profit_net": profit, "marja_net": profit / ca,
                        "nr_salariati": sal, "profit_per_angajat": profit / sal if sal else None,
                        "crestere_ca": ca / ca_vechi - 1 if ca_vechi and ca_vechi > 0 else None,
                        "ca_2024": ca_vechi if ca_vechi and ca_vechi > 0 else None,
                        "marja_atipica": "da" if profit > ca else "nu",
                        "stare_sursa": r["stare"], "sursa_bilant": r["sursa_bilant"],
                    })
    return firme, motive


def top(firme, clasament):
    alese = sorted(firme, key=lambda x: (-x["profit_net"], x["cui"]))[:TOP_N]
    return [{"clasament": clasament, "loc": i, **x} for i, x in enumerate(alese, 1)]


def agregat(firme, nivel):
    grupe = defaultdict(list)
    for x in firme:
        grupe[x["caen_diviziune"]].append(x)
    randuri = []
    for div, g in grupe.items():
        ca, profit = sum(x["cifra_afaceri"] for x in g), sum(x["profit_net"] for x in g)
        sal = [x["nr_salariati"] for x in g if x["nr_salariati"] is not None]
        doi_ani = [x for x in g if x["ca_2024"] is not None]
        profitabile = sum(x["profit_net"] > 0 for x in g)
        randuri.append({
            "nivel": nivel, "an_fiscal": AN, "caen_diviziune": div, "domeniu": domeniu(div),
            "nr_firme": len(g), "nr_firme_profitabile": profitabile, "pondere_profitabile": profitabile / len(g),
            "cifra_afaceri": ca, "profit_net": profit,
            "marja_agregata": profit / ca, "marja_mediana": median(x["marja_net"] for x in g),
            "nr_salariati": sum(sal) if sal else None, "nr_firme_cu_salariati": len(sal),
            "nr_firme_doi_ani": len(doi_ani),
            "crestere_ca_agregata": (sum(x["cifra_afaceri"] for x in doi_ani) / sum(x["ca_2024"] for x in doi_ani) - 1
                                     if doi_ani else None),
            "crestere_ca_mediana": median(x["crestere_ca"] for x in doi_ani) if doi_ani else None,
            "esantion_mic": "da" if len(g) < ESANTION_MIC else "nu",
            "afectata_rev3": "da" if div in AFECTATE_REV3 else "nu",
        })
    # Nicio firmă și niciun leu pierdut la grupare
    assert sum(r["nr_firme"] for r in randuri) == len(firme)
    assert sum(r["profit_net"] for r in randuri) == sum(x["profit_net"] for x in firme)
    assert sum(r["cifra_afaceri"] for r in randuri) == sum(x["cifra_afaceri"] for x in firme)
    return sorted(randuri, key=lambda r: (-r["profit_net"], r["caen_diviziune"]))


def text(camp, valoare):
    if valoare is None:
        return ""
    if isinstance(valoare, float):
        return f"{valoare:.2f}" if camp == "profit_per_angajat" else f"{valoare:.4f}"
    return valoare


def scrie(cale, randuri, fara=()):
    coloane = [c for c in randuri[0] if c not in fara]
    with open(cale, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(coloane)
        w.writerows([text(c, r[c]) for c in coloane] for r in randuri)
    print(f"{cale.name}: {len(randuri)} rânduri")


def main():
    staging, raw, out = (Path(a) for a in sys.argv[1:4])
    firme, motive = citeste_firme(staging, citeste_ca_2024(raw))
    galati = [x for x in firme if x["judet"] == "Galați"]
    print(f"Firme eligibile: {len(firme)}, din care județul Galați: {len(galati)}")
    for motiv, n in motive.most_common():
        print(f"  excluse, {motiv}: {n}")
    print(f"  total citite: {len(firme) + sum(motive.values())}")
    print(f"Cu cifra_afaceri > 0 și în 2024: {sum(x['ca_2024'] is not None for x in firme)}")
    print(f"marja_atipica: {sum(x['marja_atipica'] == 'da' for x in firme)}")
    scrie(out / "mf__top_profit__2025__v1.csv", top(firme, "national") + top(galati, "judet_galati"), fara=("ca_2024",))
    scrie(out / "mf__agregat_diviziuni__2025__v1.csv", agregat(firme, "national") + agregat(galati, "judet_galati"))


if __name__ == "__main__":
    main()
