# Grafice propuse pentru GalaBizz, doar cu date gratuite

> Propus de: **Dediu George Cosmin** (marketing) · Pentru: echipele `frontend` și `backend` · Status: 🟡 propunere, de confirmat cu backend

Lista pornește de la graficele pe care le au platformele concurente (termene.ro, risco.ro) și păstrează doar ce putem face **fără să plătim date**. La final sunt câteva propuneri noi, care pun accent pe ce ne diferențiază: imaginea de ansamblu a economiei din Galați.

**Legendă:** ✅ se poate face complet · 🟡 parțial · ❌ nu îl includem

---

## 1. Sursele gratuite

| # | Sursă | Ce conține | Folosită la |
|---|---|---|---|
| S1 | **data.gov.ro**, situațiile financiare anuale (Ministerul Finanțelor) | Pe fiecare firmă și an: CUI, CAEN, cifra de afaceri, venituri, cheltuieli, profit sau pierdere, angajați, active imobilizate, active circulante, stocuri, creanțe, casa, capitaluri proprii, datorii | aproape toate graficele |
| S2 | **data.gov.ro**, firmele înregistrate la ONRC | Denumire, CUI, data înmatriculării, adresa sediului, starea firmei (funcțiune, dizolvare, insolvență, radiere), CAEN | risc, firme noi/închise, localități, cronologie |
| S3 | **API-ul public ANAF** (căutare după CUI, gratuit) | Înregistrare în scopuri de TVA, inactivitate fiscală, data radierii, adresa | risc, cronologie, verificări |
| S4 | **INS, tempo-online** | Populația pe județe și localități, salarii, șomaj | „Ce lipsește din Galați”, context |
| S5 | **SEAP / e-licitatie.ro**, date deschise | Contracte de achiziții publice: câștigător, autoritate, valoare, dată | contracte publice |

> ⚠️ **De verificat de backend (Dan Elena) înainte de a promite graficele:**
> - dacă în S1 datoriile sunt doar total sau sunt împărțite pe termen scurt și lung (contează pentru lichiditate);
> - ce stări ale firmei apar exact în S2 și dacă insolvența e marcată separat;
> - formatul și actualizarea fiecărui set de date.

---

## 2. Din lista inițială: ce putem face

| Grafic | Ce arată | Tip de grafic | Date | Status |
|---|---|---|---|---|
| **Evoluția companiei** | Cifra de afaceri, profitul și angajații pe ani | Linii pe 5–10 ani | S1 | ✅ |
| **Bilanț** | Active, datorii și capitaluri proprii pe ani | Bare stivuite | S1 | ✅ |
| **Indicatori financiari** | Lichiditate, solvabilitate, rentabilitate | Valori cu evoluție pe ani | S1, calculat | ✅ (lichiditatea poate fi aproximativă) |
| **Indicatori cheie** | 4–6 cifre pe un rând, plus un scor GalaBizz | Casete compacte | S1 + S3 | ✅ dacă formula scorului e publică |
| **Comparație sectorială** | Poziția firmei față de celelalte din același CAEN | Puncte sau bare cu media domeniului | S1 | ✅ |
| **Risc companie** | Starea firmei și inactivitatea fiscală | Etichete de avertizare | S2 + S3 | 🟡 fără popriri și datorii la stat |
| **Cronologie evenimente** | Înființare, înregistrare TVA, inactivare, schimbare de stare | Linie a timpului | S2 + S3 | 🟡 doar datele cheie, nu istoricul complet |
| **Graf de relații** | Asociați, administratori, firme conexe | Rețea | ONRC, cu plată | ❌ date cu plată și date personale (GDPR) |
| **Evaluare business** | Valoarea orientativă a firmei | O cifră sau un interval | model propriu | ❌ ar fi o estimare, nu un fapt cu sursă |

### Formulele indicatorilor (din S1)

| Indicator | Formulă | Cum se citește |
|---|---|---|
| Lichiditate curentă | `active_circulante / datorii_termen_scurt` | peste 1: își acoperă datoriile imediate. Dacă avem doar total datorii, se notează „aproximativ”. |
| Solvabilitate | `capitaluri_proprii / total_active` | cu cât e mai mare, cu atât depinde mai puțin de datorii |
| Marja de profit | `profit_net / cifra_afaceri` | cât rămâne profit din fiecare leu vândut |
| ROE | `profit_net / capitaluri_proprii` | cât câștigă asociații la banii puși în firmă |
| ROA | `profit_net / total_active` | cât de bine își folosește firma activele |
| Productivitate | `cifra_afaceri / angajati` | vânzări pe angajat |

