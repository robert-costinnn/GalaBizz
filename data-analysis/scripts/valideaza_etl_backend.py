"""Validează ETL-ul backend (backend/app/etl) față de setul derivat Data Analysis, firmă cu firmă.

Pași (din data-analysis/, cu codul ETL-ului backend scos separat, la commit-ul de validat):

1. Fișier de identificare în formatul MF (^, cu header), construit din setul derivat, dacă nu ai
   fișierele originale de identificare (~880 MB):
       python -I scripts/valideaza_etl_backend.py identificare date/staging <ident.txt>
2. ETL-ul backend, câte o rulare pe fiecare fișier de bilanț (uu, bl_bs_sl, ir), fiecare în folderul lui:
       python -m app.etl.cli run --bilant date/raw/2025/web_uu_an2025.txt --identificare <ident.txt>
              --year 2025 --outdir <out_uu> --staging <out_uu>
3. Verificarea cifrei de control CUI pe bilanțurile brute (algoritmul oficial, cheia 753217532):
       python -I scripts/valideaza_etl_backend.py cui date/raw/2025
4. Comparația:
       python -I scripts/valideaza_etl_backend.py compara date/staging <diferente.csv> <out_uu> <out_bl_bs_sl> <out_ir>

Ieșirea pasului 4: un CSV cu o linie pe diferență (cui, camp, valoare_noastra, valoare_etl, tip)
și un rezumat JSON alături (același nume, extensia .json). Diferențele sistematice (stare,
diacritice cu sedilă) apar doar în rezumat, nu pe fiecare firmă.
Doar bibliotecă standard.
"""
import collections
import csv
import glob
import json
import os
import sys
import unicodedata
from decimal import ROUND_HALF_UP, Decimal

SEDILA = str.maketrans("ŢţŞş", "ȚțȘș")


def staging_files(staging):
    return sorted(glob.glob(os.path.join(staging, "mf__firme_identificate__2025__v1_parte*.csv")))


