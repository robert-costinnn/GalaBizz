"""E6: grafice, tabele și cifre-cheie din livrabilele E3 (2025 + evoluția 2020–2025).

Intrări (doar din date/output/, nimic citit din raw sau staging):
    mf__evolutie__2020_2025__v1.csv
    mf__evolutie_diviziuni__2020_2025__v1.csv
    mf__agregat_diviziuni__2025__v1.csv
    mf__top_profit__2025__v1.csv
    mf__top_profit__2020_2024__v1.csv
    indicator_local__2025__v1.csv                  (E5 — capitolul 3)
    indicator_local__stabilitate__2025__v1.csv
    indicator_local__evolutie__2020_2025__v1.csv
    clasament_orase__2025__v1.csv                  (E5 — capitolul 5)
    recensamant__populatie_municipii__2021__v1.csv
    frontend__firme_judet_galati__2020_2025__v1.json  (doar numele diviziunilor CAEN, câmpul `sector`)

Ieșiri (implicit, relative la data-analysis/):
    raport/grafice/fig01..fig09*.png        graficele din raport (200 dpi, culorile din identitate-brand.md)
    raport/grafice/index-figuri.md          lista figurilor: titlu, sursă, observații
    raport/tabele/NN_*.md                   tabelele din raport, în markdown
    raport/cifre-cheie.json                 toate cifrele citate în raport + amprente SHA-256 ale surselor
    raport/raport.md                        (dacă există) se actualizează tabelele dintre marcajele <!-- tabel:... -->

Rulare (din data-analysis/):
    python scripts/genereaza_grafice.py                 # folosește date/output și raport
    python scripts/genereaza_grafice.py <output_dir> <raport_dir>

Reguli:
  - graficele se construiesc exclusiv din fișierele din date/output/; nu se recalculează indicatori
    (marje, creșteri) — doar se sumă agregările deja calculate și se împart la totaluri pentru ponderi;
  - sume în lei; în grafice: mld. lei = miliarde lei, mln lei = milioane lei;
  - numerele din texte și tabele folosesc formatul românesc (1.234,5);
  - lipsă = „—”, niciodată 0; fiecare grafic are sursa scrisă în subsol;
  - 2025 amestecă CAEN Rev.2 și Rev.3: diviziunile 45, 46, 47, 95 sunt marcate cu †;
  - sub 30 de firme (esantion_mic = da): marja mediană este fragilă și se marchează cu *.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

RADACINA = Path(__file__).resolve().parent.parent  # data-analysis/

# Criteriile clasamentului orașelor (E5 / R6), în ordinea din fișierul sursă
CRITERII_ORASE = [
    ("firme_la_1000_locuitori", "Firme\n/ 1.000 loc."),
    ("cifra_afaceri_pe_locuitor", "CA\n/ locuitor"),
    ("profit_net_pe_locuitor", "Profit net\n/ locuitor"),
    ("pondere_profitabile", "Firme\nprofitabile"),
    ("marja_mediana", "Marjă\nmediană"),
    ("salariati_la_1000_locuitori", "Salariați\n/ 1.000 loc."),
    ("diversitate_domenii", "Diversitate\ndomenii"),
]

# Culorile din identitate-brand.md (M4)
NAVY = "#001B3A"
TEAL = "#00958D"
TEAL_D = "#07BCA4"
GRI = "#5A6B7B"
GRI_D = "#8A97A6"
GRID = "#DCE5EE"
ALB = "#FFFFFF"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "text.color": NAVY,
        "axes.labelcolor": NAVY,
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,
        "xtick.color": GRI,
        "ytick.color": GRI,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "figure.facecolor": ALB,
        "axes.facecolor": ALB,
        "savefig.facecolor": ALB,
        "legend.frameon": False,
        "hatch.color": NAVY,
        "hatch.linewidth": 0.8,
    }
)


# ----------------------------------------------------------------------------- formatare


def ro(x, zecimale=1):
    """Număr în format românesc: 1234567.89 -> '1.234.567,9'. None -> '—'."""
    if x is None:
        return "—"
    text = f"{x:,.{zecimale}f}"
    return text.replace(",", "@").replace(".", ",").replace("@", ".")


def pct(frac, zecimale=1):
    if frac is None:
        return "—"
    return f"{ro(frac * 100, zecimale)}%"


def mld(lei, zecimale=1):
    return None if lei is None else lei / 1e9 if zecimale else round(lei / 1e9)


def mln(lei, zecimale=1):
    return None if lei is None else lei / 1e6


def wrap(text, latime=34):
    """Rupe un nume lung în două rânduri, fără bibliotecă externă."""
    if len(text) <= latime:
        return text
    cuvinte, linii, curent = text.split(), [], ""
    for cuvant in cuvinte:
        if curent and len(curent) + 1 + len(cuvant) > latime:
            linii.append(curent)
            curent = cuvant
        else:
            curent = f"{curent} {cuvant}".strip()
    if curent:
        linii.append(curent)
    return "\n".join(linii[:2]) + ("…" if len(linii) > 2 else "")


def scurteaza(text, max_litere=38):
    if text is None:
        return "(fără denumire)"
    if len(text) <= max_litere:
        return text
    taiat = text[: max_litere - 1].rsplit(" ", 1)[0].rstrip(" ,;")
    return taiat + "…"


def semne(rand):
    """Steaguri pentru grafice: * eșantion mic, † diviziune afectată de CAEN Rev.3."""
    steag = ""
    if rand.get("esantion_mic") == "da":
        steag += " *"
    if rand.get("afectata_rev3") == "da":
        steag += " †"
    return steag


# ----------------------------------------------------------------------------- citire


def citeste(cale):
    with open(cale, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def intreg(valoare):
    return int(valoare) if valoare not in ("", None) else None


def real(valoare):
    return float(valoare) if valoare not in ("", None) else None


def incarca(out: Path):
    d = {}
    d["evolutie"] = [
        {
            "nivel": r["nivel"],
            "an": int(r["an_fiscal"]),
            "nr_firme": intreg(r["nr_firme"]),
            "nr_firme_profitabile": intreg(r["nr_firme_profitabile"]),
            "pondere_profitabile": real(r["pondere_profitabile"]),
            "cifra_afaceri": intreg(r["cifra_afaceri"]),
            "profit_net": intreg(r["profit_net"]),
            "marja_agregata": real(r["marja_agregata"]),
            "marja_mediana": real(r["marja_mediana"]),
            "nr_salariati": intreg(r["nr_salariati"]),
            "nr_firme_cu_salariati": intreg(r["nr_firme_cu_salariati"]),
            "acoperire_firme": real(r["acoperire_firme"]),
            "acoperire_ca": real(r["acoperire_ca"]),
        }
        for r in citeste(out / "mf__evolutie__2020_2025__v1.csv")
    ]
    d["evolutie_diviziuni"] = [
        {
            "nivel": r["nivel"],
            "an": int(r["an_fiscal"]),
            "caen_diviziune": r["caen_diviziune"],
            "domeniu": r["domeniu"],
            "nr_firme": intreg(r["nr_firme"]),
            "nr_firme_profitabile": intreg(r["nr_firme_profitabile"]),
            "pondere_profitabile": real(r["pondere_profitabile"]),
            "cifra_afaceri": intreg(r["cifra_afaceri"]),
            "profit_net": intreg(r["profit_net"]),
            "marja_agregata": real(r["marja_agregata"]),
            "marja_mediana": real(r["marja_mediana"]),
            "nr_salariati": intreg(r["nr_salariati"]),
            "nr_firme_cu_salariati": intreg(r["nr_firme_cu_salariati"]),
            "esantion_mic": r["esantion_mic"],
            "afectata_rev3": r["afectata_rev3"],
        }
        for r in citeste(out / "mf__evolutie_diviziuni__2020_2025__v1.csv")
    ]
    d["agregat"] = [
        {
            "nivel": r["nivel"],
            "an": int(r["an_fiscal"]),
            "caen_diviziune": r["caen_diviziune"],
            "domeniu": r["domeniu"],
            "nr_firme": intreg(r["nr_firme"]),
            "nr_firme_profitabile": intreg(r["nr_firme_profitabile"]),
            "pondere_profitabile": real(r["pondere_profitabile"]),
            "cifra_afaceri": intreg(r["cifra_afaceri"]),
            "profit_net": intreg(r["profit_net"]),
            "marja_agregata": real(r["marja_agregata"]),
            "marja_mediana": real(r["marja_mediana"]),
            "nr_salariati": intreg(r["nr_salariati"]),
            "nr_firme_cu_salariati": intreg(r["nr_firme_cu_salariati"]),
            "nr_firme_doi_ani": intreg(r["nr_firme_doi_ani"]),
            "crestere_ca_agregata": real(r["crestere_ca_agregata"]),
            "crestere_ca_mediana": real(r["crestere_ca_mediana"]),
            "esantion_mic": r["esantion_mic"],
            "afectata_rev3": r["afectata_rev3"],
        }
        for r in citeste(out / "mf__agregat_diviziuni__2025__v1.csv")
    ]
    d["top"] = [
        {
            "clasament": r["clasament"],
            "loc": int(r["loc"]),
            "cui": int(r["cui"]),
            "denumire": r["denumire"] or None,
            "cod_caen": r["cod_caen"],
            "caen_diviziune": r["caen_diviziune"],
            "domeniu": r["domeniu"],
            "judet": r["judet"] or None,
            "localitate": r["localitate"] or None,
            "an": int(r["an_fiscal"]),
            "cifra_afaceri": intreg(r["cifra_afaceri"]),
            "profit_net": intreg(r["profit_net"]),
            "marja_net": real(r["marja_net"]),
            "nr_salariati": intreg(r["nr_salariati"]),
            "profit_per_angajat": real(r["profit_per_angajat"]),
            "crestere_ca": real(r["crestere_ca"]),
            "marja_atipica": r["marja_atipica"],
            "stare_sursa": r["stare_sursa"],
            "sursa_bilant": r["sursa_bilant"],
        }
        for r in citeste(out / "mf__top_profit__2025__v1.csv")
    ]
    d["indicator"] = [
        {
            "localitate": r["localitate"], "cod_caen": r["cod_caen"], "nr_firme": intreg(r["nr_firme"]),
            "firme_la_1000_locuitori": real(r["firme_la_1000_locuitori"]), "benchmark": real(r["benchmark"]),
            "gap": real(r["gap"]), "scor_oportunitate": real(r["scor_oportunitate"]), "incredere": r["incredere"],
            "benchmark_mediana": real(r["benchmark_mediana"]), "marja_mediana": real(r["marja_mediana"]),
            "firme_orase_comparatie": intreg(r["firme_orase_comparatie"]), "in_clasament": r["in_clasament"],
            "afectata_rev3": r["afectata_rev3"],
        }
        for r in citeste(out / "indicator_local__2025__v1.csv")
    ]
    d["stabilitate"] = [
        {
            "cod_caen": r["cod_caen"], "loc_baza": intreg(r["loc_baza"]), "loc_mediana": intreg(r["loc_mediana"]),
            "loc_fara_cluj": intreg(r["loc_fara_cluj"]), "loc_orase_similare": intreg(r["loc_orase_similare"]),
            "loc_gap_absolut": intreg(r["loc_gap_absolut"]), "variante_in_top10": intreg(r["variante_in_top10"]),
            "stabil": r["stabil"], "afectata_rev3": r["afectata_rev3"],
        }
        for r in citeste(out / "indicator_local__stabilitate__2025__v1.csv")
    ]
    d["evolutie_gap"] = [
        {
            "an": int(r["an_fiscal"]), "localitate": r["localitate"], "cod_caen": r["cod_caen"],
            "nr_firme": intreg(r["nr_firme"]), "firme_la_1000_locuitori": real(r["firme_la_1000_locuitori"]),
            "benchmark": real(r["benchmark"]), "benchmark_mediana": real(r["benchmark_mediana"]),
            "gap": real(r["gap"]), "gap_relativ": real(r["gap_relativ"]),
            "firme_orase_comparatie": intreg(r["firme_orase_comparatie"]),
            "stabil_top_2025": r["stabil_top_2025"], "comparabil": r["comparabil"],
        }
        for r in citeste(out / "indicator_local__evolutie__2020_2025__v1.csv")
    ]
    chei_loc = [c for c, _ in CRITERII_ORASE]
    d["clasament"] = [
        {
            "localitate": r["localitate"], "judet": r["judet"], "populatie": intreg(r["populatie"]),
            "nr_firme": intreg(r["nr_firme"]), "nr_firme_cu_rezultat": intreg(r["nr_firme_cu_rezultat"]),
            "nr_firme_cu_salariati": intreg(r["nr_firme_cu_salariati"]),
            "firme_la_1000_locuitori": real(r["firme_la_1000_locuitori"]),
            "cifra_afaceri_pe_locuitor": real(r["cifra_afaceri_pe_locuitor"]),
            "profit_net_pe_locuitor": real(r["profit_net_pe_locuitor"]),
            "pondere_profitabile": real(r["pondere_profitabile"]), "marja_mediana": real(r["marja_mediana"]),
            "salariati_la_1000_locuitori": real(r["salariati_la_1000_locuitori"]),
            "diversitate_domenii": real(r["diversitate_domenii"]), "nr_diviziuni": intreg(r["nr_diviziuni"]),
            **{f"loc_{c}": intreg(r[f"loc_{c}"]) for c in chei_loc},
            "rang_mediu": real(r["rang_mediu"]), "loc_final": intreg(r["loc_final"]),
        }
        for r in citeste(out / "clasament_orase__2025__v1.csv")
    ]
    d["populatie"] = [
        {"localitate": r["localitate"], "judet": r["judet"], "populatie": intreg(r["populatie"]), "sursa": r["sursa"]}
        for r in citeste(out / "recensamant__populatie_municipii__2021__v1.csv")
    ]
    # Numele diviziunilor CAEN (2 cifre) din câmpul `sector` al fișierului pentru frontend (nomenclator Rev.3;
    # decizia din surse.md: diviziunea 45 ia denumirea din Rev.2). Nu inventăm nume: doar ce e în fișierul livrat.
    nume_div = {}
    with open(out / "frontend__firme_judet_galati__2020_2025__v1.json", encoding="utf-8") as f:
        for firma in json.load(f):
            cod = (firma.get("caen") or "")[:2]
            if cod and firma.get("sector"):
                nume_div.setdefault(cod, firma["sector"])
    d["diviziuni_nume"] = nume_div
    return d


# ----------------------------------------------------------------------------- desen


def stil_axe(ax, axa_grid="y"):
    for parte in ("top", "right"):
        ax.spines[parte].set_visible(False)
    for parte in ("left", "bottom"):
        ax.spines[parte].set_color(GRID)
    ax.tick_params(length=0, pad=6)
    if axa_grid:
        ax.set_axisbelow(True)
        ax.grid(axis=axa_grid, color=GRID, linewidth=0.8)
        ax.grid(axis="x" if axa_grid == "y" else "y", visible=False)


def titlu(fig, text, subtitlu, y_titlu=0.975, y_sub=0.925, x=0.012):
    fig.text(x, y_titlu, text, ha="left", va="top", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(x, y_sub, subtitlu, ha="left", va="top", fontsize=10, color=GRI)


def nota(fig, linii, x=0.012, y=0.012, fontsize=7.8):
    fig.text(x, y, "\n".join(linii), ha="left", va="bottom", fontsize=fontsize, color=GRI, linespacing=1.45)


def salveaza(fig, cale: Path):
    fig.savefig(cale, dpi=200, bbox_inches="tight", pad_inches=0.28)
    plt.close(fig)


def ax_lei_mld(ax, zecimale=0):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, zecimale)))


# ----------------------------------------------------------------------------- figuri


def fig01_evolutie_national(d, grafice: Path):
    nat = sorted([r for r in d["evolutie"] if r["nivel"] == "national"], key=lambda r: r["an"])
    ani = [str(r["an"]) for r in nat]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14.5, 5.6))
    fig.subplots_adjust(left=0.055, right=0.985, top=0.79, bottom=0.2, wspace=0.28)

    # CA
    ca_mld = [r["cifra_afaceri"] / 1e9 for r in nat]
    bare = ax1.bar(ani, ca_mld, width=0.62, color=TEAL)
    bare[-1].set_hatch("///")
    bare[-1].set_edgecolor(ALB)
    for x, val in zip(ani, ca_mld):
        ax1.text(x, val + max(ca_mld) * 0.02, ro(val, 1), ha="center", va="bottom", fontsize=8.4, color=NAVY)
    ax1.set_ylim(0, max(ca_mld) * 1.16)
    ax1.set_title("Cifra de afaceri totală (mld. lei)", loc="left", fontsize=11.5, fontweight="bold", pad=12)
    stil_axe(ax1)
    ax_lei_mld(ax1)

    # Profit net
    profit_mld = [r["profit_net"] / 1e9 for r in nat]
    bare = ax2.bar(ani, profit_mld, width=0.62, color=NAVY)
    bare[-1].set_hatch("///")
    bare[-1].set_edgecolor(ALB)
    for x, val in zip(ani, profit_mld):
        ax2.text(x, val + max(profit_mld) * 0.02, ro(val, 1), ha="center", va="bottom", fontsize=8.8, color=NAVY)
    ax2.set_ylim(0, max(profit_mld) * 1.16)
    ax2.set_title("Profit net total (mld. lei)", loc="left", fontsize=11.5, fontweight="bold", pad=12)
    stil_axe(ax2)
    ax_lei_mld(ax2)

    # Marje
    agr = [r["marja_agregata"] * 100 for r in nat]
    med = [r["marja_mediana"] * 100 for r in nat]
    ax3.plot(ani, agr, color=TEAL, marker="o", markersize=6, linewidth=2.4, label="marjă agregată", zorder=3)
    ax3.plot(ani, med, color=NAVY, marker="s", markersize=5.5, linewidth=2.2, linestyle="--", label="marjă mediană", zorder=3)
    for valori, culoare, sus in ((agr, TEAL, False), (med, NAVY, True)):
        ax3.text(ani[0], valori[0] - 0.8, f"{ro(valori[0], 1)}%", ha="left", va="top", fontsize=8.6, color=culoare)
        if sus:
            ax3.text(ani[-1], valori[-1] + 0.8, f"{ro(valori[-1], 1)}%", ha="right", va="bottom", fontsize=8.6, color=culoare)
        else:
            ax3.text(ani[-1], valori[-1] - 0.8, f"{ro(valori[-1], 1)}%", ha="right", va="top", fontsize=8.6, color=culoare)
    ax3.set_ylim(0, 20)
    ax3.set_yticks([0, 5, 10, 15, 20])
    ax3.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{ro(v, 0)}%"))
    ax3.set_title("Marja netă: agregată vs mediană", loc="left", fontsize=11.5, fontweight="bold", pad=12)
    ax3.legend(loc="lower left", bbox_to_anchor=(0.0, 0.0), fontsize=9, handlelength=1.8, borderaxespad=0.3)
    stil_axe(ax3)

    titlu(
        fig,
        "România: cifra de afaceri, profitul net și marja, 2020–2025",
        "Firme cu cifra de afaceri > 0 și rezultat net raportat · sume în lei curenți, neajustate cu inflația",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 · fișier: data/output/mf__evolutie__2020_2025__v1.csv (nivel = national) · anii 2020–2024 sunt doar CAEN Rev.2, 2025 amestecă Rev.2 și Rev.3 (hașura).",
            "Marja agregată = profit net total / cifra de afaceri totală; marja mediană = mediana marjelor firmelor. Numărul de firme și sumele includ toate firmele cu bilanț, indiferent de starea din 2026.",
        ],
    )
    salveaza(fig, grafice / "fig01_evolutie_national_2020_2025.png")


def fig05_galati_vs_national(d, grafice: Path):
    nat = sorted([r for r in d["evolutie"] if r["nivel"] == "national"], key=lambda r: r["an"])
    gal = sorted([r for r in d["evolutie"] if r["nivel"] == "judet_galati"], key=lambda r: r["an"])
    fara = sorted([r for r in d["evolutie"] if r["nivel"] == "judet_galati_fara_liberty"], key=lambda r: r["an"])
    ani = [str(r["an"]) for r in nat]

    def indice(serie):
        baza = serie[0]["cifra_afaceri"]
        return [r["cifra_afaceri"] / baza * 100 for r in serie]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8))
    fig.subplots_adjust(left=0.065, right=0.975, top=0.79, bottom=0.27, wspace=0.2)

    for serie, culoare, stil, nume in (
        (indice(nat), NAVY, "-", "România"),
        (indice(gal), TEAL, "-", "Galați (total județ)"),
        (indice(fara), TEAL_D, "--", "Galați fără Liberty"),
    ):
        ax1.plot(ani, serie, color=culoare, linestyle=stil, linewidth=2.4, marker="o", markersize=5, label=nume)
        ax1.text(ani[-1], serie[-1] + 2.5, ro(serie[-1], 0), color=culoare, fontsize=8.6, ha="right", va="bottom")
    ax1.axhline(100, color=GRID, linewidth=1)
    ax1.set_ylim(90, max(indice(nat)) * 1.1)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 0)))
    ax1.set_title("Cifra de afaceri: indice 2020 = 100", loc="left", fontsize=11.5, fontweight="bold", pad=12)
    ax1.legend(loc="upper left", fontsize=9, handlelength=2.2)
    stil_axe(ax1)

    ax2.plot(ani, [r["marja_agregata"] * 100 for r in nat], color=NAVY, linewidth=2.4, marker="o", markersize=5, label="România")
    ax2.plot(ani, [r["marja_agregata"] * 100 for r in gal], color=TEAL, linewidth=2.4, marker="o", markersize=5, label="Galați (total județ)")
    ax2.plot(
        ani,
        [r["marja_agregata"] * 100 for r in fara],
        color=TEAL_D,
        linestyle="--",
        linewidth=2.4,
        marker="s",
        markersize=4.5,
        label="Galați fără Liberty",
    )
    ax2.set_xticks(range(len(ani)))
    ax2.set_xticklabels(ani)
    ax2.set_xlim(-0.25, 5.95)
    ax2.text(5.08, nat[-1]["marja_agregata"] * 100, f"{ro(nat[-1]['marja_agregata'] * 100, 1)}%", color=NAVY, fontsize=8.6, ha="left", va="center")
    ax2.text(5.08, fara[-1]["marja_agregata"] * 100, f"{ro(fara[-1]['marja_agregata'] * 100, 1)}%", color=TEAL_D, fontsize=8.6, ha="left", va="center")
    ax2.axhline(0, color=GRI_D, linewidth=0.8)
    ax2.set_ylim(-0.6, max(r["marja_agregata"] * 100 for r in gal) * 1.35)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{ro(v, 1)}%"))
    ax2.set_title("Marja netă agregată: Galați vs România", loc="left", fontsize=11.5, fontweight="bold", pad=12)
    ax2.legend(loc="upper left", fontsize=9, handlelength=2.2)
    stil_axe(ax2)

    titlu(
        fig,
        "Galați față de România, 2020–2025: creșterea și marja, cu și fără Liberty",
        "Liberty Galați (CUI 1639739) nu are bilanț în setul 2025; seria „fără Liberty” arată județul fără ea în toți anii",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 · fișier: data/output/mf__evolutie__2020_2025__v1.csv (nivel = national / judet_galati / judet_galati_fara_liberty) · sume în lei curenți.",
            "Atenție: numele, județul și starea sunt din identificarea 2026; firmele închise între timp fără identificare intră în totalul național, dar nu și în Galați.",
            "Acoperirea națională a identificării: 89,1% din firme în 2020 → 99,5% în 2025, deci creșterea Galațiului în anii vechi este ușor supraevaluată.",
        ],
    )
    salveaza(fig, grafice / "fig05_galati_vs_national_2020_2025.png")


def fig_top_firme(randuri, cale: Path, titlu_text, subtitlu_text, national: bool):
    fig, ax = plt.subplots(figsize=(12.4, 7.0))
    fig.subplots_adjust(left=0.355, right=0.975, top=0.82, bottom=0.145)

    randuri = list(reversed(randuri))
    etichete = [f"{r['loc']}. {wrap(scurteaza(r['denumire'], 74), 40)}" for r in randuri]
    profit = [r["profit_net"] / (1e9 if national else 1e6) for r in randuri]
    culori = [NAVY if r["marja_atipica"] == "da" else TEAL for r in randuri]
    bare = ax.barh(etichete, profit, height=0.66, color=culori)
    for bara, r in zip(bare, randuri):
        if r["marja_atipica"] == "da":
            bara.set_hatch("////")
            bara.set_edgecolor(ALB)
    maxim = max(profit)
    for bara, r in zip(bare, randuri):
        val = r["profit_net"] / (1e9 if national else 1e6)
        if national:
            text = f"CA {ro(r['cifra_afaceri'] / 1e9, 1)} mld. · marjă {pct(r['marja_net'])}"
        else:
            text = f"CA {ro(r['cifra_afaceri'] / 1e6, 0)} mln. · marjă {pct(r['marja_net'])}"
        if r["marja_atipica"] == "da":
            text += " · marjă > 100%"
        ax.text(val + maxim * 0.015, bara.get_y() + bara.get_height() / 2, text, va="center", fontsize=8.6, color=NAVY)
    ax.set_xlim(0, maxim * 1.62)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 1 if national else 0)))
    ax.set_xlabel("Profit net (mld. lei)" if national else "Profit net (mln. lei)", fontsize=9.5, labelpad=8)
    ax.tick_params(axis="y", labelsize=8.8)
    stil_axe(ax, axa_grid="x")

    titlu(fig, titlu_text, subtitlu_text)
    linii = [
        "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__top_profit__2025__v1.csv · firme active cu cifra de afaceri > 0 și rezultat net raportat · sume în lei.",
        "Bară calculează profitul net; textul din dreapta dă cifra de afaceri și marja netă (profit net / cifra de afaceri).",
    ]
    if national:
        linii.append("Bară hașurată = marjă peste 100% (profit > cifră de afaceri, de regulă venituri din dividende): firma se marchează, nu se exclude.")
    else:
        linii.append("Galați = județul Galați (nu doar municipiul); sediile sociale ale firmelor din afara municipiului apar la localitatea lor.")
    nota(fig, linii)
    salveaza(fig, cale)


def fig06_top10_galati(d, grafice: Path):
    """Sarcina 1b: top 10 firme din județul Galați după profit net, 2025.

    ARCADA e de ~10 ori peste locul 2, deci figura are două panouri: toate cele 10 firme (scară liniară)
    și locurile 2–10 fără ARCADA (aceeași unitate), ca să se vadă bine și celelalte firme.
    """
    randuri = sorted([r for r in d["top"] if r["clasament"] == "judet_galati"], key=lambda r: r["loc"])[:10]
    arcada = randuri[0]["profit_net"] / 1e6
    rest = sum(r["profit_net"] for r in randuri[1:]) / 1e6
    total = sum(r["profit_net"] for r in randuri) / 1e6

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 7.0), gridspec_kw={"width_ratios": [1.0, 1.05]})
    fig.subplots_adjust(left=0.235, right=0.985, top=0.8, bottom=0.19, wspace=0.72)

    toate = list(reversed(randuri))
    etichete = [f"{r['loc']}. {wrap(scurteaza(r['denumire'], 48), 30)}" for r in toate]
    valori = [r["profit_net"] / 1e6 for r in toate]
    bare = ax1.barh(etichete, valori, height=0.66, color=TEAL)
    for bara, val in zip(bare, valori):
        ax1.text(val + max(valori) * 0.02, bara.get_y() + bara.get_height() / 2, ro(val, 1), va="center", fontsize=8.8, color=NAVY)
    ax1.set_xlim(0, max(valori) * 1.24)
    ax1.set_title("Toate cele 10 firme", loc="left", fontsize=11.2, fontweight="bold", pad=10)
    ax1.tick_params(axis="y", labelsize=8.4)
    stil_axe(ax1, axa_grid="x")

    restul = list(reversed(randuri[1:]))
    etichete2 = [f"{r['loc']}. {wrap(scurteaza(r['denumire'], 44), 34)}" for r in restul]
    valori2 = [r["profit_net"] / 1e6 for r in restul]
    bare2 = ax2.barh(etichete2, valori2, height=0.66, color=TEAL)
    for bara, r in zip(bare2, restul):
        val = r["profit_net"] / 1e6
        ax2.text(
            val + max(valori2) * 0.02,
            bara.get_y() + bara.get_height() / 2,
            f"{ro(val, 1)} mln. · marjă {pct(r['marja_net'])}",
            va="center",
            fontsize=8.4,
            color=NAVY,
        )
    ax2.set_xlim(0, max(valori2) * 2.05)
    ax2.set_title("Locurile 2–10, fără ARCADA (aceeași unitate)", loc="left", fontsize=11.2, fontweight="bold", pad=10)
    ax2.tick_params(axis="y", labelsize=8.4)
    stil_axe(ax2, axa_grid="x")

    titlu(
        fig,
        "Top 10 firme din județul Galați, 2025: ARCADA depășește restul locurilor 2–10 la un loc",
        f"Profit net în milioane de lei (mln. lei) · firme active · județul Galați · ARCADA {ro(arcada, 1)} mln. din {ro(total, 1)} mln. lei (restul 2–10: {ro(rest, 1)} mln.)",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__top_profit__2025__v1.csv (clasament judet_galati).",
            "Panoul din dreapta are aceleași firme și aceeași unitate (mln. lei) ca panoul din stânga, fără ARCADA, ca să se vadă bine locurile 2–10; textul dă marja netă.",
            "Galați = tot județul, la localitatea din sursă; firme active cu cifră de afaceri > 0 și rezultat net raportat; sume în lei.",
        ],
    )
    salveaza(fig, grafice / "fig06_top10_firme_galati_2025.png")


def fig04_profit_galati(d, grafice: Path):
    """Sarcina 1a: profitul net al județului Galați, 2020–2025, fără Liberty (nu are bilanț pe 2025)."""
    fara = sorted([r for r in d["evolutie"] if r["nivel"] == "judet_galati_fara_liberty"], key=lambda r: r["an"])
    ani = [str(r["an"]) for r in fara]
    valori = [r["profit_net"] / 1e9 for r in fara]
    crestere = (valori[-1] / valori[0] - 1) * 100
    varf = max(valori)
    varf_an = ani[valori.index(varf)]

    fig, ax = plt.subplots(figsize=(11.8, 6.3))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.79, bottom=0.235)
    culori = [NAVY if a == varf_an else TEAL for a in ani]
    ax.bar(ani, valori, width=0.56, color=culori)
    for x, val in zip(ani, valori):
        ax.text(x, val + varf * 0.02, ro(val, 2), ha="center", va="bottom", fontsize=10.5, color=NAVY)
    ax.set_ylim(0, varf * 1.2)
    ax.set_yticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 1)))
    ax.set_ylabel("Profit net (mld. lei)", fontsize=10, labelpad=8)
    ax.tick_params(axis="x", labelsize=10)
    stil_axe(ax)

    titlu(
        fig,
        f"Profitul net al județului Galați, fără Liberty: +{ro(crestere, 1)}% din 2020, dar sub vârful din 2022",
        "Profit net total, miliarde de lei (mld. lei) · firme cu cifră de afaceri > 0 și rezultat net raportat · 2020–2025",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2020–2025 · fișier: data/output/mf__evolutie__2020_2025__v1.csv (nivel judet_galati_fara_liberty).",
            "Liberty Galați (CUI 1639739) este exclusă din toți anii, pentru că nu are bilanț depus pe 2025. Bară bleumarin = vârful seriei (2022).",
            "Toate firmele cu bilanț (indiferent de stare); sume în lei curenți, neajustate cu inflația; anii 2020–2024 sunt doar CAEN Rev.2.",
        ],
    )
    salveaza(fig, grafice / "fig04_profit_galati_2020_2025.png")


def fig07_diviziuni_galati(d, grafice: Path):
    """Sarcina 1c: cele mai profitabile diviziuni CAEN din județul Galați, 2025, după profit_net total."""
    gal = [r for r in d["agregat"] if r["nivel"] == "judet_galati"]
    top = sorted(gal, key=lambda r: -r["profit_net"])[:10]
    tot_profit = sum(r["profit_net"] for r in gal)
    arcada = next(r for r in d["top"] if r["clasament"] == "judet_galati" and r["loc"] == 1)
    div42 = next(r for r in gal if r["caen_diviziune"] == "42")
    arcada_in_42 = arcada["profit_net"] / div42["profit_net"]  # fracție

    fig, ax = plt.subplots(figsize=(12.8, 7.7))
    fig.subplots_adjust(left=0.31, right=0.975, top=0.835, bottom=0.14)
    randuri = list(reversed(top))
    etichete = [f"{r['caen_diviziune']} · {wrap(r['domeniu'], 28)}" for r in randuri]
    valori = [r["profit_net"] / 1e6 for r in randuri]
    culori = [NAVY if r["afectata_rev3"] == "da" else TEAL for r in randuri]
    bare = ax.barh(etichete, valori, height=0.66, color=culori)
    for bara, r in zip(bare, randuri):
        if r["afectata_rev3"] == "da":
            bara.set_hatch("////")
            bara.set_edgecolor(ALB)
    maxim = max(valori)
    for bara, r in zip(bare, randuri):
        val = r["profit_net"] / 1e6
        if r["caen_diviziune"] == "42":
            text = (
                f"{ro(val, 1)} mln. · din care ARCADA {ro(arcada['profit_net'] / 1e6, 1)} ({pct(arcada_in_42)})"
                f" · {ro(r['nr_firme'], 0)} firme"
            )
        else:
            text = f"{ro(val, 1)} mln. · {ro(r['nr_firme'], 0)} firme · marjă agr. {pct(r['marja_agregata'])}{semne(r)}"
        ax.text(val + maxim * 0.015, bara.get_y() + bara.get_height() / 2, text, va="center", fontsize=8.4, color=NAVY)
    ax.set_xlim(0, maxim * 1.9)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 0)))
    ax.set_xlabel("Profit net total pe diviziune (mln. lei)", fontsize=9.5, labelpad=8)
    ax.tick_params(axis="y", labelsize=9.2)
    stil_axe(ax, axa_grid="x")

    titlu(
        fig,
        f"Diviziunea 42 face {pct(div42['profit_net'] / tot_profit)} din profitul județului Galați, din care {pct(arcada_in_42)} vine de la ARCADA",
        "Cele mai profitabile 10 diviziuni CAEN după profit net total · județul Galați · 2025 · milioane de lei (mln. lei)",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__agregat_diviziuni__2025__v1.csv (nivel judet_galati) · firme active cu cifră de afaceri > 0 și rezultat net.",
            "Eticheta arată codul diviziunii CAEN (2 cifre) și secțiunea CAEN (coloana domeniu); denumirile diviziunilor (2 cifre, Rev.3) sunt în frontend__firme_judet_galati__2020_2025__v1.json (câmpul sector) și apar în capitolul 3.",
            f"La diviziunea 42, {pct(arcada_in_42)} din profitul net vine de la ARCADA COMPANY SA (CUI 5437520). † Diviziunile 46 și 47 sunt afectate de trecerea CAEN Rev.2 → Rev.3 și nu se compară cu anii anteriori.",
        ],
    )
    salveaza(fig, grafice / "fig07_diviziuni_profit_galati_2025.png")


def fig02_diviziuni_national(d, grafice: Path):
    nat = sorted([r for r in d["agregat"] if r["nivel"] == "national"], key=lambda r: -r["profit_net"])[:12]
    fig, ax = plt.subplots(figsize=(12.4, 7.6))
    fig.subplots_adjust(left=0.35, right=0.975, top=0.845, bottom=0.12)

    randuri = list(reversed(nat))
    etichete = [f"{r['caen_diviziune']} · {wrap(r['domeniu'], 31)}" for r in randuri]
    valori = [r["profit_net"] / 1e9 for r in randuri]
    culori = [NAVY if r["afectata_rev3"] == "da" else TEAL for r in randuri]
    bare = ax.barh(etichete, valori, height=0.68, color=culori)
    for bara, r in zip(bare, randuri):
        if r["afectata_rev3"] == "da":
            bara.set_hatch("////")
            bara.set_edgecolor(ALB)
    maxim = max(valori)
    for bara, r in zip(bare, randuri):
        text = f"n = {ro(r['nr_firme'], 0)} firme · marjă agr. {pct(r['marja_agregata'])}{semne(r)}"
        ax.text(r["profit_net"] / 1e9 + maxim * 0.015, bara.get_y() + bara.get_height() / 2, text, va="center", fontsize=8.6, color=NAVY)
    ax.set_xlim(0, maxim * 1.62)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 0)))
    ax.set_xlabel("Profit net total pe diviziune (mld. lei)", fontsize=9.5, labelpad=8)
    ax.tick_params(axis="y", labelsize=9.3)
    stil_axe(ax, axa_grid="x")

    titlu(
        fig,
        "România 2025: cele mai profitabile 12 diviziuni CAEN",
        "Firme active cu cifra de afaceri > 0 și rezultat net · diviziunea CAEN = primele 2 cifre ale codului",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__agregat_diviziuni__2025__v1.csv (nivel = national) · sume în lei.",
            "† Diviziune afectată de trecerea CAEN Rev.2 → Rev.3 (45, 46, 47, 95): bilanțurile 2025 amestecă cele două versiuni, deci comparația cu anii anteriori nu se face pe aceste diviziuni.",
            "* Sub 30 de firme: marja mediană e fragilă și nu se folosește pentru concluzii. Marja agregată = profit total / cifră de afaceri totală.",
        ],
    )
    salveaza(fig, grafice / "fig02_top_diviziuni_profit_national_2025.png")


def fig09_marja_galati_vs_national(d, grafice: Path):
    gal = {r["caen_diviziune"]: r for r in d["agregat"] if r["nivel"] == "judet_galati"}
    nat = {r["caen_diviziune"]: r for r in d["agregat"] if r["nivel"] == "national"}
    alese = sorted(
        [r for r in gal.values() if r["esantion_mic"] == "nu"], key=lambda r: -r["nr_firme"]
    )[:12]
    alese.sort(key=lambda r: nat[r["caen_diviziune"]]["marja_mediana"])

    fig, ax = plt.subplots(figsize=(12.2, 7.3))
    fig.subplots_adjust(left=0.345, right=0.955, top=0.835, bottom=0.14)

    etichete, y = [], range(len(alese))
    for r in alese:
        etichete.append(f"{r['caen_diviziune']} · {wrap(r['domeniu'], 31)}{semne(r)}")
    for i, r in enumerate(alese):
        a = nat[r["caen_diviziune"]]["marja_mediana"] * 100
        b = r["marja_mediana"] * 100
        ax.plot([a, b], [i, i], color=GRID, linewidth=2.2, zorder=1)
        ax.scatter([a], [i], s=52, facecolor=ALB, edgecolor=NAVY, linewidth=1.8, zorder=3)
        ax.scatter([b], [i], s=62, color=TEAL, zorder=4)
        ax.text(max(a, b) + 1.2, i, f"{ro(b, 1)}% vs {ro(a, 1)}%", va="center", fontsize=8.4, color=NAVY)
    ax.set_yticks(list(y))
    ax.set_yticklabels(etichete, fontsize=9.2)
    ax.set_xlim(0, max(max(r["marja_mediana"] * 100, nat[r["caen_diviziune"]]["marja_mediana"] * 100) for r in alese) * 1.42)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{ro(v, 0)}%"))
    ax.set_xlabel("Marja netă mediană (%)", fontsize=9.5, labelpad=8)
    ax.scatter([], [], s=52, facecolor=ALB, edgecolor=NAVY, linewidth=1.8, label="România")
    ax.scatter([], [], s=62, color=TEAL, label="Galați")
    ax.legend(loc="lower right", ncol=2, fontsize=9, scatterpoints=1, bbox_to_anchor=(1.0, 1.005), handletextpad=0.4)
    stil_axe(ax, axa_grid="x")

    titlu(
        fig,
        "Marja netă mediană pe diviziune, 2025: Galați vs România",
        "Cele mai mari 12 diviziuni din Galați după numărul de firme · text: Galați % vs România %",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__agregat_diviziuni__2025__v1.csv (nivel = judet_galati și national) · firme active cu cifra de afaceri > 0 și rezultat net.",
            "Marja mediană = mediana marjelor firmelor din diviziune; nu este trasă de firmele foarte mari. Sunt incluse doar diviziunile cu cel puțin 30 de firme în Galați.",
            "† Diviziune afectată de trecerea CAEN Rev.2 → Rev.3 (45, 46, 47, 95). Diferențele pe aceste diviziuni nu se compară cu anii anteriori.",
        ],
    )
    salveaza(fig, grafice / "fig09_marja_mediana_galati_vs_national_2025.png")


def fig08_structura_galati(d, grafice: Path):
    gal = [r for r in d["agregat"] if r["nivel"] == "judet_galati"]
    tot_firme = sum(r["nr_firme"] for r in gal)
    tot_ca = sum(r["cifra_afaceri"] for r in gal)
    alese = sorted(gal, key=lambda r: -r["cifra_afaceri"])[:10]

    fig, ax = plt.subplots(figsize=(12.2, 7.2))
    fig.subplots_adjust(left=0.34, right=0.965, top=0.835, bottom=0.15)

    pozitii = list(range(len(alese)))
    inaltime = 0.37
    etichete = [f"{r['caen_diviziune']} · {wrap(r['domeniu'], 31)}" for r in alese]
    firme_p = [r["nr_firme"] / tot_firme * 100 for r in alese]
    ca_p = [r["cifra_afaceri"] / tot_ca * 100 for r in alese]
    y = [len(alese) - 1 - p for p in pozitii]
    ax.barh([v + inaltime / 2 for v in y], firme_p, height=inaltime, color=GRI_D, label="pondere în numărul de firme")
    ax.barh([v - inaltime / 2 for v in y], ca_p, height=inaltime, color=TEAL, label="pondere în cifra de afaceri")
    for v, fp, cp in zip(y, firme_p, ca_p):
        ax.text(fp + 0.5, v + inaltime / 2, f"{ro(fp, 1)}%", va="center", fontsize=8.4, color=GRI)
        ax.text(cp + 0.5, v - inaltime / 2, f"{ro(cp, 1)}%", va="center", fontsize=8.6, color=NAVY)
    ax.set_yticks(y)
    ax.set_yticklabels(etichete, fontsize=9.2)
    ax.set_xlim(0, max(ca_p) * 1.28)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{ro(v, 0)}%"))
    ax.set_xlabel("Pondere în totalul județului Galați (%)", fontsize=9.5, labelpad=8)
    ax.legend(loc="lower right", fontsize=9)
    stil_axe(ax, axa_grid="x")

    titlu(
        fig,
        "Galați 2025: primele 10 diviziuni CAEN după cifra de afaceri",
        "Cât cântărește fiecare diviziune în cifra de afaceri a județului, față de cât cântărește în numărul de firme",
    )
    nota(
        fig,
        [
            "Sursa: Ministerul Finanțelor (data.gov.ro), bilanțuri 2025 · fișier: data/output/mf__agregat_diviziuni__2025__v1.csv (nivel = judet_galati) · firme active cu cifra de afaceri > 0 și rezultat net.",
            "Totalul județului: " + f"{ro(tot_firme, 0)} firme, cifră de afaceri {ro(tot_ca / 1e9, 2)} mld. lei. Ponderile se calculează din totalurile județului, nu din valorile rotunjite.",
            "† Diviziunile 45, 46, 47 și 95 sunt afectate de trecerea CAEN Rev.2 → Rev.3 în 2025; aici 46 și 47 apar în top. Sumele sunt în lei curenți.",
        ],
    )
    salveaza(fig, grafice / "fig08_structura_galati_2025.png")


def fig10_oportunitati_galati(d, grafice: Path):
    """Cap. 3: top 10 diviziuni CAEN din Galați după scorul de oportunitate (E5, 2025)."""
    gal = [r for r in d["indicator"] if r["localitate"] == "Galați"]
    top = sorted([r for r in gal if (r["scor_oportunitate"] or 0) > 0], key=lambda r: (-r["scor_oportunitate"], r["cod_caen"]))[:10]
    stabil = {r["cod_caen"]: r["stabil"] for r in d["stabilitate"]}
    randuri = list(reversed(top))
    etichete = []
    for r in randuri:
        nume = d["diviziuni_nume"].get(r["cod_caen"], "")
        etichete.append(f"{r['cod_caen']} · {wrap(nume, 30)}" if nume else r["cod_caen"])
    valori = [r["scor_oportunitate"] for r in randuri]
    culori = [
        NAVY if r["cod_caen"] == "62" else (TEAL if stabil.get(r["cod_caen"]) == "da" else GRI_D) for r in randuri
    ]

    fig, ax = plt.subplots(figsize=(13.2, 7.6))
    fig.subplots_adjust(left=0.30, right=0.975, top=0.825, bottom=0.19)
    bare = ax.barh(etichete, valori, height=0.68, color=culori)
    for bara, r in zip(bare, randuri):
        val = r["scor_oportunitate"]
        text = f"{ro(val, 2)} · gap {ro(r['gap'], 2)} firme/1.000 loc. · {ro(r['nr_firme'], 0)} firme"
        if r["cod_caen"] != "62" and stabil.get(r["cod_caen"]) != "da":
            text += " †"
        ax.text(val + 0.015, bara.get_y() + bara.get_height() / 2, text, va="center", fontsize=8.4, color=NAVY)
    ax.set_xlim(0, 2.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: ro(v, 2)))
    ax.set_xlabel("Scor de oportunitate (0–1; provizoriu, fără factorul forței de muncă)", fontsize=9.3, labelpad=8)
    ax.tick_params(axis="y", labelsize=8.9)
    stil_axe(ax, axa_grid="x")

    titlu(
        fig,
        "Galați 2025: 62 (IT) are cel mai mare scor de oportunitate, dar cinci domenii din top 10 sunt stabile",
        "Scor de oportunitate (0–1) · firme active cu sediul în municipiul Galați · 2025 · top 10 diviziuni CAEN",
    )
    nota(
        fig,
        [
            "Sursa: date/output/indicator_local__2025__v1.csv (localitate = Galați) · firme active cu cifră de afaceri > 0, după sediul social; populația: RPL 2021.",
            "Scor = max(gap, 0) / benchmark × marja mediană națională a diviziunii, apoi împărțit la scorul maxim al municipiului (max = 1; se compară doar în interiorul orașului); prag D3 = 100 de firme în cele 7 orașe de comparație; benchmark = media densităților din celelalte 7 orașe.",
            "Verde = stabil în toate cele 5 variante; gri = în top 10 la varianta de bază, dar nu stabil (†). Bleumarin = 62 (IT): locul 1 la bază, dar locul 16 față de orașele similare (fără Cluj-Napoca, Iași, Timișoara).",
        ],
    )
    salveaza(fig, grafice / "fig10_oportunitati_galati_2025.png")


def fig11_evolutie_gap(d, grafice: Path):
    """Cap. 3: gap-ul relativ Galați vs orașele benchmark, 2020–2025 (5 diviziuni stabile + 62)."""
    coduri = ["62", "70", "69", "73", "86", "68"]
    culori = {"62": NAVY, "70": TEAL, "69": TEAL_D, "73": "#5E9C95", "86": GRI, "68": "#3F6E8C"}
    fig, ax = plt.subplots(figsize=(12.4, 6.8))
    fig.subplots_adjust(left=0.075, right=0.975, top=0.79, bottom=0.27)
    for cod in coduri:
        serie = sorted(
            [r for r in d["evolutie_gap"] if r["localitate"] == "Galați" and r["cod_caen"] == cod], key=lambda r: r["an"]
        )
        assert [r["an"] for r in serie] == [2020, 2021, 2022, 2023, 2024, 2025], cod
        ani = [r["an"] for r in serie]
        val = [r["gap_relativ"] * 100 for r in serie]
        stil = (0, (5, 2)) if cod == "62" else "-"
        ax.plot(
            ani, val, color=culori[cod], linestyle=stil, linewidth=2.4, marker="o", markersize=4.5,
            label=f"{cod} · {ro(val[-1], 1)}%" + (" (nestabil)" if cod == "62" else ""),
        )
    ax.set_xticks([2020, 2021, 2022, 2023, 2024, 2025])
    ax.set_xlim(2019.85, 2025.15)
    ax.set_ylim(0, 80)
    ax.set_yticks([0, 10, 20, 30, 40, 50, 60, 70])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{ro(v, 0)}%"))
    ax.set_ylabel("Gap relativ (%)", fontsize=9.8, labelpad=8)
    ax.legend(loc="lower center", ncol=3, fontsize=8.8, handlelength=2.2, columnspacing=1.6, bbox_to_anchor=(0.5, 0.02))
    stil_axe(ax)

    titlu(
        fig,
        "Galațiul rămâne în urma orașelor benchmark la aceleași domenii în fiecare an, 2020–2025",
        "Gap relativ (%) = (benchmark − densitatea Galațiului) / benchmark · 5 diviziuni stabile + 62 (IT) · 2020–2025",
    )
    nota(
        fig,
        [
            "Sursa: date/output/indicator_local__evolutie__2020_2025__v1.csv (localitate = Galați) și indicator_local__stabilitate__2025__v1.csv · benchmark = media densităților din celelalte 7 orașe; populația RPL 2021.",
            "Firme cu cifră de afaceri > 0 și rezultat raportat, indiferent de stare; în 2025 valorile diferă puțin de indicator_local (unde intră doar firmele active).",
            "Anii vechi sunt subestimați în toate orașele (firme închise fără identificare), de aceea se citește gap-ul relativ, nu densitatea; diviziunile 45, 46, 47 și 95 nu sunt comparabile în 2025 și nu apar.",
        ],
    )
    salveaza(fig, grafice / "fig11_evolutie_gap_galati_2020_2025.png")


def fig12_clasament_orase(d, grafice: Path):
    """Cap. 5: clasamentul celor 8 orașe (Galați + benchmark) pe 7 criterii, 2025 (E5 / R6)."""
    randuri = sorted(d["clasament"], key=lambda r: r["loc_final"])
    chei = [c for c, _ in CRITERII_ORASE]
    etichete_col = [lbl for _, lbl in CRITERII_ORASE]
    mat = [[r["loc_" + c] for c in chei] for r in randuri]
    harta = LinearSegmentedColormap.from_list("locuri", ["#007E77", "#3FA79D", "#9AD3CC", "#E9F3F6"])

    fig, ax = plt.subplots(figsize=(12.8, 7.0))
    fig.subplots_adjust(left=0.155, right=0.985, top=0.78, bottom=0.175)
    ax.imshow(mat, cmap=harta, vmin=1, vmax=8, aspect="auto")
    for i in range(len(randuri)):
        for j in range(len(chei)):
            loc = mat[i][j]
            ax.text(j, i, str(loc), ha="center", va="center", fontsize=10.5, fontweight="bold",
                    color=ALB if loc <= 3 else NAVY)
    ax.set_xticks(range(len(chei)))
    ax.set_xticklabels(etichete_col, fontsize=8.8, linespacing=1.25)
    ax.set_yticks(range(len(randuri)))
    ax.set_yticklabels([f"{r['loc_final']}. {r['localitate']}" for r in randuri], fontsize=9.4)
    for eticheta in ax.get_yticklabels():
        if "Galați" in eticheta.get_text():
            eticheta.set_fontweight("bold")
            eticheta.set_color(NAVY)
    ax.tick_params(length=0, pad=8)
    for muchie in ax.spines.values():
        muchie.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, len(chei))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(randuri))], minor=True)
    ax.grid(which="minor", color=ALB, linewidth=2)
    ax.tick_params(which="minor", length=0)

    titlu(
        fig,
        "Clasamentul orașelor, 2025: Cluj-Napoca e locul 1, Galați locul 7 din 8 — doar diversitatea iese în evidență",
        "Locul la fiecare criteriu (1 = cel mai bun, 8 = cel mai slab) · 7 criterii cu ponderi egale · Galați + 7 orașe benchmark · 2025",
    )
    nota(
        fig,
        [
            "Sursa: date/output/clasament_orase__2025__v1.csv · firme active cu cifră de afaceri > 0, după sediul social; populația: RPL 2021 (Recensământ).",
            "Cifrele pe locuitor sunt trase de firmele mari cu sediul în oraș (o singură firmă are 43% din cifra de afaceri a Craiovei și 30% din a Bacăului) — se citesc împreună cu marja mediană și ponderea firmelor profitabile.",
            "Diversitatea = indicele Shannon pe diviziuni CAEN, normalizat 0–1; locul final e după media celor 7 locuri (rang mediu), cu ponderi egale.",
        ],
    )
    salveaza(fig, grafice / "fig12_clasament_orase_2025.png")


# ----------------------------------------------------------------------------- tabele


def tabel(cale: Path, titlu_antet, coloane, randuri, aliniere):
    """Scrie un tabel markdown simplu, cu separator de aliniere."""
    linii = [f"| {' | '.join(coloane)} |", "|" + "|".join(aliniere) + "|"]
    for rand in randuri:
        linii.append("| " + " | ".join(str(c) for c in rand) + " |")
    cale.write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    return {"titlu": titlu_antet, "coloane": coloane, "randuri": len(randuri)}


def tabele(d, dir_tabele: Path):
    dir_tabele.mkdir(parents=True, exist_ok=True)
    index = {}

    nat = sorted([r for r in d["evolutie"] if r["nivel"] == "national"], key=lambda r: r["an"])
    randuri = [
        [
            r["an"],
            ro(r["nr_firme"], 0),
            ro(r["pondere_profitabile"] * 100, 1) + "%",
            ro(r["cifra_afaceri"] / 1e9, 1),
            ro(r["profit_net"] / 1e9, 1),
            pct(r["marja_agregata"]),
            pct(r["marja_mediana"]),
            ro(r["nr_salariati"], 0),
        ]
        for r in nat
    ]
    index["01_evolutie_national"] = tabel(
        dir_tabele / "01_evolutie_national.md",
        "Tabelul 1. România, 2020–2025: firme, cifră de afaceri, profit net și marjă",
        ["An", "Firme", "Profitabile", "CA (mld. lei)", "Profit net (mld. lei)", "Marjă agregată", "Marjă mediană", "Salariați"],
        randuri,
        ["---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"],
    )

    gal = sorted([r for r in d["evolutie"] if r["nivel"] == "judet_galati"], key=lambda r: r["an"])
    fara = sorted([r for r in d["evolutie"] if r["nivel"] == "judet_galati_fara_liberty"], key=lambda r: r["an"])
    randuri = [
        [
            g["an"],
            ro(g["nr_firme"], 0),
            ro(g["pondere_profitabile"] * 100, 1) + "%",
            ro(g["cifra_afaceri"] / 1e9, 2),
            ro(g["profit_net"] / 1e9, 2),
            pct(g["marja_agregata"]),
            pct(g["marja_mediana"]),
            ro(f["profit_net"] / 1e9, 2),
            pct(f["marja_agregata"]),
        ]
        for g, f in zip(gal, fara)
    ]
    index["02_evolutie_galati"] = tabel(
        dir_tabele / "02_evolutie_galati.md",
        "Tabelul 2. Județul Galați, 2020–2025, cu și fără Liberty (CUI 1639739)",
        ["An", "Firme", "Profitabile", "CA (mld. lei)", "Profit net (mld. lei)", "Marjă agregată", "Marjă mediană", "Profit net fără Liberty (mld. lei)", "Marjă agregată fără Liberty"],
        randuri,
        ["---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"],
    )

    top_gal = sorted([r for r in d["top"] if r["clasament"] == "judet_galati"], key=lambda r: r["loc"])[:10]
    randuri = [
        [
            r["loc"],
            r["denumire"],
            r["cui"],
            r["cod_caen"],
            ro(r["cifra_afaceri"] / 1e6, 1),
            ro(r["profit_net"] / 1e6, 1),
            pct(r["marja_net"]),
            ro(r["nr_salariati"], 0),
            ("—" if r["crestere_ca"] is None else pct(r["crestere_ca"])),
        ]
        for r in top_gal
    ]
    index["03_top10_galati"] = tabel(
        dir_tabele / "03_top10_galati.md",
        "Tabelul 3. Top 10 firme din județul Galați după profit net, 2025",
        ["Loc", "Firma", "CUI", "CAEN", "CA (mln lei)", "Profit net (mln lei)", "Marjă netă", "Salariați", "Creștere CA 2024→2025"],
        randuri,
        ["---:", "---", "---:", "---", "---:", "---:", "---:", "---:", "---:"],
    )

    top_nat = sorted([r for r in d["top"] if r["clasament"] == "national"], key=lambda r: r["loc"])[:10]
    randuri = [
        [
            r["loc"],
            r["denumire"],
            r["judet"],
            ro(r["cifra_afaceri"] / 1e9, 1),
            ro(r["profit_net"] / 1e9, 1),
            pct(r["marja_net"]),
            ro(r["nr_salariati"], 0),
            "da" if r["marja_atipica"] == "da" else "nu",
        ]
        for r in top_nat
    ]
    index["04_top10_national"] = tabel(
        dir_tabele / "04_top10_national.md",
        "Tabelul 4. Top 10 firme din România după profit net, 2025",
        ["Loc", "Firma", "Județ", "CA (mld. lei)", "Profit net (mld. lei)", "Marjă netă", "Salariați", "Marjă atipică"],
        randuri,
        ["---:", "---", "---", "---:", "---:", "---:", "---:", "---"],
    )

    nat_div = sorted([r for r in d["agregat"] if r["nivel"] == "national"], key=lambda r: -r["profit_net"])[:12]
    randuri = []
    for r in nat_div:
        nota_rand = []
        if r["esantion_mic"] == "da":
            nota_rand.append("eșantion mic (*)")
        if r["afectata_rev3"] == "da":
            nota_rand.append("CAEN Rev.3 (†)")
        randuri.append(
            [
                r["caen_diviziune"],
                r["domeniu"],
                ro(r["nr_firme"], 0),
                ro(r["cifra_afaceri"] / 1e9, 1),
                ro(r["profit_net"] / 1e9, 2),
                pct(r["marja_agregata"]),
                pct(r["marja_mediana"]),
                ro(r["pondere_profitabile"] * 100, 1) + "%",
                ", ".join(nota_rand) if nota_rand else "—",
            ]
        )
    index["05_top_diviziuni_national"] = tabel(
        dir_tabele / "05_top_diviziuni_national.md",
        "Tabelul 5. România 2025: top 12 diviziuni CAEN după profit net total",
        ["Cod", "Domeniu", "Firme", "CA (mld. lei)", "Profit net (mld. lei)", "Marjă agregată", "Marjă mediană", "Profitabile", "Note"],
        randuri,
        ["---", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---"],
    )

    gal_div = [r for r in d["agregat"] if r["nivel"] == "judet_galati"]
    tot_firme = sum(r["nr_firme"] for r in gal_div)
    tot_ca = sum(r["cifra_afaceri"] for r in gal_div)
    tot_profit = sum(r["profit_net"] for r in gal_div)
    gal_top = sorted(gal_div, key=lambda r: -r["cifra_afaceri"])[:10]
    randuri = []
    for r in gal_top:
        randuri.append(
            [
                r["caen_diviziune"],
                r["domeniu"],
                ro(r["nr_firme"], 0),
                ro(r["nr_firme"] / tot_firme * 100, 1) + "%",
                ro(r["cifra_afaceri"] / 1e9, 2),
                ro(r["cifra_afaceri"] / tot_ca * 100, 1) + "%",
                ro(r["profit_net"] / 1e6, 1),
                ro(r["profit_net"] / tot_profit * 100, 1) + "%",
                pct(r["marja_agregata"]),
                pct(r["marja_mediana"]),
                ro(r["pondere_profitabile"] * 100, 1) + "%",
                semne(r).strip() or "—",
            ]
        )
    index["06_structura_galati"] = tabel(
        dir_tabele / "06_structura_galati.md",
        "Tabelul 6. Județul Galați 2025: primele 10 diviziuni CAEN după cifra de afaceri",
        ["Cod", "Domeniu", "Firme", "Pondere firme", "CA (mld. lei)", "Pondere CA", "Profit net (mln lei)", "Pondere profit", "Marjă agregată", "Marjă mediană", "Profitabile", "Note"],
        randuri,
        ["---", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---"],
    )

    nat_map = {r["caen_diviziune"]: r for r in d["agregat"] if r["nivel"] == "national"}
    alese = sorted([r for r in gal_div if r["esantion_mic"] == "nu"], key=lambda r: -r["nr_firme"])[:12]
    randuri = []
    for r in alese:
        n = nat_map[r["caen_diviziune"]]
        dif = (r["marja_mediana"] - n["marja_mediana"]) * 100
        randuri.append(
            [
                r["caen_diviziune"],
                r["domeniu"],
                ro(r["nr_firme"], 0),
                pct(r["marja_mediana"]),
                pct(n["marja_mediana"]),
                ("+" if dif > 0 else "") + ro(dif, 2) + " pp",
                "†" if r["afectata_rev3"] == "da" else "—",
            ]
        )
    index["07_marja_mediana_galati_vs_national"] = tabel(
        dir_tabele / "07_marja_mediana_galati_vs_national.md",
        "Tabelul 7. Marja netă mediană, 2025: Galați vs România, cele mai mari 12 diviziuni din Galați",
        ["Cod", "Domeniu", "Firme în Galați", "Marjă mediană Galați", "Marjă mediană România", "Diferență Galați − România", "Notă"],
        randuri,
        ["---", "---", "---:", "---:", "---:", "---:", "---"],
    )

    nat_ag = [r for r in d["agregat"] if r["nivel"] == "national"]
    n_firme = sum(r["nr_firme"] for r in nat_ag)
    n_ca = sum(r["cifra_afaceri"] for r in nat_ag)
    n_profit = sum(r["profit_net"] for r in nat_ag)
    n_prof = sum(r["nr_firme_profitabile"] for r in nat_ag)
    g_prof = sum(r["nr_firme_profitabile"] for r in gal_div)

    randuri = [
        ["Firme (nr.)", ro(tot_firme, 0), ro(n_firme, 0), ro(tot_firme / n_firme * 100, 2) + "%"],
        ["Profitabile (% din firme)", ro(g_prof / tot_firme * 100, 1) + "%", ro(n_prof / n_firme * 100, 1) + "%", "—"],
        ["Cifra de afaceri (mld. lei)", ro(tot_ca / 1e9, 2), ro(n_ca / 1e9, 2), ro(tot_ca / n_ca * 100, 2) + "%"],
        ["Profit net (mld. lei)", ro(tot_profit / 1e9, 2), ro(n_profit / 1e9, 2), ro(tot_profit / n_profit * 100, 2) + "%"],
        ["Marjă netă agregată", pct(tot_profit / tot_ca), pct(n_profit / n_ca), "—"],
    ]
    index["08_galati_vs_national_2025"] = tabel(
        dir_tabele / "08_galati_vs_national_2025.md",
        "Tabelul 8. Galați vs România, 2025 (firme active cu CA > 0 și rezultat net)",
        ["Indicator", "Galați", "România", "Pondere Galați"],
        randuri,
        ["---", "---:", "---:", "---:"],
    )

    # ---- E5: indicator_local (cap. 3) ----
    nume_div = d["diviziuni_nume"]
    gal_ind = [r for r in d["indicator"] if r["localitate"] == "Galați"]
    top_op = sorted(
        [r for r in gal_ind if (r["scor_oportunitate"] or 0) > 0], key=lambda r: (-r["scor_oportunitate"], r["cod_caen"])
    )[:10]
    randuri = [
        [
            i, r["cod_caen"], nume_div.get(r["cod_caen"], "—"), ro(r["nr_firme"], 0),
            ro(r["firme_la_1000_locuitori"], 2), ro(r["benchmark"], 2), ro(r["gap"], 2),
            pct(r["marja_mediana"]), ro(r["scor_oportunitate"], 2), r["incredere"],
            ro(r["firme_orase_comparatie"], 0),
        ]
        for i, r in enumerate(top_op, 1)
    ]
    index["09_top_oportunitati_galati"] = tabel(
        dir_tabele / "09_top_oportunitati_galati.md",
        "Tabelul 9. Galați 2025: top 10 diviziuni CAEN după scorul de oportunitate (provizoriu, fără forța de muncă)",
        ["Loc", "Cod", "Diviziune CAEN", "Firme în Galați", "Firme / 1.000 loc.", "Benchmark", "Gap",
         "Marjă mediană (România)", "Scor", "Încredere", "Firme în orașele de comparație"],
        randuri,
        ["---:", "---", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---", "---:"],
    )

    randuri = [
        [
            r["cod_caen"], nume_div.get(r["cod_caen"], "—"),
            *[str(r[k]) if r[k] is not None else "—" for k in
              ("loc_baza", "loc_mediana", "loc_fara_cluj", "loc_orase_similare", "loc_gap_absolut")],
            str(r["variante_in_top10"]), r["stabil"],
        ]
        for r in d["stabilitate"]
    ]
    index["10_stabilitate_top_2025"] = tabel(
        dir_tabele / "10_stabilitate_top_2025.md",
        "Tabelul 10. Stabilitatea topului oportunităților, 2025: locul fiecărei diviziuni în cele 5 variante",
        ["Cod", "Diviziune CAEN", "Loc bază (medie)", "Loc mediană", "Loc fără Cluj", "Loc orașe similare",
         "Loc gap absolut", "Variante în top 10", "Stabil"],
        randuri,
        ["---", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---"],
    )

    coduri_fig = ["62", "70", "69", "73", "86", "68"]
    randuri = []
    for cod in coduri_fig:
        serie = {r["an"]: r for r in d["evolutie_gap"] if r["localitate"] == "Galați" and r["cod_caen"] == cod}
        assert sorted(serie) == [2020, 2021, 2022, 2023, 2024, 2025]
        assert all(serie[a]["comparabil"] == "da" for a in serie), cod
        randuri.append(
            [cod, nume_div.get(cod, "—")] + [pct(serie[a]["gap_relativ"]) for a in range(2020, 2026)]
            + ["nestabil (loc 16 la orașe similare)" if cod == "62" else "stabil"]
        )
    index["11_evolutie_gap_2020_2025"] = tabel(
        dir_tabele / "11_evolutie_gap_2020_2025.md",
        "Tabelul 11. Gap-ul relativ al Galațiului față de orașele benchmark, 2020–2025 (%)",
        ["Cod", "Diviziune CAEN", "2020", "2021", "2022", "2023", "2024", "2025", "Statut"],
        randuri,
        ["---", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---"],
    )

    # ---- E5: clasamentul orașelor (cap. 5) ----
    randuri = [
        [
            r["loc_final"], r["localitate"], ro(r["populatie"], 0), ro(r["nr_firme"], 0),
            ro(r["firme_la_1000_locuitori"], 2), ro(r["cifra_afaceri_pe_locuitor"], 0),
            ro(r["profit_net_pe_locuitor"], 0), pct(r["pondere_profitabile"]), pct(r["marja_mediana"]),
            ro(r["salariati_la_1000_locuitori"], 1), ro(r["diversitate_domenii"], 2), ro(r["rang_mediu"], 2),
        ]
        for r in sorted(d["clasament"], key=lambda r: r["loc_final"])
    ]
    index["12_clasament_orase_2025"] = tabel(
        dir_tabele / "12_clasament_orase_2025.md",
        "Tabelul 12. Clasamentul orașelor 2025 (Galați + 7 orașe benchmark), 7 criterii cu ponderi egale",
        ["Loc", "Oraș", "Populație", "Firme", "Firme / 1.000 loc.", "CA / locuitor (lei)",
         "Profit net / locuitor (lei)", "Firme profitabile", "Marjă mediană", "Salariați / 1.000 loc.",
         "Diversitate", "Rang mediu"],
        randuri,
        ["---:", "---", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"],
    )

    return index


# ----------------------------------------------------------------------------- cifre-cheie


def sha256(cale: Path):
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def cifre(d, out: Path):
    ev = {}
    for rand in d["evolutie"]:
        ev.setdefault(rand["nivel"], {})[rand["an"]] = rand
    for nivel in ("national", "judet_galati", "judet_galati_fara_liberty"):
        assert all(rand["nivel"] == nivel for rand in ev[nivel].values()), f"nivel amestecat: {nivel}"
        assert sorted(ev[nivel]) == [2020, 2021, 2022, 2023, 2024, 2025], f"ani lipsă: {nivel}"
    nat25, nat24, nat20 = ev["national"][2025], ev["national"][2024], ev["national"][2020]
    gal25, gal24, gal20 = ev["judet_galati"][2025], ev["judet_galati"][2024], ev["judet_galati"][2020]
    fara25, fara24, fara20 = ev["judet_galati_fara_liberty"][2025], ev["judet_galati_fara_liberty"][2024], ev["judet_galati_fara_liberty"][2020]

    nat_ag = [r for r in d["agregat"] if r["nivel"] == "national"]
    gal_ag = [r for r in d["agregat"] if r["nivel"] == "judet_galati"]
    tot_nat_ag = {
        "nr_firme": sum(r["nr_firme"] for r in nat_ag),
        "nr_firme_profitabile": sum(r["nr_firme_profitabile"] for r in nat_ag),
        "cifra_afaceri": sum(r["cifra_afaceri"] for r in nat_ag),
        "profit_net": sum(r["profit_net"] for r in nat_ag),
    }
    tot_gal_ag = {
        "nr_firme": sum(r["nr_firme"] for r in gal_ag),
        "nr_firme_profitabile": sum(r["nr_firme_profitabile"] for r in gal_ag),
        "cifra_afaceri": sum(r["cifra_afaceri"] for r in gal_ag),
        "profit_net": sum(r["profit_net"] for r in gal_ag),
    }
    top_nat10 = [r for r in d["top"] if r["clasament"] == "national" and r["loc"] <= 10]
    top_gal10 = [r for r in d["top"] if r["clasament"] == "judet_galati" and r["loc"] <= 10]
    nat_div_top = sorted(nat_ag, key=lambda r: -r["profit_net"])[:12]
    constructii_gal = [r for r in gal_ag if r["caen_diviziune"] in ("41", "42", "43")]
    fara_serie = [ev["judet_galati_fara_liberty"][an] for an in range(2020, 2026)]
    div_gal_top = sorted(gal_ag, key=lambda r: -r["profit_net"])[:10]
    div42 = next(r for r in gal_ag if r["caen_diviziune"] == "42")

    # E5: indicator_local, stabilitate, evoluția gap-ului, clasamentul orașelor
    gal_ind = [r for r in d["indicator"] if r["localitate"] == "Galați"]
    top_op = sorted(
        [r for r in gal_ind if (r["scor_oportunitate"] or 0) > 0], key=lambda r: (-r["scor_oportunitate"], r["cod_caen"])
    )[:10]
    incredere = {}
    for r in gal_ind:
        if r["in_clasament"] == "da":
            incredere[r["incredere"]] = incredere.get(r["incredere"], 0) + 1
    serie_gap = {}
    for cod in ("62", "70", "69", "73", "86", "68"):
        serie = sorted(
            [r for r in d["evolutie_gap"] if r["localitate"] == "Galați" and r["cod_caen"] == cod], key=lambda r: r["an"]
        )
        assert [r["an"] for r in serie] == [2020, 2021, 2022, 2023, 2024, 2025], cod
        serie_gap[cod] = [
            {"an": r["an"], "gap_relativ": r["gap_relativ"], "nr_firme": r["nr_firme"], "comparabil": r["comparabil"]}
            for r in serie
        ]
    gal_cl = next(r for r in d["clasament"] if r["localitate"] == "Galați")
    cluj_cl = next(r for r in d["clasament"] if r["localitate"] == "Cluj-Napoca")

    return {
        "meta": {
            "generat_de": "data-analysis/scripts/genereaza_grafice.py",
            "sursa_date": "data-analysis/date/output/",
            "versiune_livrabile": "v1",
            "nota": "Cifrele din raport se citesc din acest fișier; nu se rotunjesc aici, doar la afișare.",
            "sha256_surse": {
                nume: sha256(out / nume)
                for nume in (
                    "mf__evolutie__2020_2025__v1.csv",
                    "mf__evolutie_diviziuni__2020_2025__v1.csv",
                    "mf__agregat_diviziuni__2025__v1.csv",
                    "mf__top_profit__2025__v1.csv",
                    "mf__top_profit__2020_2024__v1.csv",
                    "indicator_local__2025__v1.csv",
                    "indicator_local__stabilitate__2025__v1.csv",
                    "indicator_local__evolutie__2020_2025__v1.csv",
                    "clasament_orase__2025__v1.csv",
                    "recensamant__populatie_municipii__2021__v1.csv",
                    "frontend__firme_judet_galati__2020_2025__v1.json",
                )
            },
        },
        "national": {
            "2020": nat20,
            "2024": nat24,
            "2025": nat25,
            "schimbare_2024_2025": {
                "cifra_afaceri_pct": (nat25["cifra_afaceri"] / nat24["cifra_afaceri"] - 1) * 100,
                "profit_net_pct": (nat25["profit_net"] / nat24["profit_net"] - 1) * 100,
                "nr_firme_pct": (nat25["nr_firme"] / nat24["nr_firme"] - 1) * 100,
            },
            "schimbare_2020_2025": {
                "cifra_afaceri_indice": nat25["cifra_afaceri"] / nat20["cifra_afaceri"] * 100,
                "profit_net_indice": nat25["profit_net"] / nat20["profit_net"] * 100,
            },
            "varf_profit_an": max(ev["national"], key=lambda an: ev["national"][an]["profit_net"]),
            "total_activ_2025": tot_nat_ag,
            "top10_firme_2025": top_nat10,
            "top10_pondere_in_profit_total": sum(r["profit_net"] for r in top_nat10) / nat25["profit_net"] * 100,
            "top12_diviziuni_2025": nat_div_top,
        },
        "galati": {
            "2020": gal20,
            "2024": gal24,
            "2025": gal25,
            "fara_liberty": {"2020": fara20, "2024": fara24, "2025": fara25},
            "schimbare_2020_2025": {
                "cifra_afaceri_indice": gal25["cifra_afaceri"] / gal20["cifra_afaceri"] * 100,
                "cifra_afaceri_indice_fara_liberty": fara25["cifra_afaceri"] / fara20["cifra_afaceri"] * 100,
                "profit_net_2024_2025_fara_liberty_pct": (fara25["profit_net"] / fara24["profit_net"] - 1) * 100,
            },
            "liberty_ca_2021_mld": (ev["judet_galati"][2021]["cifra_afaceri"] - ev["judet_galati_fara_liberty"][2021]["cifra_afaceri"]) / 1e9,
            "liberty_pondere_ca_2021": (ev["judet_galati"][2021]["cifra_afaceri"] - ev["judet_galati_fara_liberty"][2021]["cifra_afaceri"]) / ev["judet_galati"][2021]["cifra_afaceri"] * 100,
            "total_activ_2025": tot_gal_ag,
            "top10_firme_2025": top_gal10,
            "top10_pondere_in_profit_judet": sum(r["profit_net"] for r in top_gal10) / tot_gal_ag["profit_net"] * 100,
            "arcada_pondere_profit_judet": top_gal10[0]["profit_net"] / tot_gal_ag["profit_net"] * 100,
            "constructii_profit_mln": sum(r["profit_net"] for r in constructii_gal) / 1e6,
            "constructii_pondere_profit": sum(r["profit_net"] for r in constructii_gal) / tot_gal_ag["profit_net"] * 100,
            "constructii_profit_fara_arcada_mln": (sum(r["profit_net"] for r in constructii_gal) - top_gal10[0]["profit_net"]) / 1e6,
            "constructii_pondere_fara_arcada": (sum(r["profit_net"] for r in constructii_gal) - top_gal10[0]["profit_net"]) / tot_gal_ag["profit_net"] * 100,
            "diviziuni_top_ca_2025": sorted(gal_ag, key=lambda r: -r["cifra_afaceri"])[:10],
            "marja_mediana_top12_firme": sorted([r for r in gal_ag if r["esantion_mic"] == "nu"], key=lambda r: -r["nr_firme"])[:12],
            "serie_profit_fara_liberty": [
                {"an": r["an"], "profit_net": r["profit_net"], "marja_agregata": r["marja_agregata"], "nr_firme": r["nr_firme"]}
                for r in fara_serie
            ],
            "schimbare_profit_fara_liberty_2020_2025_pct": (fara25["profit_net"] / fara20["profit_net"] - 1) * 100,
            "top10_profit_mln": sum(r["profit_net"] for r in top_gal10) / 1e6,
            "top10_arcada_mln": top_gal10[0]["profit_net"] / 1e6,
            "top10_rest_mln": sum(r["profit_net"] for r in top_gal10[1:]) / 1e6,
            "diviziuni_top_profit_2025": div_gal_top,
            "divizia_42_profit_mln": div42["profit_net"] / 1e6,
            "divizia_42_arcada_parte_pct": top_gal10[0]["profit_net"] / div42["profit_net"] * 100,
            "divizia_42_pondere_profit_judet": div42["profit_net"] / tot_gal_ag["profit_net"] * 100,
        },
        "galati_vs_national_2025": {
            "activ": {
                "firme_pct": tot_gal_ag["nr_firme"] / tot_nat_ag["nr_firme"] * 100,
                "cifra_afaceri_pct": tot_gal_ag["cifra_afaceri"] / tot_nat_ag["cifra_afaceri"] * 100,
                "profit_net_pct": tot_gal_ag["profit_net"] / tot_nat_ag["profit_net"] * 100,
            },
            "evolutie": {
                "firme_pct": gal25["nr_firme"] / nat25["nr_firme"] * 100,
                "cifra_afaceri_pct": gal25["cifra_afaceri"] / nat25["cifra_afaceri"] * 100,
                "profit_net_pct": gal25["profit_net"] / nat25["profit_net"] * 100,
            },
        },
        "E5": {
            "oportunitati": {
                "prag_firme": 100,
                "diviziuni_galati": len(gal_ind),
                "in_clasament": sum(1 for r in gal_ind if r["in_clasament"] == "da"),
                "cu_scor_pozitiv": sum(1 for r in gal_ind if (r["scor_oportunitate"] or 0) > 0),
                "incredere": incredere,
                "top10": top_op,
                "stabile": [r["cod_caen"] for r in d["stabilitate"] if r["stabil"] == "da"],
                "stabilitate": d["stabilitate"],
                "serie_gap": serie_gap,
            },
            "clasament_orase": {
                "rows": sorted(d["clasament"], key=lambda r: r["loc_final"]),
                "galati": gal_cl,
                "cluj": cluj_cl,
                "populatie": {r["localitate"]: r["populatie"] for r in d["populatie"]},
                "diviziuni_nume": d["diviziuni_nume"],
            },
        },
    }


# ----------------------------------------------------------------------------- main


def main():
    if hasattr(sys.stdout, "reconfigure"):  # consola Windows poate fi cp1251: nu trebuie să crape la diacritice
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else RADACINA / "date" / "output"
    raport = Path(sys.argv[2]) if len(sys.argv) > 2 else RADACINA / "raport"
    grafice = raport / "grafice"
    grafice.mkdir(parents=True, exist_ok=True)

    d = incarca(out)

    fig01_evolutie_national(d, grafice)
    fig05_galati_vs_national(d, grafice)
    top_nat = sorted([r for r in d["top"] if r["clasament"] == "national"], key=lambda r: r["loc"])[:10]
    fig06_top10_galati(d, grafice)
    fig_top_firme(
        top_nat,
        grafice / "fig03_top10_firme_national_2025.png",
        "Top 10 firme din România după profit net, 2025",
        "Firme active · text: cifra de afaceri și marja netă · bară hașurată = marjă peste 100%",
        national=True,
    )
    fig02_diviziuni_national(d, grafice)
    fig09_marja_galati_vs_national(d, grafice)
    fig08_structura_galati(d, grafice)
    fig04_profit_galati(d, grafice)
    fig07_diviziuni_galati(d, grafice)
    fig10_oportunitati_galati(d, grafice)
    fig11_evolutie_gap(d, grafice)
    fig12_clasament_orase(d, grafice)

    index = tabele(d, raport / "tabele")
    (raport / "cifre-cheie.json").write_text(
        json.dumps(cifre(d, out), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    # Tabelele din raport se rescriu din fișierele tocmai generate; textul rămâne al omului.
    cale_raport = raport / "raport.md"
    if cale_raport.exists():
        text = cale_raport.read_text(encoding="utf-8")
        for nume in index:
            bloc = (raport / "tabele" / f"{nume}.md").read_text(encoding="utf-8").strip()
            text, n = re.subn(
                rf"<!-- tabel:{nume} -->\n.*?<!-- /tabel -->",
                lambda _m, nume=nume, bloc=bloc: f"<!-- tabel:{nume} -->\n{bloc}\n<!-- /tabel -->",
                text,
                count=1,
                flags=re.S,
            )
            if n != 1:
                print(f"ATENȚIE: marcajul <!-- tabel:{nume} --> apare de {n} ori în raport.md")
        cale_raport.write_text(text, encoding="utf-8", newline="\n")
    (grafice / "index-figuri.md").write_text(
        "\n".join(
            [
                "# Indexul figurilor din raport",
                "",
                "Generat de `scripts/genereaza_grafice.py` din fișierele din `date/output/`. Nu se editează manual. Sursa datelor: Ministerul Finanțelor (data.gov.ro).",
                "",
                "| Nr. | Fișier | Ce arată | Sursa |",
                "|---|---|---|---|",
                "| 1 | `fig01_evolutie_national_2020_2025.png` | România 2020–2025: cifra de afaceri, profit net, marjă agregată vs mediană | `mf__evolutie__2020_2025__v1.csv` |",
                "| 2 | `fig02_top_diviziuni_profit_national_2025.png` | România 2025: top 12 diviziuni CAEN după profit net total | `mf__agregat_diviziuni__2025__v1.csv` |",
                "| 3 | `fig03_top10_firme_national_2025.png` | România 2025: top 10 firme după profit net | `mf__top_profit__2025__v1.csv` |",
                "| 4 | `fig04_profit_galati_2020_2025.png` | Județul Galați 2020–2025: profitul net, fără Liberty (mld. lei) | `mf__evolutie__2020_2025__v1.csv` |",
                "| 5 | `fig05_galati_vs_national_2020_2025.png` | Galați vs România: indice CA 2020=100 și marja agregată, cu/fără Liberty | `mf__evolutie__2020_2025__v1.csv` |",
                "| 6 | `fig06_top10_firme_galati_2025.png` | Județul Galați 2025: top 10 firme după profit net — toate cele 10 + zoom pe locurile 2–10 (fără ARCADA) | `mf__top_profit__2025__v1.csv` |",
                "| 7 | `fig07_diviziuni_profit_galati_2025.png` | Județul Galați 2025: top 10 diviziuni CAEN după profit net total (la 42, din care ARCADA) | `mf__agregat_diviziuni__2025__v1.csv` |",
                "| 8 | `fig08_structura_galati_2025.png` | Județul Galați: ponderea în firme vs ponderea în cifra de afaceri, top 10 diviziuni | `mf__agregat_diviziuni__2025__v1.csv` |",
                "| 9 | `fig09_marja_mediana_galati_vs_national_2025.png` | Marja mediană pe diviziune: Galați vs România (top 12 după număr de firme) | `mf__agregat_diviziuni__2025__v1.csv` |",
                "| 10 | `fig10_oportunitati_galati_2025.png` | Galați 2025: top 10 diviziuni CAEN după scorul de oportunitate (E5) | `indicator_local__2025__v1.csv` |",
                "| 11 | `fig11_evolutie_gap_galati_2020_2025.png` | Galați 2020–2025: gap-ul relativ față de orașele benchmark, 5 diviziuni stabile + 62 (IT) | `indicator_local__evolutie__2020_2025__v1.csv` |",
                "| 12 | `fig12_clasament_orase_2025.png` | Clasamentul celor 8 orașe pe 7 criterii, 2025 | `clasament_orase__2025__v1.csv` |",
                "",
                "## Tabele",
                "",
                "| Fișier | Conținut |",
                "|---|---|",
                *[f"| `tabele/{nume}.md` | {info['titlu']} |" for nume, info in index.items()],
                "",
            ]
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Grafice: {len(list(grafice.glob('*.png')))} în {grafice}")
    print(f"Tabele: {len(index)} în {raport / 'tabele'}")
    print(f"Cifre-cheie: {raport / 'cifre-cheie.json'}")


if __name__ == "__main__":
    main()
