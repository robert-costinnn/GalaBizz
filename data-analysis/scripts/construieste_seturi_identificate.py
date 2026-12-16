"""E1: seturile derivate 2020–2024 (bilanț + nume, județ, localitate, stare), în același format ca setul 2025 v1.

Intrări : date/raw/<an>/web_*<an>.txt                             bilanțurile MF (firme și bănci)
          <identificare>/date_identificare_platitori_2026_*.txt   fișierele MF de identificare (nu sunt în git)
Ieșiri  : date/staging/mf__firme_identificate__<an>__v1_parte<n>.csv   câte 230.000 de rânduri pe fișier
          date/staging/mf__banci_identificate__<an>__v1.csv            i1..i21 (2020–2022), i1..i22 (2023), i1..i23 (2024)

Rulare (din data-analysis/):
    python -I scripts/construieste_seturi_identificate.py date/raw <folder_identificare> date/staging

Setul 2025 v1 (făcut cu build_firme_identificate_2025.awk) nu se rescrie. Scriptul îl reconstruiește în memorie și îl
compară rând cu rând cu fișierele existente; dacă diferă altfel decât la persoanele fizice, se oprește înainte să scrie.

Reguli:
  - valorile din bilanț rămân exact ca în sursă, inclusiv cele imposibile (listate de construieste_serie_2020_2025.py);
  - denumirea și localitatea sunt ca în sursă, cu sedilă; curățarea e etapa E2;
  - CAEN e completat la 4 cifre; lipsă = câmp gol, niciodată 0;
  - numele, județul, localitatea și starea sunt din 2026, nu din anul bilanțului. Firmele închise între timp pot
    să nu apară în identificare: rămân în set, cu aceste câmpuri goale;
  - cei câțiva plătitori marcați PF în identificare rămân în set fără nume, județ și localitate (date personale).

Doar bibliotecă standard (fără pandas).
"""
import csv
import sys
from pathlib import Path

ANI = range(2020, 2026)
RANDURI_PE_PARTE = 230_000
COLOANE = ("active_imobilizate active_circulante stocuri creante casa_si_banci cheltuieli_in_avans datorii "
           "venituri_in_avans provizioane capitaluri_total capital_subscris_varsat patrimoniul_regiei "
           "cifra_afaceri_neta venituri_totale cheltuieli_totale profit_brut pierdere_bruta profit_net "
           "pierdere_neta nr_mediu_salariati").split()
IDENTITATE = ["denumire", "judet", "localitate", "stare"]


def citeste(cale):
    with open(cale, newline="", encoding="ascii") as f:
        cititor = csv.reader(f)
        antet = next(cititor)
        for r in cititor:
            if len(r) != len(antet):
                sys.exit(f"{cale}: rând cu {len(r)} câmpuri în loc de {len(antet)}, CUI {r[0]}")
            yield r


def fisier_banci(raw, an):
    gasite = list((raw / str(an)).glob("web_inst*.txt"))
    if len(gasite) != 1:
        sys.exit(f"Aștept un singur fișier de bănci pe {an}, am găsit {len(gasite)}")
    return gasite[0]


def citeste_firme(raw, an):
    for sursa in ("uu", "bl_bs_sl", "ir"):
        for r in citeste(raw / str(an) / f"web_{sursa}_an{an}.txt"):
            yield sursa, r


def citeste_identificare(folder, cui_uri):
    fisiere = sorted(folder.glob("date_identificare_platitori_2026_*.txt"))
    if len(fisiere) != 2:
        sys.exit(f"Aștept 2 fișiere de identificare în {folder}, am găsit {len(fisiere)}")
    identitate, persoane_fizice = {}, set()
    for cale in fisiere:
        with open(cale, encoding="utf-8-sig") as f:
            next(f)
            for linie in f:
                c = linie.rstrip("\r\n").split("^")  # fără ghilimele: unele denumiri au ghilimea neînchisă
                if len(c) >= 23 and c[0] in cui_uri and (c[0] not in identitate or c[21] == "INREGISTRAT"):
                    identitate[c[0]] = [c[i].strip(" ") for i in (1, 22, 5, 21)]
                    if c[4] == "PF":
                        persoane_fizice.add(c[0])
    return identitate, persoane_fizice


def firme(raw, an, identitate):
    for sursa, r in citeste_firme(raw, an):
        yield [sursa, r[0], *identitate.get(r[0], [""] * 4), r[1].zfill(4), *r[2:]]


def verifica_2025(raw, staging, identitate, persoane_fizice):
    def existente():
        for cale in sorted(staging.glob("mf__firme_identificate__2025__v1_parte*.csv")):
            with open(cale, newline="", encoding="utf-8") as f:
                cititor = csv.reader(f)
                next(cititor)
                yield from cititor
    vechi = list(existente())
    noi = list(firme(raw, 2025, identitate))
    diferite = [a[1] for a, b in zip(vechi, noi) if a != b]
    if len(vechi) != len(noi) or not set(diferite) <= persoane_fizice:
        sys.exit(f"Setul 2025 nu se reproduce: {len(vechi)} / {len(noi)} rânduri, {len(diferite)} diferite")
    print(f"2025 v1 reprodus: {len(noi)} de rânduri, {len(diferite)} diferite")


def scrie(cale, antet, randuri):
    with open(cale, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(antet)
        w.writerows(randuri)


def main():
    raw, folder_id, staging = (Path(a) for a in sys.argv[1:4])
    cui_uri = {r[0] for an in ANI for _, r in citeste_firme(raw, an)}
    cui_uri |= {r[0] for an in ANI for r in citeste(fisier_banci(raw, an))}
    identitate, persoane_fizice = citeste_identificare(folder_id, cui_uri)
    verifica_2025(raw, staging, identitate, persoane_fizice)
    for cui in persoane_fizice:
        identitate[cui] = [""] * 3 + identitate[cui][3:]

    antet = ["sursa_bilant", "cui", *IDENTITATE, "caen", *COLOANE]
    for an in range(2020, 2025):
        randuri = list(firme(raw, an, identitate))
        parti = range(0, len(randuri), RANDURI_PE_PARTE)
        for n, start in enumerate(parti, 1):
            scrie(staging / f"mf__firme_identificate__{an}__v1_parte{n}.csv", antet,
                  randuri[start:start + RANDURI_PE_PARTE])
        banci = [[r[0], *identitate.get(r[0], [""] * 4), r[1].zfill(4), *r[2:]] for r in citeste(fisier_banci(raw, an))]
        scrie(staging / f"mf__banci_identificate__{an}__v1.csv",
              ["cui", *IDENTITATE, "caen", *(f"i{i}" for i in range(1, len(banci[0]) - 5))], banci)
        fara = sum(r[2] == "" for r in randuri)
        print(f"{an}: {len(randuri)} firme în {len(parti)} fișiere, {fara} fără nume ({fara / len(randuri):.1%}); "
              f"{len(banci)} bănci, {sum(r[1] == '' for r in banci)} fără nume")


if __name__ == "__main__":
    main()
