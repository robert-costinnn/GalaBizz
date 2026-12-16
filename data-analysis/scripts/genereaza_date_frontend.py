"""Fișierul pentru frontend: firmele cu bilanț din județul Galați, 2020–2025, în formatul CompanyDetail.

Intrări : date/staging/mf__firme_identitate__2020_2025__v1.csv   denumire, județ, localitate
          date/staging/mf__firme_serie__2020_2025__v1.csv        CAEN, CA, profit, salariați pe an
          <identificare>/date_identificare_platitori_2026_*.txt  adresa (fișierele MF, nu sunt în git)
          <nomenclator>/n_caen.csv                               denumirile CAEN (ONRC, data.gov.ro, 03.12.2026)
Ieșire  : <ieșire>/frontend__firme_judet_galati__2020_2025__v1.json   listă JSON, o firmă pe linie

Rulare (din data-analysis/):
    python -I scripts/genereaza_date_frontend.py date/staging <folder_identificare> <nomenclator> date/output

Câmpuri (frontend/src/api.ts, Company și Report):
  - id      = CUI-ul ca număr: unic și același la fiecare regenerare; cui = același, ca text;
  - city    = localitatea sediului, cu o singură scriere pentru fiecare localitate (VARIANTE);
  - address = sediul social din identificare: stradă, număr, bloc, localitate, cod poștal. Scara, etajul, apartamentul
              și detaliile nu se preiau: multe sedii sunt locuințe, iar fișierul e public. null dacă sursa nu are
              nici stradă, nici număr, nici bloc;
  - caen    = codul din cel mai recent bilanț al firmei, text pe 4 cifre (în 2025 poate fi Rev.2 sau Rev.3);
  - sector  = denumirea diviziunii (primele 2 cifre din caen), nu a clasei: unele clase și-au schimbat sensul între
              Rev.2 și Rev.3 (4781: comerț la standuri -> comerț cu autovehicule), iar în 2025 nu știm ce versiune a
              folosit firma. Denumirea e cea din Rev.3; diviziunea 45 (auto) există doar în Rev.2;
  - reports = doar anii cu bilanț depus, crescător. revenue, profit și employees sunt în lei, respectiv persoane.

Reguli:
  - lipsă în sursă = null; 0 apare doar unde firma a raportat 0;
  - intră toate firmele, indiferent de starea lor și de cifra de afaceri. Persoanele fizice (TIP_CONTRIB = PF) nu intră;
  - județul, localitatea și adresa sunt cele din 2026, nu cele din anul bilanțului. Firmele închise între timp pot
    lipsi din identificare, deci anii vechi sunt subestimați;
  - băncile nu sunt incluse (alt format de bilanț).

Doar bibliotecă standard (fără pandas).
"""
import csv
import gzip
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

JUDET = "Galați"
NUME_IESIRE = "frontend__firme_judet_galati__2020_2025__v1.json"
SEDILA = str.maketrans("ŞşŢţ", "ȘșȚț")

# Scrieri diferite ale aceleiași localități, rămase după normalizarea din E2
VARIANTE = {
    "Blinzi": "Blânzi", "Blînzi": "Blânzi", "Cosmești Vale": "Cosmeștii-Vale", "Fîntînele": "Fântânele",
    "Fîrțănești": "Fârțănești", "Mindresti": "Mândrești", "Mîndrești": "Mândrești", "Scînteiești": "Scânteiești",
    "Smîrdan": "Smârdan", "Sîrbi": "Sârbi", "Tirgu Bujor": "Târgu Bujor", "Tîrgu Bujor": "Târgu Bujor",
    "Vinatori": "Vânători", "Vînători": "Vânători", "Virlezi": "Vârlezi",
}
# Greșeli de tipar din nomenclatorul ONRC
CORECTURI = {"spotive": "sportive", "activitoți": "activități", "stiințifice": "științifice", "relatii": "relații",
             "direcțiilor(": "direcțiilor ("}
ARTERE = [(re.compile(tipar, re.I), nume) for tipar, nume in (
    (r"^Str\b\.?\s*", "Str. "), (r"^(B-dul|Bld|Bd)\b\.?\s*", "B-dul "), (r"^(Aleea|Ale)\b\.?\s*", "Aleea "),
    (r"^(Calea|Cal)\b\.?\s*", "Calea "), (r"^(Fundătura|Fdt)\b\.?\s*", "Fundătura "), (r"^[ȘS]os\b\.?\s*", "Șos. "),
    (r"^(Prel|Prl)\b\.?\s*", "Prel. "), (r"^(Piața|Pța)\b\.?\s*", "Piața "),
)]
MICI = {"de", "din", "la", "cel", "cea", "lui", "și", "si", "pe", "cu", "în", "in"}
PASTREAZA = re.compile(r"^(?=[IVX]+$)(X{0,2})(IX|IV|V?I{0,3})$|^(DN|DJ|DC|DE|KM|CF|SA|SRL)$")


def curat(t):
    return " ".join(t.translate(SEDILA).split()).strip(" ,.-`")


def cheie(t):
    t = unicodedata.normalize("NFKD", t.lower().replace("â", "a").replace("î", "i"))
    return re.sub(r"[^a-z0-9]", "", t)


def intreg(t):
    return int(t) if t != "" else None


def scriere(t):
    """BRĂILEI -> Brăilei; 1 DECEMBRIE 1918 -> 1 Decembrie 1918. Cuvintele scrise deja normal rămân neschimbate."""
    def cuvant(m):
        c, inceput = m[0], m.start() == 0
        if not c.isupper() or len(c) == 1:
            return c
        if c.lower() in MICI and not inceput:
            return c.lower()
        return c if PASTREAZA.match(c) else c[0] + c[1:].lower()
    return re.sub(r"[^\W\d_]+", cuvant, t)


