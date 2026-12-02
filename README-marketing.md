# Echipa Marketing — GalaBizz

> Manualul intern al echipei. Pentru contextul general al proiectului vezi `README.md` din rădăcină.

---

## 1. Context proiect

Proiect master · FEEA Galați · E-Business · **Tema 2**: cele mai profitabile firme din România, ce lipsește în Galați și ce ar avea succes, specificul forței de muncă din Galați, cu verificare pe alte orașe.

Rezultatul final e o aplicație web (frontend + backend pe API-uri), construită pe datele echipei `data-analysis`. **Noi facem ca GalaBizz să fie cunoscut, înțeles și folosit**: transformăm datele în mesaje clare pentru antreprenori, investitori și autorități locale.

---

## 2. Misiunea echipei

### Livrăm

- Strategia de marketing: obiective, poziționare, mesaj principal, KPI (`strategie-marketing.md`).
- Publicul țintă: segmente și persona (`public-tinta`).
- Analiza concurenței și SWOT (`analiza-concurentei`).
- Identitatea de brand: slogan, ton, culori, fonturi, logo (`identitate-brand`).
- Planul de social media și calendarul de conținut (`social-media`, `calendar-continut`).
- Campaniile publicitare și planul de lansare (`campanii-publicitare`).
- Prezentarea finală (pitch) a proiectului.

### NU livrăm

- Date, calcule sau clasamente proprii — le preluăm de la `data-analysis`.
- Cod, UI, hosting, infrastructură.
- Promisiuni fără acoperire în date („profit garantat”, „cea mai bună afacere”).

### Regula de aur

> Nicio cifră nu apare într-un material public fără sursă în livrabilele echipei `data-analysis`.

---

## 3. Componența echipei

4 membri.

| Membru | Rol principal | Ce face concret | Etapa |
|---|---|---|---|
| **Bors Iulia** | Coordonator de proiect | planifică etapele, ține board-ul la zi, aprobă materialele înainte de publicare, face legătura cu celelalte echipe, coordonează prezentarea finală | toate + M7 |
| **Dediu George Cosmin** | Analist de piață și cercetare | definește segmentele și persona, face chestionarul, analizează concurența, preia concluziile-cheie de la `data-analysis` | M1 + M2 |
| **Hura Vladut Antonio** | Strateg de marketing | stabilește obiectivele SMART, poziționarea, mesajul principal, canalele și KPI; construiește campaniile și planul de lansare | M3 + M6 |
| **Udrea Alexandra** | Responsabil comunicare și creație | propune sloganul, tonul și identitatea vizuală, scrie textele și face vizualurile pentru postări, ține calendarul de conținut | M4 + M5 |

**Reguli de colaborare între roluri:**
- Fiecare rol e **owner**, nu singurul care poate lucra la etapa lui — dar răspunde de ea.
- Analistul livrează cercetarea → strategul construiește strategia → creația o transformă în brand și conținut → coordonatorul verifică, aprobă și publică.
- Nimic nu se publică fără aprobarea coordonatorului.
- Mesajul principal și sloganul nu se schimbă fără să fie anunțat strategul.
- Când cineva e blocat, anunță în grup; nu stă cu etapa pe loc.

---

## 4. Flux intern de lucru

### Branch-uri

```
main           ← doar integrări finale (nu lucrăm direct)
└── Marketing  ← branch-ul echipei
```

- Lucrăm pe `Marketing`, direct din browser (editorul GitHub) — nu e nevoie de Git instalat.
- Cine nu are drept de scriere pe repo lucrează pe fork-ul propriu și deschide un Pull Request către `Marketing`.
- **Nu** facem modificări pe `main` și nu atingem branch-urile celorlalte echipe.
- `Marketing → main` se face doar la milestone (M3, M7), cu acordul coordonatorului și al celorlalte echipe.

### Commit-uri

Format: `tip: descriere la prezent`

| Tip | Când |
|---|---|
| `docs` | text nou sau completat în documente (strategie, persona, analiză) |
| `design` | logo, culori, vizualuri, șabloane |
| `plan` | calendar de conținut, campanii, buget |
| `fix` | corectare de text, cifră sau formatare |
| `chore` | structură, redenumiri, foldere |

Exemplu: `docs: adaugă persona pentru antreprenorul din Galați`

### Review intern

- Orice material public e citit de încă un membru înainte de publicare.
- Orice cifră e verificată cu sursa din `data-analysis` (și cu QA, când e posibil).
- Coordonatorul dă ultimul „OK” pentru publicare.

---

## 5. Ce acoperim: întrebările la care răspundem