Condiții: fiecare formulă se calculează doar dacă numitorul e mai mare decât 0. Altfel se afișează „nu se poate calcula”, nu zero. Este aceeași regulă ca la KPI-urile de marketing.

### Scorul GalaBizz (propunere)

Un scor simplu de 0–100, cu formula publicată pe site, ca oricine să vadă cum se calculează. De exemplu: profitabil în ultimii 3 ani, capitaluri proprii pozitive, cifra de afaceri în creștere, firmă activă fiscal. Formula exactă se stabilește cu echipa `data-analysis`.

---

## 3. Propuneri noi

| Grafic | Ce arată | Tip de grafic | Date | De ce e util |
|---|---|---|---|---|
| **Ce lipsește din Galați** ⭐ | Numărul de firme la 1.000 de locuitori, pe domenii, față de media națională | Bare divergente (sub / peste medie) | S1 + S4 | Răspunde direct la întrebarea proiectului. Niciun concurent nu îl are. |
| **Firme noi vs. închise** | Înființări și radieri pe lună, pe domenii | Bare pe două culori | S2 | Arată dinamica, nu doar situația de acum |
| **Harta domeniilor** | Cifra de afaceri a județului împărțită pe domenii CAEN | Treemap | S1 | Imaginea economiei într-un singur grafic |
| **Mărimea firmelor** | Micro, mici, mijlocii, mari, după numărul de angajați | Bare orizontale | S1 | Context pentru antreprenori |
| **Concentrarea pe domeniu** | Ce parte din cifra de afaceri fac primele 10 firme | Bară de progres pe fiecare domeniu | S1 | Arată unde e loc pentru firme noi și unde domină câțiva jucători |
| **Productivitate pe domenii** | Cifra de afaceri pe angajat | Bare orizontale | S1 | Comparație între domenii |
| **Galați vs. alte județe** | Indicatori cheie față de Brăila, Constanța, Iași și media națională | Linii | S1 | Interesant pentru investitori și autorități |
| **Firme pe localități** | Galați, Tecuci, Târgu Bujor, comune | Bule sau bare | S2 | Arată economia din afara municipiului |
| **Contracte publice câștigate** | Firmele din Galați care câștigă licitații, după valoare | Bare orizontale | S5 | Date publice puțin folosite de concurenți |

---

## 4. Prioritate propusă

| Prioritate | Grafice | Motiv |
|---|---|---|
| **1. MVP** | Evoluția companiei, Comparație sectorială, Ce lipsește din Galați, Harta domeniilor | Folosesc doar S1 + S4, pe care backend-ul le importă oricum, și arată poziționarea noastră |
| **2.** | Bilanț, Indicatori financiari, Indicatori cheie, Mărimea firmelor, Concentrarea, Productivitate | Tot din S1, doar calcule în plus |
| **3.** | Firme noi vs. închise, Firme pe localități, Risc companie, Cronologie | Au nevoie de importul S2 (ONRC) și de apeluri la API-ul ANAF |
| **4.** | Galați vs. alte județe, Contracte publice | Au nevoie de date din toată țara (S1 complet) sau de un import nou (S5) |

---

## 5. Unde folosim graficele în marketing

- **Newsletter** (`newsletter/`): „Domeniul săptămânii” folosește harta domeniilor sau concentrarea. „Firma săptămânii” folosește evoluția și comparația sectorială.
- **Social media**: „Ce lipsește din Galați” e cel mai bun subiect pentru postări și campania de lansare.
- **Analiza concurenței**: secțiunea 2 poate intra în tabelul comparativ de funcționalități, cu concurenții puternici pe profilul unei firme și GalaBizz puternic pe imaginea orașului.

---

## 6. Prognoză: ce domenii vor merge mai bine

Scopul: o estimare argumentată a domeniilor din Galați cu cel mai mare potențial în 2026–2027. Prognoza combină **calculul pe datele firmelor** (S1, S2, S4) cu **factorii externi** care pot schimba tendința. Este o estimare, nu o certitudine, și se prezintă ca atare.

### 6.1. Ce calculăm pentru fiecare domeniu CAEN

Date: bilanțurile 2019–2025 (S1), firmele noi și radiate (S2), populația (S4).

