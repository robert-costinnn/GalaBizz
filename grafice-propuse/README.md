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