def strada(text, localitate):
    """Strada fără numele localității: la sate, sursa pune deseori satul în câmpul STRADA."""
    t = curat(text)
    if cheie(re.sub(r"^(Com|Sat|G)\b\.?\s+", "", t, flags=re.I)) in ("", cheie(localitate)):
        return ""
    for tipar, nume in ARTERE:
        if tipar.match(t):
            return nume + scriere(tipar.sub("", t))
    return scriere(t)


def adresa(r, localitate):
    nr, bloc, cod = (curat(r[k]) for k in ("NR", "BLOC", "COD_POSTAL"))
    parti = [" ".join(p for p in (strada(r["STRADA"], localitate), f"nr. {nr}" if nr else "") if p),
             f"bl. {bloc}" if bloc else ""]
    if not any(parti):
        return None
    if not re.fullmatch(r"80\d{4}", cod):  # județul Galați: 800xxx–807xxx
        cod = ""
    return ", ".join(p for p in (*parti, localitate, cod) if p)


def citeste_adrese(folder, firme):
    fisiere = sorted(folder.glob("date_identificare_platitori_2026_*.txt"))
    if len(fisiere) != 2:
        sys.exit(f"Aștept 2 fișiere de identificare în {folder}, am găsit {len(fisiere)}")
    adrese = {}
    for cale in fisiere:
        with open(cale, encoding="utf-8-sig") as f:
            antet = next(f).rstrip("\r\n").split("^")
            for linie in f:
                cui = linie.split("^", 1)[0]
                if cui not in firme:
                    continue
                r = dict(zip(antet, linie.rstrip("\r\n").split("^")))
                if r["TIP_CONTRIB"] != "PF":
                    assert cui not in adrese, f"CUI {cui} apare de două ori în identificare"
                    adrese[cui] = adresa(r, firme[cui]["city"])
    return adrese


def citeste_diviziuni(folder):
    """Diviziune -> denumire: Rev.3 (versiunea 3), completată cu Rev.2 (versiunea 2) unde diviziunea a dispărut."""
    denumiri = {"2": {}, "3": {}}
    with open(folder / "n_caen.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter="^"):
            r = {k: (v or "").strip() for k, v in r.items()}
            if r["VERSIUNE_CAEN"] in denumiri and r["DIVIZIUNEA"] and not r["GRUPA"]:
                nume = " ".join(r["DENUMIRE"].split())
                for gresit, corect in CORECTURI.items():
                    nume = nume.replace(gresit, corect)
                denumiri[r["VERSIUNE_CAEN"]][r["DIVIZIUNEA"]] = nume
    assert (len(denumiri["2"]), len(denumiri["3"])) == (88, 87), "Nomenclatorul CAEN nu are structura așteptată"
    return denumiri["2"] | denumiri["3"]


def main():
    staging, folder_id, folder_caen, out = (Path(a) for a in sys.argv[1:5])
    diviziuni = citeste_diviziuni(folder_caen)
    firme = {}
    with open(staging / "mf__firme_identitate__2020_2025__v1.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["judet"] == JUDET:
                firme[r["cui"]] = {"name": r["denumire"], "city": VARIANTE.get(r["localitate"], r["localitate"])}
    serie = defaultdict(list)
    with open(staging / "mf__firme_serie__2020_2025__v1.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["cui"] in firme:
                if r["valoare_suspecta"]:
                    sys.exit(f"Valoare suspectă la CUI {r['cui']}, {r['an_fiscal']}: de decis înainte de export")
                serie[r["cui"]].append(r)
    adrese = citeste_adrese(folder_id, firme)
    assert set(adrese) == set(firme) == set(serie), "Firme fără rând în identificare sau fără bilanț"

    rezultat = []
    for cui in sorted(firme, key=int):
        ani = sorted(serie[cui], key=lambda r: int(r["an_fiscal"]))
        assert len({r["an_fiscal"] for r in ani}) == len(ani), f"CUI {cui}: două bilanțuri în același an"
        rezultat.append({
            "id": int(cui), "name": firme[cui]["name"], "cui": cui, "city": firme[cui]["city"], "address": adrese[cui],
            "caen": ani[-1]["cod_caen"], "sector": diviziuni[ani[-1]["cod_caen"][:2]],
            "reports": [{"year": int(r["an_fiscal"]), "revenue": intreg(r["cifra_afaceri"]),
                         "profit": intreg(r["profit_net"]), "employees": intreg(r["nr_salariati"])} for r in ani],
        })
    assert all(x["name"] and x["city"] and x["sector"] and re.fullmatch(r"\d{4}", x["caen"]) for x in rezultat)

    text = "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in rezultat) + "\n]\n"
    octeti = text.encode("utf-8")
    (out / NUME_IESIRE).write_bytes(octeti)
    rapoarte = [r for x in rezultat for r in x["reports"]]
    print(f"{len(rezultat)} firme, {len(rapoarte)} bilanțuri, {len(octeti) / 1e6:.1f} MB "
          f"({len(gzip.compress(octeti)) / 1e6:.1f} MB cu gzip)")
    print("Firme pe an:", dict(sorted(Counter(r["year"] for r in rapoarte).items())))
    for camp in ("revenue", "profit", "employees"):
        print(f"{camp}: {sum(r[camp] is None for r in rapoarte)} null, {sum(r[camp] == 0 for r in rapoarte)} raportate 0")
    print(f"Fără adresă: {sum(x['address'] is None for x in rezultat)}; localități: {len({x['city'] for x in rezultat})}; "
          f"coduri CAEN: {len({x['caen'] for x in rezultat})}; sectoare: {len({x['sector'] for x in rezultat})}")


if __name__ == "__main__":
    main()