| # | Întrebare | Rezultat | Owner |
|---|---|---|---|
| Q1 | Cui se adresează GalaBizz? | segmente, persona, nevoi | **Dediu George Cosmin** |
| Q2 | Cine mai oferă ceva similar și prin ce suntem diferiți? | tabel comparativ, SWOT | **Dediu George Cosmin** |
| Q3 | Ce promitem și cum ne poziționăm? | propunere de valoare, mesaj principal, obiective SMART | **Hura Vladut Antonio** |
| Q4 | Cum arată și cum vorbește brandul? | slogan, ton, identitate vizuală | **Udrea Alexandra** |
| Q5 | Pe ce canale și cu ce conținut ajungem la public? | plan social media, calendar de conținut | **Udrea Alexandra** + **Hura Vladut Antonio** |
| Q6 | Cum lansăm și cum măsurăm succesul? | campanii, plan de lansare, KPI | **Hura Vladut Antonio** + **Bors Iulia** |

Segmente propuse: antreprenori și viitori antreprenori din Galați, investitori, autorități locale (Primărie, Consiliul Județean), studenți și mediul academic (FEEA), consultanți și firme de contabilitate.

---

## 6. Surse & unelte

Pe scurt, în ordinea importanței:
1. **Livrabilele `data-analysis`** — concluziile-cheie, clasamentele și graficele (sursa de adevăr pentru orice cifră).
2. **Cercetare proprie** — chestionar online, interviuri scurte cu antreprenori și studenți.
3. **Surse publice** — INS, ONRC, rapoarte despre economia locală (de ex. Camera de Comerț Galați, ADR Sud-Est).
4. **Platformele concurente** (listafirme.ro, termene.ro, risco.ro) — **doar pentru comparație**, niciodată sursă de cifre.

Unelte: Canva / Figma (design), Google Forms (chestionare), Meta Business Suite și LinkedIn (programarea postărilor), linkuri UTM + Google Analytics (măsurare), GitHub din browser (versionare).

---

## 7. Metodologie & formule

### Cadre de lucru

| Cadru | Unde îl folosim |
|---|---|
| Segmentare → Țintire → Poziționare (STP) | `public-tinta`, `strategie-marketing.md` |
| Persona | `public-tinta` |
| SWOT + tabel comparativ de funcționalități | `analiza-concurentei` |
| Obiective SMART | `strategie-marketing.md` |
| Pâlnia AIDA (Atenție → Interes → Dorință → Acțiune) | `social-media`, `campanii-publicitare` |

### Indicatori (KPI)

| Indicator | Formulă | Condiție |
|---|---|---|
| `rata_implicare` | `(reactii + comentarii + distribuiri) / reach` | `reach > 0` |
| `CTR` | `click_uri / afisari` | `afisari > 0` |
| `rata_conversie` | `utilizatori_noi / vizitatori_unici` | `vizitatori_unici > 0` |
| `CPC` | `buget_cheltuit / click_uri` | `click_uri > 0` |
| `crestere_urmaritori` | `(urmaritori_final − urmaritori_initial) / urmaritori_initial` | `urmaritori_initial > 0` |

Țintele concrete pentru fiecare KPI se stabilesc în `strategie-marketing.md`. Un indicator nemăsurat se notează „nemăsurat”, **nu** zero.

### Mesajul principal

```
problema  = antreprenorii nu știu ce afacere lipsește în orașul lor
solutia   = GalaBizz arată, pe date oficiale, domeniile profitabile și slab reprezentate
dovada    = o cifră-cheie de la data-analysis, cu sursă
indemnul  = un call-to-action clar (ex. „Vezi analiza pentru Galați”)
```

---

## 8. Pipeline

```mermaid
flowchart LR
    B[Cercetare piață<br/>& public țintă] --> D[Strategie<br/>& poziționare]
    C[Analiza<br/>concurenței] --> D
    A[Concluzii-cheie<br/>data-analysis] --> D
    D --> E[Identitate<br/>de brand]
    E --> F[Conținut<br/>social media + calendar]
    F --> G[Campanii<br/>& lansare]
    G --> H[Măsurare KPI]
    H -.-> D
    F -.-> I[Verificare cifre<br/>QA]
```

- Strategia se revizuiește după fiecare rundă de măsurare.
- Orice material trece prin verificarea cifrelor înainte de publicare.
- Fiecare material publicat are dată, platformă și responsabil (vezi fișa de postare, secțiunea 9).

---

## 9. Contract cu celelalte echipe

| Echipa | Ce primim | Ce oferim |
|---|---|---|
| `data-analysis` | 5–10 concluzii-cheie cu cifre verificabile și grafice (prin rolul **R** — Raportare & interfață externă) | întrebările la care publicul vrea răspuns, formatul în care cifrele apar în materiale |
| `frontend` | capturi de ecran și link de demo | identitatea vizuală (culori, fonturi, logo), texte pentru interfață (slogan, descrieri) |
| `backend` | statistici de utilizare, dacă există (pentru KPI) | — |
| `testing` (QA) | confirmarea că cifrele din materiale sunt corecte | materialele, înainte de publicare |

Fișa unei postări (format comun pentru `calendar-continut`):

