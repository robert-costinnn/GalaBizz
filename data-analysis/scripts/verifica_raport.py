"""E6: verifică raportul față de livrabilele generate (fără să modifice nimic).

Se rulează după `genereaza_grafice.py`:
    python scripts/genereaza_grafice.py
    python scripts/verifica_raport.py

Verifică:
  1. fișierele așteptate există (raport.md, 12 tabele, 12 figuri, cifre-cheie.json);
  2. fiecare tabel din raport.md este identic cu fișierul din raport/tabele/ (între marcajele <!-- tabel:... -->);
  3. toate figurile referite în raport există și toate figurile generate sunt referite;
  4. amprentele SHA-256 din cifre-cheie.json corespund fișierelor din date/output/;
  5. cifrele-cheie din text (format românesc) se potrivesc cu cifre-cheie.json, inclusiv cele din E5;
  6. secțiunile de completat și titlurile sunt cele așteptate (cap. 4 singurul rămas „de completat”).

Cod de ieșire 0 dacă totul trece, 1 dacă vreo verificare pică. Doar bibliotecă standard.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent  # data-analysis/
RAPORT = RADACINA / "raport"
OUT = RADACINA / "date" / "output"


def ro(x, zecimale=1):
    if x is None:
        return "—"
    text = f"{x:,.{zecimale}f}"
    return text.replace(",", "@").replace(".", ",").replace("@", ".")


def pct(frac, zecimale=1):
    return f"{ro(frac * 100, zecimale)}%"


def sha256(cale: Path):
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def asteptari(c):
    """Cifrele care trebuie să apară în raport, calculate din cifre-cheie.json."""
    nat25 = c["national"]["2025"]
    gal_act = c["galati"]["total_activ_2025"]
    nat_act = c["national"]["total_activ_2025"]
    sch_nat = c["national"]["schimbare_2020_2025"]
    sch_gal = c["galati"]["schimbare_2020_2025"]
    top_nat10 = c["national"]["top10_firme_2025"]
    top_gal10 = c["galati"]["top10_firme_2025"]
    div_nat = {r["caen_diviziune"]: r for r in c["national"]["top12_diviziuni_2025"]}
    arcada = top_gal10[0]

    def profit_nat_div(cod):
        return div_nat[cod]["profit_net"]

    valori = [
        ("firme 2025 (România)", ro(nat25["nr_firme"], 0)),
        ("CA 2025 (România)", ro(nat25["cifra_afaceri"] / 1e9, 1)),
        ("profit 2025 (România)", ro(nat25["profit_net"] / 1e9, 1)),
        ("pondere profitabile 2025", pct(nat25["pondere_profitabile"])),
        ("marja agregată 2025", pct(nat25["marja_agregata"])),
        ("marja mediană 2025", pct(nat25["marja_mediana"])),
        ("CA 2020→2025 (indice − 100)", ro(sch_nat["cifra_afaceri_indice"] - 100, 1) + "%"),
        ("profit 2020→2025 (indice − 100)", ro(sch_nat["profit_net_indice"] - 100, 1) + "%"),
        ("top 10 național (mld. lei)", ro(sum(r["profit_net"] for r in top_nat10) / 1e9, 1)),
        ("top 10 național pondere", ro(c["national"]["top10_pondere_in_profit_total"], 1) + "%"),
        (
            "comerț 46+47 pondere în profitul național",
            ro((profit_nat_div("46") + profit_nat_div("47")) / nat_act["profit_net"] * 100, 1) + "%",
        ),
        (
            "construcții 41+43 pondere în profitul național",
            ro((profit_nat_div("41") + profit_nat_div("43")) / nat_act["profit_net"] * 100, 1) + "%",
        ),
        ("Galați firme active", ro(gal_act["nr_firme"], 0)),
        ("Galați CA activă (mld. lei)", ro(gal_act["cifra_afaceri"] / 1e9, 2)),
        ("Galați profit activ (mld. lei)", ro(gal_act["profit_net"] / 1e9, 2)),
        ("pondere firme Galați", ro(c["galati_vs_national_2025"]["activ"]["firme_pct"], 2) + "%"),
        ("pondere CA Galați", ro(c["galati_vs_national_2025"]["activ"]["cifra_afaceri_pct"], 2) + "%"),
        ("pondere profit Galați", ro(c["galati_vs_national_2025"]["activ"]["profit_net_pct"], 2) + "%"),
        ("top 10 Galați pondere", ro(c["galati"]["top10_pondere_in_profit_judet"], 1) + "%"),
        ("ARCADA profit (mln lei)", ro(arcada["profit_net"] / 1e6, 1)),
        ("ARCADA pondere în profitul județului", ro(c["galati"]["arcada_pondere_profit_judet"], 1) + "%"),
        ("construcții Galați pondere", ro(c["galati"]["constructii_pondere_profit"], 1) + "%"),
        ("construcții Galați fără ARCADA", ro(c["galati"]["constructii_pondere_fara_arcada"], 1) + "%"),
        (
            "ARCADA în profitul construcțiilor",
            ro(arcada["profit_net"] / (c["galati"]["constructii_profit_mln"] * 1e6) * 100, 1) + "%",
        ),
        ("Galați CA 2020→2025", ro(sch_gal["cifra_afaceri_indice"] - 100, 1) + "%"),
        ("Galați CA 2020→2025 fără Liberty", ro(sch_gal["cifra_afaceri_indice_fara_liberty"] - 100, 1) + "%"),
        ("Liberty pondere CA 2021", ro(c["galati"]["liberty_pondere_ca_2021"], 1) + "%"),
        ("Galați profit 2024→2025 fără Liberty", ro(sch_gal["profit_net_2024_2025_fara_liberty_pct"], 1) + "%"),
        ("Galați marja agregată 2025", pct(c["galati"]["2025"]["marja_agregata"])),
        ("România marja agregată 2025 (activ)", pct(nat_act["profit_net"] / nat_act["cifra_afaceri"])),
        ("Galați profit fără Liberty 2020→2025", ro(c["galati"]["schimbare_profit_fara_liberty_2020_2025_pct"], 1) + "%"),
        ("Top 10 Galați total (mln lei)", ro(c["galati"]["top10_profit_mln"], 1)),
        ("ARCADA (mln lei)", ro(c["galati"]["top10_arcada_mln"], 1)),
        ("Restul locurilor 2–10 (mln lei)", ro(c["galati"]["top10_rest_mln"], 1)),
        ("Diviziunea 42 profit (mln lei)", ro(c["galati"]["divizia_42_profit_mln"], 1)),
        ("ARCADA parte din diviziunea 42", pct(c["galati"]["divizia_42_arcada_parte_pct"] / 100)),
        ("Diviziunea 42 pondere în profitul județului", pct(c["galati"]["divizia_42_pondere_profit_judet"] / 100)),
    ]

    # --- E5: indicator_local, stabilitate, evoluția gap-ului, clasamentul orașelor ---
    e5 = c["E5"]
    op = e5["oportunitati"]
    cl = e5["clasament_orase"]
    top = op["top10"]
    gal = cl["galati"]
    cluj = cl["cluj"]
    valori += [
        ("E5 diviziuni evaluate la Galați", ro(op["diviziuni_galati"], 0)),
        ("E5 diviziuni în clasament", ro(op["in_clasament"], 0)),
        ("E5 diviziuni cu scor pozitiv", ro(op["cu_scor_pozitiv"], 0)),
        ("E5 top scor 62", ro(top[0]["scor_oportunitate"], 2)),
        ("E5 gap 62", ro(top[0]["gap"], 2)),
        ("E5 firme în plus la 62", f"{round(top[0]['gap'] * gal['populatie'] / 1000)} de firme"),
    ]
    for i, r in enumerate(top, 1):
        valori.append((f"E5 top {i} cod", r["cod_caen"]))
        if i > 1:
            valori.append((f"E5 top {i} scor", ro(r["scor_oportunitate"], 2)))
    for cod in ("62", "70", "69", "73", "86", "68"):
        serie = op["serie_gap"][cod]
        valori.append((f"E5 gap {cod} 2025", pct(serie[-1]["gap_relativ"])))
        valori.append((f"E5 gap {cod} 2020", pct(serie[0]["gap_relativ"])))
    valori += [
        ("E5 oraș lider", cl["rows"][0]["localitate"]),
        ("E5 Cluj rang mediu", ro(cluj["rang_mediu"], 2)),
        ("E5 Cluj firme/1.000 loc.", ro(cluj["firme_la_1000_locuitori"], 2)),
        ("E5 Cluj CA/loc.", ro(cluj["cifra_afaceri_pe_locuitor"], 0)),
        ("E5 Galați loc final", ro(gal["loc_final"], 0)),
        ("E5 Galați rang mediu", ro(gal["rang_mediu"], 2)),
        ("E5 Galați populație", ro(gal["populatie"], 0)),
        ("E5 Galați firme", ro(gal["nr_firme"], 0)),
        ("E5 Galați firme/1.000 loc.", ro(gal["firme_la_1000_locuitori"], 2)),
        ("E5 Galați CA/loc.", ro(gal["cifra_afaceri_pe_locuitor"], 0)),
        ("E5 Galați profit/loc.", ro(gal["profit_net_pe_locuitor"], 0)),
        ("E5 Galați marjă mediană", pct(gal["marja_mediana"])),
        ("E5 Galați salariați/1.000 loc.", ro(gal["salariati_la_1000_locuitori"], 1)),
        ("E5 Galați diversitate", ro(gal["diversitate_domenii"], 2)),
        ("E5 Galați loc diversitate", ro(gal["loc_diversitate_domenii"], 0)),
        ("E5 Brăila CA/loc.", ro(cl["rows"][-1]["cifra_afaceri_pe_locuitor"], 0)),
        ("E5 Brăila marjă mediană", pct(cl["rows"][-1]["marja_mediana"])),
    ]
    return valori


# Cifre din tabele / proză care nu sunt în cifre-cheie.json (verificate direct, ca gardă de regresie)
LITERALE = [
    "698.822", "2.720,6", "170,9", "71,8%", "6,3%", "7,9%", "208,2", "187,1", "177,5", "8,4%", "14,8%",
    "19,0 mld. lei", "11,1%", "39,6 mld. lei", "23,1%", "18,9 mld.", "11,0%", "13.755", "34,52", "2,49",
    "7,2%", "1,99%", "1,28%", "1,46%", "516,4", "20,7%", "32,6%", "813,5", "38,0%", "17,2%", "54,6%",
    "30,2%", "62,3%", "57,9%", "26,5%", "5,8%", "295%", "11,0%", "9,8%", "12,7%", "6,4%",
    "3.900.684", "20,5%", "36,9%", "918.334", "3.101", "19 județe", "126 de firme", "29.919.900.100",
    "7 din cele 12", "14,1%", "10,8%", "25,1%", "24,2%", "54,5%", "54,2%", "1,6%", "3,2%", "20,5%", "23,4%",
    "64,6%", "24,7%", "84,0%", "297,1", "614,9", "2,85", "Tabelul 3", "Tabelul 6", "Figura 7",
    # E5
    "locul 16", "Figura 10", "Figura 11", "Figura 12", "Tabelul 9", "Tabelul 10", "Tabelul 11", "Tabelul 12",
    "4,5%", "3,2%", "12,1%", "8,4%", "14,8%", "2,3 ori", "2,7 ori", "3,7 ori", "2,2 ori", "76 de diviziuni",
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    erori = []
    texte_ok = []

    raport_cale = RAPORT / "raport.md"
    if not raport_cale.exists():
        sys.exit("Lipsește raport/raport.md")
    text = raport_cale.read_text(encoding="utf-8")

    # 1. fișiere
    tabele = sorted((RAPORT / "tabele").glob("*.md"))
    if len(tabele) != 12:
        erori.append(f"Aștept 12 tabele, am găsit {len(tabele)}")
    grafice = sorted((RAPORT / "grafice").glob("fig*.png"))
    if len(grafice) != 12:
        erori.append(f"Aștept 12 grafice, am găsit {len(grafice)}")
    cale_json = RAPORT / "cifre-cheie.json"
    if not cale_json.exists():
        sys.exit("Lipsește raport/cifre-cheie.json — rulează întâi genereaza_grafice.py")
    c = json.loads(cale_json.read_text(encoding="utf-8"))

    # 2. tabelele din raport == fișierele generate
    blocuri = re.findall(r"<!-- tabel:([a-z0-9_]+) -->\n(.*?)\n<!-- /tabel -->", text, flags=re.S)
    if len(blocuri) != len(tabele):
        erori.append(f"În raport sunt {len(blocuri)} tabele, pe disc {len(tabele)}")
    for nume, continut in blocuri:
        cale = RAPORT / "tabele" / f"{nume}.md"
        if not cale.exists():
            erori.append(f"Tabelul {nume} e referit în raport, dar lipsește din tabele/")
            continue
        if continut.strip() != cale.read_text(encoding="utf-8").strip():
            erori.append(f"Tabelul {nume} din raport diferă de tabele/{nume}.md")
    nume_blocuri = {n for n, _ in blocuri}
    nume_fisiere = {p.stem for p in tabele}
    for nume in sorted(nume_fisiere - nume_blocuri):
        erori.append(f"Tabelul {nume} există pe disc, dar nu e inclus în raport")
    texte_ok.append(f"tabele: {len(blocuri)} blocate în raport, identice cu tabele/*.md")

    # 3. figurile
    referite = re.findall(r"\]\((grafice/[^)]+\.png)\)", text)
    for rel in referite:
        if not (RAPORT / rel).exists():
            erori.append(f"Figura referită în raport lipsește: {rel}")
    nume_referite = {Path(rel).name for rel in referite}
    for g in grafice:
        if g.name not in nume_referite:
            erori.append(f"Figura {g.name} nu e referită în raport")
    texte_ok.append(f"figuri: {len(referite)} referințe, {len(grafice)} fișiere")
    for mesaj in ("catre-frontend.md", "catre-qa.md"):
        if not (RAPORT / "mesaje" / mesaj).exists():
            erori.append(f"Lipsește mesajul mesaje/{mesaj}")

    # 4. amprente SHA-256
    for nume, amprenta in c["meta"]["sha256_surse"].items():
        cale = OUT / nume
        if not cale.exists():
            erori.append(f"Lipsește sursa {nume}")
        elif sha256(cale) != amprenta:
            erori.append(f"SHA-256 diferit pentru {nume}: fișierul s-a schimbat după generare")
    texte_ok.append("SHA-256: sursele corespund cifre-cheie.json")

    # 5. cifre din text
    lipsa = []
    for descriere, valoare in asteptari(c):
        if valoare not in text:
            lipsa.append(f"{descriere}: «{valoare}» nu apare în raport")
    for literal in LITERALE:
        if literal not in text:
            lipsa.append(f"valoarea «{literal}» nu apare în raport")
    if lipsa:
        erori.extend(lipsa)
    texte_ok.append(f"cifre-cheie: {len(asteptari(c)) + len(LITERALE)} verificări în text")

    # 6. secțiunile de completat și marcajele
    for marcaj in (
        "## 1. Cele mai profitabile firme din România",
        "## 2. Firmele din Galați",
        "## 3. Ce lipsește în Galați",
        "## 4. Forța de muncă — **de completat (E4)**",
        "## 5. Comparația cu alte orașe",
        "## 6. Surse și limite",
    ):
        if marcaj not in text:
            erori.append(f"Lipsește marcajul: {marcaj}")
    for interzis in ("de completat (E5)", "Capitol neînceput: depinde de E5"):
        if interzis in text:
            erori.append(f"Marcaj rămas din versiunea veche: «{interzis}»")
    # capitolul 4 (singurul de completat) nu are voie să conțină cifre cu separatori de mii/procente
    cap4 = text.split("## 4. Forța de muncă")[1].split("## 5. Comparația")[0]
    for semn in ("%", " mld.", " mln."):
        if semn in cap4:
            erori.append(f"Capitolul 4 (de completat) conține cifre («{semn}»)")
    if re.search(r"\d{1,3}(\.\d{3})+", cap4):
        erori.append("Capitolul 4 (de completat) conține numere cu separatori de mii")
    if "<<<<<<<" in text or ">>>>>>>" in text:
        erori.append("Raportul conține marcaje de conflict de merge")

    for linie in texte_ok:
        print(f"OK   {linie}")
    if erori:
        print(f"\n{len(erori)} PROBLEME:")
        for eroare in erori:
            print(f"  - {eroare}")
        sys.exit(1)
    print("\nRaportul e consistent: toate verificările au trecut.")


if __name__ == "__main__":
    main()
