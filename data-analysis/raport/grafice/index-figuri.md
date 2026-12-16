# Indexul figurilor din raport

Generat de `scripts/genereaza_grafice.py` din fișierele din `date/output/`. Nu se editează manual. Sursa datelor: Ministerul Finanțelor (data.gov.ro).

| Nr. | Fișier | Ce arată | Sursa |
|---|---|---|---|
| 1 | `fig01_evolutie_national_2020_2025.png` | România 2020–2025: cifra de afaceri, profit net, marjă agregată vs mediană | `mf__evolutie__2020_2025__v1.csv` |
| 2 | `fig02_top_diviziuni_profit_national_2025.png` | România 2025: top 12 diviziuni CAEN după profit net total | `mf__agregat_diviziuni__2025__v1.csv` |
| 3 | `fig03_top10_firme_national_2025.png` | România 2025: top 10 firme după profit net | `mf__top_profit__2025__v1.csv` |
| 4 | `fig04_profit_galati_2020_2025.png` | Județul Galați 2020–2025: profitul net, fără Liberty (mld. lei) | `mf__evolutie__2020_2025__v1.csv` |
| 5 | `fig05_galati_vs_national_2020_2025.png` | Galați vs România: indice CA 2020=100 și marja agregată, cu/fără Liberty | `mf__evolutie__2020_2025__v1.csv` |
| 6 | `fig06_top10_firme_galati_2025.png` | Județul Galați 2025: top 10 firme după profit net — toate cele 10 + zoom pe locurile 2–10 (fără ARCADA) | `mf__top_profit__2025__v1.csv` |
| 7 | `fig07_diviziuni_profit_galati_2025.png` | Județul Galați 2025: top 10 diviziuni CAEN după profit net total (la 42, din care ARCADA) | `mf__agregat_diviziuni__2025__v1.csv` |
| 8 | `fig08_structura_galati_2025.png` | Județul Galați: ponderea în firme vs ponderea în cifra de afaceri, top 10 diviziuni | `mf__agregat_diviziuni__2025__v1.csv` |
| 9 | `fig09_marja_mediana_galati_vs_national_2025.png` | Marja mediană pe diviziune: Galați vs România (top 12 după număr de firme) | `mf__agregat_diviziuni__2025__v1.csv` |
| 10 | `fig10_oportunitati_galati_2025.png` | Galați 2025: top 10 diviziuni CAEN după scorul de oportunitate (E5) | `indicator_local__2025__v1.csv` |
| 11 | `fig11_evolutie_gap_galati_2020_2025.png` | Galați 2020–2025: gap-ul relativ față de orașele benchmark, 5 diviziuni stabile + 62 (IT) | `indicator_local__evolutie__2020_2025__v1.csv` |
| 12 | `fig12_clasament_orase_2025.png` | Clasamentul celor 8 orașe pe 7 criterii, 2025 | `clasament_orase__2025__v1.csv` |

## Tabele

| Fișier | Conținut |
|---|---|
| `tabele/01_evolutie_national.md` | Tabelul 1. România, 2020–2025: firme, cifră de afaceri, profit net și marjă |
| `tabele/02_evolutie_galati.md` | Tabelul 2. Județul Galați, 2020–2025, cu și fără Liberty (CUI 1639739) |
| `tabele/03_top10_galati.md` | Tabelul 3. Top 10 firme din județul Galați după profit net, 2025 |
| `tabele/04_top10_national.md` | Tabelul 4. Top 10 firme din România după profit net, 2025 |
| `tabele/05_top_diviziuni_national.md` | Tabelul 5. România 2025: top 12 diviziuni CAEN după profit net total |
| `tabele/06_structura_galati.md` | Tabelul 6. Județul Galați 2025: primele 10 diviziuni CAEN după cifra de afaceri |
| `tabele/07_marja_mediana_galati_vs_national.md` | Tabelul 7. Marja netă mediană, 2025: Galați vs România, cele mai mari 12 diviziuni din Galați |
| `tabele/08_galati_vs_national_2025.md` | Tabelul 8. Galați vs România, 2025 (firme active cu CA > 0 și rezultat net) |
| `tabele/09_top_oportunitati_galati.md` | Tabelul 9. Galați 2025: top 10 diviziuni CAEN după scorul de oportunitate (provizoriu, fără forța de muncă) |
| `tabele/10_stabilitate_top_2025.md` | Tabelul 10. Stabilitatea topului oportunităților, 2025: locul fiecărei diviziuni în cele 5 variante |
| `tabele/11_evolutie_gap_2020_2025.md` | Tabelul 11. Gap-ul relativ al Galațiului față de orașele benchmark, 2020–2025 (%) |
| `tabele/12_clasament_orase_2025.md` | Tabelul 12. Clasamentul orașelor 2025 (Galați + 7 orașe benchmark), 7 criterii cu ponderi egale |