```yaml
data_publicare: 2026-12-15
platforma: LinkedIn
tema: Ce domeniu lipsește în Galați
mesaj: "…"
cifra_folosita: "…"
sursa_cifra: "data-analysis · date/output/<fișier> · versiune"
vizual: assets/postari/2026-12-15__linkedin__domenii-lipsa.png
indemn: "Vezi analiza pe GalaBizz"
responsabil: Udrea Alexandra
status: draft   # draft · verificat · aprobat · publicat
```

Reguli: o postare = o fișă; fără `sursa_cifra` nu se publică nicio cifră; statusul trece la „aprobat” doar după OK-ul coordonatorului.

---

## 10. Convenții de lucru

- **Limba**: română, cu diacritice corecte (ș, ț cu virgulă).
- **Ton**: profesionist, clar, bazat pe date; fără superlative goale și fără promisiuni absolute.
- **Cifre**: format românesc (`1.234.567 lei`, `12,5%`), mereu cu sursă și an.
- **Firme numite**: doar cu date publice, fără ton negativ sau comparații jignitoare.
- **Date personale**: chestionare anonime; fără date de contact ale persoanelor în materiale.
- **Disclaimer**: materialele precizează că rezultatele au caracter informativ și se bazează pe date publice.
- **Nume fișiere**: `aaaa-ll-zz__platforma__tema.ext` pentru vizualuri; documente în `kebab-case.md`.
- **Vizuale**: doar culorile, fonturile și logo-ul din `identitate-brand`.
- **Fără parole sau credențiale** (conturi de social media, conturi de reclame) în repo.

---

## 11. Structura folderelor noastre

```
README-marketing.md       # acest fișier
strategie-marketing.md
public-tinta.md
analiza-concurentei.md
identitate-brand.md
social-media.md
calendar-continut.md
campanii-publicitare.md
assets/
├── logo/                 # variante de logo
├── postari/              # vizualuri pentru social media
└── prezentare/           # pitch-ul final
```

> Fișierele existente fără extensie (`public-tinta`, `analiza-concurentei` etc.) se redenumesc în `.md`, ca GitHub să le afișeze formatat.

---

## 12. Board de etape

| Etapa | Ce facem | Owner | Status |
|---|---|---|---|
| M1 | Cercetare de piață: segmente, persona, chestionar | **Dediu George Cosmin** | ⬜ |
| M2 | Analiza concurenței: tabel comparativ + SWOT | **Dediu George Cosmin** | ⬜ |
| M3 | Strategie: obiective SMART, poziționare, mesaj principal, KPI | **Hura Vladut Antonio** | ⬜ |
| M4 | Identitate de brand: slogan, ton, culori, fonturi, logo | **Udrea Alexandra** | ⬜ |
| M5 | Plan social media + calendar de conținut | **Udrea Alexandra** | ⬜ |
| M6 | Campanii publicitare + plan de lansare | **Hura Vladut Antonio** | ⬜ |
| M7 | Raport final, prezentare (pitch), predare | **Bors Iulia** | ⬜ |

Legendă: ⬜ de început · 🟡 în lucru · ✅ gata · ⛔ blocat

**Dependențe:** M3 are nevoie de M1 + M2 → M4 are nevoie de M3 → M5 are nevoie de M3 + M4 → M6 are nevoie de M5 + concluziile-cheie de la `data-analysis` → M7 are nevoie de toate.
Paralel posibil din start: **M1** și **M2** (cercetare), plus **coordonarea** (calendarul echipei, legătura cu celelalte echipe).

---

## 13. Riscuri sub controlul nostru

| Risc | Mitigare |
|---|---|
| Concluziile `data-analysis` întârzie | pornim cu mesaje de brand fără cifre; cifrele se adaugă după validare |
| Cifre greșite în materiale publice | regula de aur + verificare QA înainte de publicare |
| Public țintă prea larg | prioritizăm 2 segmente principale în M3 |
| Buget mic sau zero | canale organice: LinkedIn, grupuri locale, parteneriate (FEEA, Camera de Comerț) |
| Identitate vizuală inconsistentă | ghid unic în `identitate-brand` + șabloane comune |
| Promisiuni exagerate | ton bazat pe date + disclaimer |
| Date personale în materiale | chestionare anonime, doar date publice ale firmelor |

---

## 14. Definition of Done

- [ ] Toate cele 7 documente sunt completate și citite de încă un membru.
- [ ] Persona definite pentru fiecare segment principal.
- [ ] Analiza concurenței acoperă minimum 3 concurenți + SWOT.
- [ ] Obiective SMART și KPI cu ținte concrete.
- [ ] Ghidul de brand (slogan, culori, fonturi, logo) e folosit în toate materialele.
- [ ] Calendar de conținut pe minimum 4 săptămâni.
- [ ] Fiecare cifră din materiale are sursă în livrabilele `data-analysis` și a fost verificată.
- [ ] Prezentarea finală e gata și aprobată de coordonator.