def cmd_identificare(staging, out):
    n = 0
    with open(out, "w", encoding="utf-8", newline="") as fo:
        fo.write("COD_FISCAL^DENUMIRE^LOCALITATE^STARE^JUDET\n")
        for p in staging_files(staging):
            with open(p, encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    if r["denumire"] == "" and r["judet"] == "":
                        continue  # CUI fără identificare în sursă
                    fo.write("^".join([r["cui"], r["denumire"], r["localitate"], r["stare"], r["judet"]]) + "\n")
                    n += 1
    print(f"{n} firme cu identificare scrise în {out}")


def cui_oficial(cui):
    s = str(cui).strip()
    if not s.isdigit() or not 2 <= len(s) <= 10:
        return False
    total = sum(int(d) * int(k) for d, k in zip(s[:-1].rjust(9, "0"), "753217532"))
    r = total * 10 % 11
    return (0 if r == 10 else r) == int(s[-1])


def cmd_cui(raw):
    for f in ("uu", "bl_bs_sl", "ir", "instit_de_credit"):
        n = ok = 0
        with open(os.path.join(raw, f"web_{f}_an2025.txt"), encoding="ascii") as fh:
            next(fh)
            for line in fh:
                n += 1
                ok += cui_oficial(line.split(",", 1)[0])
        print(f"{f:18} {n:7} rânduri, {ok:7} CUI valide (algoritm oficial)")


def D(v):
    return None if v in ("", None) else Decimal(v)


def fold(t):
    """Pentru potrivire: fără diacritice, majuscule, fără prefixe administrative, spații normalizate."""
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", t.translate(SEDILA))
    t = "".join(c for c in t if not unicodedata.combining(c)).upper()
    for p in ("MUNICIPIUL ", "MUN. ", "ORAS ", "COMUNA ", "SAT "):
        t = t.removeprefix(p)
    return " ".join(t.replace("-", " ").split())


def cmd_compara(staging, out_csv, etl_dirs):
    ours = {}
    for p in staging_files(staging):
        with open(p, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                ca = D(r["cifra_afaceri_neta"])
                pn, pp = D(r["profit_net"]), D(r["pierdere_neta"])
                net = None if pn is None and pp is None else (pn or 0) - (pp or 0)
                sal = D(r["nr_mediu_salariati"])
                ours[r["cui"]] = dict(
                    sursa=r["sursa_bilant"], denumire=r["denumire"] or None, judet=r["judet"] or None,
                    localitate=r["localitate"] or None, stare=r["stare"] or None, cod_caen=r["caen"],
                    cifra_afaceri=ca, profit_net=net, nr_salariati=sal,
                    marja_net=(net / ca).quantize(Decimal("0.0001"), ROUND_HALF_UP)
                    if net is not None and ca is not None and ca > 0 else None,
                    profit_per_angajat=(net / sal).quantize(Decimal("0.01"), ROUND_HALF_UP)
                    if net is not None and sal else None)
    theirs = {}
    for d in etl_dirs:
        with open(os.path.join(d, "firme_2025.csv"), encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                theirs[r["cui"]] = r

    rows, tipuri, stari, sedila = [], collections.Counter(), collections.Counter(), collections.Counter()

    def dif(cui, camp, a, b, tip):
        rows.append((cui, camp, "" if a is None else a, "" if b is None else b, tip))
        tipuri[(camp, tip)] += 1

    for cui in sorted(ours.keys() - theirs.keys(), key=int):
        dif(cui, "firma", ours[cui]["sursa"], None, "lipsa_din_etl")
    for cui in sorted(theirs.keys() - ours.keys(), key=int):
        dif(cui, "firma", None, theirs[cui]["sursa"], "in_plus_in_etl")

    for cui in sorted(ours.keys() & theirs.keys(), key=int):
        o, t = ours[cui], theirs[cui]
        if o["cod_caen"] != t["cod_caen"]:
            dif(cui, "cod_caen", o["cod_caen"], t["cod_caen"], "valoare_diferita")
        for camp in ("cifra_afaceri", "profit_net", "nr_salariati"):
            if o[camp] != D(t[camp]):
                dif(cui, camp, o[camp], t[camp], "valoare_diferita")
        for camp, tol in (("marja_net", Decimal("0.0001")), ("profit_per_angajat", Decimal("0.01"))):
            a, b = o[camp], D(t[camp])
            if a is None and b is not None:
                dif(cui, camp, a, t[camp], "calculat_desi_trebuia_null")
            elif a is not None and b is None:
                dif(cui, camp, a, t[camp], "null_desi_trebuia_calculat")
            elif a is not None and abs(a - b) > tol:
                dif(cui, camp, a, t[camp], "valoare_diferita")
        for camp in ("denumire", "judet", "localitate"):
            a, b = o[camp], t[camp] or None
            if a and not b:
                dif(cui, camp, a, b, "pierdut_in_etl")
            elif a and fold(a) != fold(b):
                dif(cui, camp, a, b, "valoare_diferita")
            if b and b != b.translate(SEDILA):
                sedila[camp] += 1
        stari[(o["stare"] or "", t["stare"])] += 1

    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cui", "camp", "valoare_noastra", "valoare_etl", "tip"])
        w.writerows(rows)

    def top50(get_ca, get_net, keys):
        ok = [c for c in keys if get_ca(c) is not None and get_ca(c) > 0 and get_net(c) is not None]
        return sorted(ok, key=lambda c: -get_net(c))[:50]

    t_o = top50(lambda c: ours[c]["cifra_afaceri"], lambda c: ours[c]["profit_net"], ours)
    t_t = top50(lambda c: D(theirs[c]["cifra_afaceri"]), lambda c: D(theirs[c]["profit_net"]), theirs)
    rezumat = {
        "firme_set_derivat": len(ours),
        "firme_etl": len(theirs),
        "firme_comune": len(ours.keys() & theirs.keys()),
        "diferente_pe_firma": {f"{c}/{t}": n for (c, t), n in sorted(tipuri.items())},
        "sistematic_stare_noi_vs_etl": {f"{a or 'null'} -> {b}": n for (a, b), n in stari.most_common()},
        "sistematic_sedila_ramasa_in_etl": dict(sedila),
        "top50_profit_ca_pozitiva_aceleasi_pozitii": sum(a == b for a, b in zip(t_o, t_t)),
        "firme_galati": {"set_derivat": sum(o["judet"] == "GALAŢI" for o in ours.values()),
                         "etl": sum(t["judet"] == "Galați" for t in theirs.values())},
    }
    with open(os.path.splitext(out_csv)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(rezumat, f, ensure_ascii=False, indent=2)
    print(json.dumps(rezumat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "identificare":
        cmd_identificare(*args)
    elif cmd == "cui":
        cmd_cui(*args)
    elif cmd == "compara":
        cmd_compara(args[0], args[1], args[2:])
    else:
        sys.exit("comenzi: identificare | cui | compara")