| Pas | Ce calculăm | Formula în Excel |
|---|---|---|
| 1. Creșterea medie anuală (CAGR) | Cât a crescut domeniul pe an, în medie | `=(CA_2025/CA_2021)^(1/4)-1` |
| 2. Tendința | Prelungirea liniei pe 2026–2027 | `=FORECAST.LINEAR(2026; CA_2021:CA_2025; 2021:2025)` |
| 3. Momentum | Ultimul an față de media anilor anteriori: accelerează sau încetinește? | `=CA_2025/AVERAGE(CA_2021:CA_2024)-1` |
| 4. Marja și evoluția ei | Domeniul devine mai profitabil sau mai puțin? | `=profit_net/cifra_afaceri`, pe fiecare an |
| 5. Dinamica firmelor | Firme noi minus firme închise | din S2, pe ultimii 2 ani |
| 6. Spațiul liber | Densitatea firmelor față de media națională | din graficul „Ce lipsește din Galați” |

Condiții: un domeniu intră în prognoză doar dacă are date pentru cel puțin 4 ani și cel puțin 10 firme. Altfel se notează „date insuficiente”.

### 6.2. Scorul de potențial (0–100)

Fiecare componentă se transformă într-o notă de la 0 la 100, comparând domeniile între ele. De exemplu, domeniul cu cel mai mare CAGR primește 100, iar cel cu cel mai mic primește 0. Apoi se face media ponderată.

| Componentă | Pondere propusă |
|---|---|
| Creștere (CAGR + tendință + momentum) | 30% |
| Marja și evoluția ei | 20% |
| Firme noi vs. închise | 15% |
| Spațiu liber pe piață | 15% |
| Factori externi (6.4) | 20% |

Ponderile sunt o propunere. Se stabilesc împreună cu echipa `data-analysis` și se publică odată cu scorul.

### 6.3. Verificarea modelului (backtest)

1. Rulăm modelul doar pe datele 2019–2022.
2. Comparăm ce a prezis pentru 2023–2024 cu ce s-a întâmplat de fapt.
3. Notăm la câte domenii a nimerit direcția (crește / scade).

Dacă modelul nimerește direcția la majoritatea domeniilor, îl putem prezenta. Rezultatul backtest-ului se publică lângă prognoză.

### 6.4. Factori externi: ipoteze de pornire

⚠️ **Ipoteze, nu concluzii.** Tabelul pornește de la contextul economic general al României și trebuie verificat cu cifrele din bilanțuri și cu știrile recente înainte de a fi folosit.

| Domeniu | Direcția probabilă | De ce |
|---|---|---|
| Construcții navale și apărare | ⬆️ | Cheltuielile de apărare ale României și ale UE cresc; Galațiul are șantier naval |
| Transport, logistică, port | ⬆️ (risc: contextul din Ucraina) | Coridorul Dunării pentru exporturile ucrainene; o eventuală reconstrucție a Ucrainei ar favoriza Galațiul |
| Energie regenerabilă, instalații | ⬆️ | Fonduri europene pentru tranziția energetică, panouri fotovoltaice |
| Sănătate privată, îngrijire vârstnici | ⬆️ | Populația îmbătrânește |
| IT | ➡️ | Creștere mai lentă după eliminarea scutirii de impozit pentru programatori |
| Construcții civile | ⬇️ risc de încetinire | Termenul PNRR expiră în 2026; reduceri de buget |
| Comerț cu amănuntul, HoReCa | ⬇️ presiune | TVA mai mare și austeritate, deci consum mai slab |
| Metalurgie | ⚠️ incert | Problemele financiare ale combinatului decid direcția domeniului |
| Agricultură | ↕️ volatil | Depinde de vreme și de prețurile internaționale |

Nota pentru componenta „factori externi”: ⬆️ = 100, ➡️ sau ↕️ = 50, ⬇️ = 0, ⚠️ = 25. Fiecare notă are scrisă sursa (știre, raport, document oficial), după regula „nicio cifră fără sursă”.

### 6.5. Cum prezentăm prognoza

- **Interval, nu o singură cifră**, de exemplu „între +3% și +8% pe an”.
- **Grafic „Prognoză pe domenii”:** linie continuă pentru istoric, linie punctată pentru 2026–2027 și zona de incertitudine colorată.
- **Clasament „Top domenii cu potențial”** după scor, cu cele 2–3 argumente principale pentru fiecare.
- **Disclaimer obligatoriu:** „Estimare pe baza datelor publice și a tendințelor din ultimii ani. Nu reprezintă recomandare de investiții.”
- **În newsletter:** rubrică lunară, „Domeniul cu cel mai mare potențial”.

### 6.6. Ce ne trebuie ca să pornim

- [ ] Bilanțurile 2019–2025 de pe data.gov.ro, filtrate pe județul Galați (backend / Dan Elena).
- [ ] Setul ONRC cu firmele înregistrate și radiate (S2).
- [ ] Populația județului și a țării (INS).
- [ ] Ponderile scorului, stabilite cu `data-analysis`.
- [ ] Verificarea ipotezelor din 6.4 cu surse actuale.
