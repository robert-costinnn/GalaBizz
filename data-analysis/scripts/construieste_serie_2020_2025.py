"""E1 + E3: seria de bilanțuri 2020–2025 legată de identificare, plus evoluția și topurile pe ani.

Intrări : date/raw/<an>/web_{uu,bl_bs_sl,ir}_an<an>.txt                  bilanțurile MF, 2020–2025
          <identificare>/date_identificare_platitori_2026_*.txt          fișierele MF de identificare (nu sunt în git)
          date/staging/mf__firme_curate__2025__v1_parte*.csv             scrierea corectă a localităților (E2)
Ieșiri  : date/staging/mf__firme_identitate__2020_2025__v1.csv           o firmă pe rând: cui, denumire, județ, localitate, stare
          date/staging/mf__firme_serie__2020_2025__v1.csv                o firmă și un an pe rând: CAEN, CA, profit, salariați
          date/output/mf__evolutie__2020_2025__v1.csv                    totaluri pe an, național și județul Galați
          date/output/mf__evolutie_diviziuni__2020_2025__v1.csv          la fel, pe diviziuni CAEN
          date/output/mf__top_profit__2020_2024__v1.csv                  top 100 pe fiecare an, național și județul Galați

Rulare (din data-analysis/):
    python -I scripts/construieste_serie_2020_2025.py date/raw <folder_identificare> date/staging date/output

Reguli:
  - intră firmele cu cifra_afaceri > 0 și rezultat net raportat, indiferent de starea lor, la fel în toți anii.
    Starea din sursă e cea din 2026: dacă am filtra după ea, anii vechi ar pierde firmele închise între timp.
    De aceea cifrele pe 2025 de aici diferă puțin de mf__agregat_diviziuni__2025__v1.csv (doar firme active);
  - identificarea e tot din 2026, deci unele firme închise între timp nu au nume și județ. Ele rămân în totalul
    național, dar nu pot fi numărate la Galați. acoperire_firme și acoperire_ca arată cât s-a identificat, la nivel
    național, în anul respectiv. Numărul de firme din Galați în anii vechi e deci subestimat;
  - județul și localitatea sunt cele din 2026, nu cele din anul bilanțului;
  - valori aberante în sursă (o firmă se raportează greșit, nu noi o citim greșit):
      cifra_afaceri sau |profit_net| peste 100 mld. lei  -> firma nu intră în calcule în anul respectiv
        (cel mai mare real: OMV Petrom 2022, 55,9 mld.);
      nr_salariati peste 30.000, sau cel puțin 1.000 cu sub 1.000 lei cifră de afaceri pe salariat -> se ignoră
        doar nr_salariati (cel mai mare real: sub 25.000).
    În mf__firme_serie valorile rămân ca în sursă, cu motivul în coloana valoare_suspecta;
  - nivelul judet_galati_fara_liberty (doar în mf__evolutie): Liberty Galați (CUI 1639739) domină totalul județului
    și nu are bilanț pe 2025, deci trecerea 2024 -> 2025 se citește fără ea;
  - marja_net, crestere_ca (față de anul anterior), marja_atipica: ca în calculeaza_indicatori_2025.py;
  - sumele sunt în lei curenți, necorectate cu inflația; lipsă = câmp gol, niciodată 0;
  - 2020–2024 sunt doar CAEN Rev.2, 2025 amestecă Rev.2 cu Rev.3 (vezi coloana afectata_rev3);
  - băncile nu sunt incluse; persoanele fizice din identificare nu sunt preluate.

Doar bibliotecă standard (fără pandas).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I scoate folderul scriptului din căile de import
from calculeaza_indicatori_2025 import AFECTATE_REV3, ESANTION_MIC, TOP_N, domeniu, intreg, scrie  # noqa: E402

ANI = range(2020, 2026)
LIBERTY = 1639739
MAX_SUMA = 100_000_000_000
MAX_SALARIATI = 30_000
SEDILA = str.maketrans("ŞşŢţ", "ȘșȚț")
PREFIX = re.compile(r"^(municipiul|orașul|oraș|oras|comuna)\s+|^(mun|com)\.\s*", re.I)


def curat(t):
    return " ".join(t.translate(SEDILA).split())


def cheie(t):
    """Localitatea fără diacritice, majuscule și semne, ca să potrivim scrierile diferite."""
    t = unicodedata.normalize("NFKD", t.lower().replace("â", "a").replace("î", "i"))
    return re.sub(r"[^a-z0-9]", "", t)


def titlu(t):
    return re.sub(r"[^\W\d_]+", lambda m: m[0][0].upper() + m[0][1:].lower(), t)


def normalizeaza_judet(t):
    t = curat(t)
    if t == "1.Eroare":
        return ""
    return "București" if "BUCURE" in t.upper() else titlu(t)


def citeste_bilanturi(raw, an):
    for sursa in ("uu", "bl_bs_sl", "ir"):
        with open(raw / str(an) / f"web_{sursa}_an{an}.txt", newline="", encoding="ascii") as f:
            for r in csv.DictReader(f):
                p, q = intreg(r["I18"]), intreg(r["I19"])
                yield (int(r["CUI"]), r["CAEN"].zfill(4), intreg(r["I13"]),
                       None if p is None and q is None else (p or 0) - (q or 0), intreg(r["I20"]), sursa)


def suspecta(ca, profit, salariati):
    """Numele câmpului cu valoare imposibilă, sau șir gol. Pragurile sunt explicate în antet."""
    if abs(ca or 0) > MAX_SUMA or abs(profit or 0) > MAX_SUMA:
        return "cifra_afaceri"
    if salariati and (salariati > MAX_SALARIATI or (salariati >= 1000 and ca and 0 < ca < 1000 * salariati)):
        return "nr_salariati"
    return ""


def citeste_identitate(folder, staging, cui_uri):
    curate, scrieri = {}, {}
    for cale in sorted(staging.glob("mf__firme_curate__2025__v1_parte*.csv")):
        with open(cale, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["denumire"]:
                    curate[int(r["cui"])] = (r["denumire"], r["judet"], r["localitate"], r["stare"])
                    scrieri.setdefault((r["judet"], cheie(r["localitate"])), r["localitate"])
    if not curate:
        sys.exit(f"Lipsesc fișierele mf__firme_curate__2025__v1_parte*.csv din {staging}")
    identitate, stari = {}, {}
    fisiere = sorted(folder.glob("date_identificare_platitori_2026_*.txt"))
    if len(fisiere) != 2:
        sys.exit(f"Aștept 2 fișiere de identificare în {folder}, am găsit {len(fisiere)}")
    for cale in fisiere:
        with open(cale, encoding="utf-8-sig") as f:
            next(f)
            for linie in f:
                c = linie.rstrip("\r\n").split("^")  # fără ghilimele: unele denumiri au ghilimea neînchisă
                if len(c) < 23 or not c[0].isdigit() or int(c[0]) not in cui_uri or c[4] == "PF":
                    continue
                cui, stare = int(c[0]), c[21].strip()
                if cui in identitate and stari[cui] == "INREGISTRAT":
                    continue
                stari[cui] = stare
                if cui in curate:
                    identitate[cui] = curate[cui]
                else:
                    judet = normalizeaza_judet(c[22])
                    loc = PREFIX.sub("", curat(c[5]))
                    if judet == "București" and cheie(loc).startswith("bucuresti"):
                        loc = "București"
                    loc = scrieri.get((judet, cheie(loc)), titlu(loc) if loc.isupper() else loc)
                    identitate[cui] = (curat(c[1]), judet, loc, stare)
    return identitate


def rezumat(g):
    ca, profit = sum(x[2] for x in g), sum(x[3] for x in g)
    sal = [x[4] for x in g if x[4] is not None]
    profitabile = sum(x[3] > 0 for x in g)
    return {
        "nr_firme": len(g), "nr_firme_profitabile": profitabile, "pondere_profitabile": profitabile / len(g),
        "cifra_afaceri": ca, "profit_net": profit, "marja_agregata": profit / ca,
        "marja_mediana": median(x[3] / x[2] for x in g),
        "nr_salariati": sum(sal) if sal else None, "nr_firme_cu_salariati": len(sal),
    }


def top(g, identitate, ca_anterior, clasament, an):
    randuri = []
    for loc, (cui, caen, ca, profit, sal, sursa) in enumerate(sorted(g, key=lambda x: (-x[3], x[0]))[:TOP_N], 1):
        denumire, judet, localitate, stare = identitate.get(cui, ("", "", "", ""))
        vechi = ca_anterior.get(cui)
        randuri.append({
            "clasament": clasament, "loc": loc, "cui": cui, "denumire": denumire, "cod_caen": caen,
            "caen_diviziune": caen[:2], "domeniu": domeniu(caen[:2]), "judet": judet, "localitate": localitate,
            "an_fiscal": an, "cifra_afaceri": ca, "profit_net": profit, "marja_net": profit / ca, "nr_salariati": sal,
            "profit_per_angajat": profit / sal if sal else None, "crestere_ca": ca / vechi - 1 if vechi else None,
            "marja_atipica": "da" if profit > ca else "nu", "stare_sursa": stare, "sursa_bilant": sursa,
        })
    return randuri


def main():
    raw, folder_id, staging, out = (Path(a) for a in sys.argv[1:5])
    cui_uri = {r[0] for an in ANI for r in citeste_bilanturi(raw, an)}
    identitate = citeste_identitate(folder_id, staging, cui_uri)
    print(f"Firme distincte 2020–2025: {len(cui_uri)}, identificate: {len(identitate)}")

    with open(staging / "mf__firme_identitate__2020_2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cui", "denumire", "judet", "localitate", "stare_sursa"])
        w.writerows((cui, *identitate[cui]) for cui in sorted(identitate))

    evolutie, pe_diviziuni, topuri, ca_anterior = [], [], [], {}
    with open(staging / "mf__firme_serie__2020_2025__v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cui", "an_fiscal", "cod_caen", "cifra_afaceri", "profit_net", "nr_salariati", "sursa_bilant", "valoare_suspecta"])
        for an in ANI:
            toate = list(citeste_bilanturi(raw, an))
            w.writerows((c, an, caen, *("" if v is None else v for v in (ca, p, s)), src, suspecta(ca, p, s))
                        for c, caen, ca, p, s, src in toate)
            marcate = [(x, suspecta(*x[2:5])) for x in toate]
            for x, motiv in marcate:
                if motiv:
                    print(f"  {an}: valoare suspectă la {motiv}, CUI {x[0]}: CA {x[2]}, profit {x[3]}, salariați {x[4]}")
            toate = [x if m != "nr_salariati" else (*x[:4], None, x[5]) for x, m in marcate if m != "cifra_afaceri"]
            national = [x for x in toate if x[2] is not None and x[2] > 0 and x[3] is not None]
            galati = [x for x in national if identitate.get(x[0], ("", ""))[1] == "Galați"]
            gasite = [x for x in national if x[0] in identitate]
            acoperire = {"acoperire_firme": len(gasite) / len(national),
                         "acoperire_ca": sum(x[2] for x in gasite) / sum(x[2] for x in national)}
            for nivel, g in (("national", national), ("judet_galati", galati)):
                evolutie.append({"nivel": nivel, "an_fiscal": an, **rezumat(g), **acoperire})
                grupe = defaultdict(list)
                for x in g:
                    grupe[x[1][:2]].append(x)
                randuri = [{"nivel": nivel, "an_fiscal": an, "caen_diviziune": d, "domeniu": domeniu(d), **rezumat(v),
                            "esantion_mic": "da" if len(v) < ESANTION_MIC else "nu",
                            "afectata_rev3": "da" if d in AFECTATE_REV3 else "nu"} for d, v in sorted(grupe.items())]
                for camp in ("nr_firme", "cifra_afaceri", "profit_net"):  # nimic pierdut la grupare
                    assert sum(r[camp] for r in randuri) == evolutie[-1][camp]
                pe_diviziuni += randuri
                if an < 2025:  # pentru 2025 există mf__top_profit__2025__v1.csv
                    topuri += top(g, identitate, ca_anterior, nivel, an)
            evolutie.append({"nivel": "judet_galati_fara_liberty", "an_fiscal": an,
                             **rezumat([x for x in galati if x[0] != LIBERTY]), **acoperire})
            ca_anterior = {x[0]: x[2] for x in toate if x[2] is not None and x[2] > 0}
            print(f"{an}: {len(marcate)} firme, {len(national)} eligibile, {len(galati)} în județul Galați")

    ordine = ("national", "judet_galati", "judet_galati_fara_liberty")
    evolutie.sort(key=lambda r: (ordine.index(r["nivel"]), r["an_fiscal"]))
    pe_diviziuni.sort(key=lambda r: (r["nivel"] != "national", r["caen_diviziune"], r["an_fiscal"]))
    topuri.sort(key=lambda r: (r["clasament"] != "national", r["an_fiscal"], r["loc"]))
    scrie(out / "mf__evolutie__2020_2025__v1.csv", evolutie)
    scrie(out / "mf__evolutie_diviziuni__2020_2025__v1.csv", pe_diviziuni)
    scrie(out / "mf__top_profit__2020_2024__v1.csv", topuri)
    fara_nume = Counter(r["an_fiscal"] for r in topuri if not r["denumire"])
    print("Firme fără denumire în topuri, pe an:", dict(fara_nume))


if __name__ == "__main__":
    main()
