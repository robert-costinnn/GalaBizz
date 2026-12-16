**Către:** echipa QA · **De la:** R (Data Analysis — raportare, E6) · **Data:** 16.12.2026

Salut! Vă rog să verificați manual **5 firme din topul județului Galați (2025)** pe sursa primară a Ministerului
Finanțelor (data.gov.ro / site-ul MF, bilanțurile 2025 — fișierul `web_bl_bs_sl_an2025.txt`; coloanele `I13` = cifra de
afaceri, `I18` = profit net, `I19` = pierdere netă, `I20` = salariați). Toate cele 5 sunt pe profit și pe clasa
`bl_bs_sl`.

| Firmă | CUI | Cifra de afaceri (lei) | Profit net (lei) | Angajați |
|---|---:|---:|---:|---:|
| ARCADA COMPANY SA | 5437520 | 1.666.252.241 | 516.350.371 | 976 |
| NEXT ENERGY PARTNERS SRL | 29156777 | 436.436.002 | 53.375.343 | 14 |
| ARABESQUE SRL | 5340801 | 2.540.223.041 | 40.467.810 | 2.177 |
| SANTIERUL NAVAL DAMEN GALATI SA | 1651643 | 422.018.925 | 40.463.930 | 1.346 |
| CHORUS RESEARCH ENGINEERING DISTRIBUTION S.R.L. | 13808750 | 841.625.759 | 37.401.954 | 411 |

Ce e de confirmat: cifra de afaceri, profitul net (`I18 − I19`) și numărul de salariați coincid cu valorile noastre.
Exemplu de calcul: la ARCADA, marja netă 30,99% = 516.350.371 / 1.666.252.241.

Raportul v0.3 și dicționarul de date (cu checklist-ul de verificare și `cifre-cheie.json`, care are SHA-256 pentru
fiecare fișier sursă) sunt în `data-analysis/raport/raport.md` și `data-analysis/documentatie/dictionar-date.md`.

Notă: au mai sosit între timp fișierele E5 pentru orașe (`indicator_local__2025__v1.csv`, `clasament_orase__2025__v1.csv`
etc.); verificați-le după checklist-ul extins din dicționar §8, dar ele nu fac parte din cele 5 firme de mai sus.
Dacă ceva nu se potrivește, trimiteți-ne CUI-ul și câmpul și verificăm în sursă. Mulțumim!
