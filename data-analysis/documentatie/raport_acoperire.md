# Raport de acoperire — bilanțuri 2025

Descărcat: 02.12.2026 · Surse: vezi [`surse.md`](surse.md), secțiunile 1 și 2.
Acoperă doar anul 2025; anii anteriori nu au fost descărcați.

## Pe scurt

Avem 918.395 de firme și bănci. La 98,9% știm numele și județul.
CUI-urile sunt corecte și fără repetări. Problema principală: localitățile sunt scrise în mai multe feluri.

## 1. Câte avem

| Fișier | Rânduri | Fără nume și județ | Cifră de afaceri > 0 |
|---|---:|---:|---:|
| `web_uu` (majoritatea firmelor) | 844.207 | 9.266 | 635.419 |
| `web_bl_bs_sl` (mari și mijlocii) | 74.025 | 993 | 63.312 |
| `web_ir` (IFRS) | 102 | 0 | 96 |
| `web_instit_de_credit` (bănci) | 61 | 0 | 61 |
| **Total** | **918.395** | **10.259** | **698.888** |

## 2. Ce am verificat

| Verificare | Rezultat |
|---|---|
| CUI repetat | 0 |
| CUI cu cifra de control greșită | 0 |
| CAEN lipsă | 0 (zeroul din față lipsește în sursă: `610` = `0610`) |
| Fără nume și județ | 10.259 (1,1%) |
| Județ greșit (`1.Eroare`) | 19 |
| Cifră de afaceri necompletată | 188.322 (20,5%) |
| Cifră de afaceri = 0 | 30.782 (3,4%) |
| Cifră de afaceri negativă | 403 |
| Număr de salariați necompletat | 338.618 (36,9%) |
| Sume | în lei (verificat pe firme cunoscute) |

„Necompletat” rămâne `null`; nu se transformă în 0.
Băncile nu raportează numărul de salariați în acest fișier.

## 3. Galați

| Indicator | Valoare |
|---|---:|
| Firme în județ | 17.911 |
| Cu cifră de afaceri > 0 | 13.826 |
| Fără număr de salariați | 6.271 |
| Firme în municipiu | 10.993 |

Municipiul apare scris în 4 feluri: `Galaţi` (10.097), `Galati` (341), `GALAŢI` (311), `GALATI` (244).
Înainte de curățare, căutarea după `Galaţi` pierdea 896 de firme. După curățare, toate cele 10.993 apar ca `Galați`.

## 4. Limite

- Liberty Galați (CUI 1639739) nu are bilanț pe 2025 în set.
- PFA-urile, întreprinderile individuale și instituțiile publice nu apar.
- Firmele sunt numărate la sediul social: lanțurile naționale apar în alt oraș.
- Codurile CAEN Rev.2 și Rev.3 sunt amestecate: comparăm doar pe primele 2 cifre.

## 5. Curățare făcută (02.12.2026)

Script: [`curatare_firme_2025.awk`](../scripts/curatare_firme_2025.awk). Fișierele lui T nu se modifică.
Rezultat: `date/staging/mf__firme_curate__2025__v1_parte1..4.csv` (nu se urcă în git). Băncile nu sunt incluse.

| Ce | Rezultat |
|---|---:|
| Firme | 918.334 (niciuna pierdută) |
| Denumiri corectate | 26.583 |
| Județe rescrise | 908.075 |
| Localități rescrise | 507.263 |
| Scrieri diferite de localități | 18.932 → 11.796 |
| `1.Eroare` la județ, lăsat gol | 19 |
| `profit_net` gol (lipsesc și profitul, și pierderea) | 1.057 |
| CUI sau CAEN invalid | 0 |

Vânzările, profitul, salariații, CAEN și starea sunt identice cu fișierele lui T.
Cele 30 de firme din exemplul pentru backend apar toate.

## 6. Rămas de făcut

- [ ] Localitățile comparate cu nomenclatorul SIRUTA (INS)
- [ ] `caen_versiune` și maparea CAEN Rev.2 → Rev.3
- [ ] Curățarea băncilor (61)
- [ ] Acoperire pe 2023 și 2024
- [ ] De stabilit cu backend: valorile pentru `stare`
