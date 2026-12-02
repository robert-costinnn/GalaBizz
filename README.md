Aplicație web care analizează cele mai profitabile firme din județul Galați. Noi suntem echipa de backend: importăm datele financiare publice, le salvăm în baza de date, calculăm indicatorii și le oferim frontend-ului printr-un API REST.

## Echipa backend
| Membru | Rol | Ce face |
|---|---|---|
| Chiracu Andrei | Cod general  Structura proiectului, review la pull request-uri, , CI, deploy; |
| Gorgan Andrei | Baza de date | Schema, migrațiile, calculul indicatorilor și al clasamentelor |, ține legătura cu celelalte departamente
| Filote Marius | API-uri | Endpoint-urile (firme, clasament, căutare, comparare, statistici) și documentația Swagger |
| Dan Elena | Verificarea datelor | Importul datelor din surse publice (ANAF, data.gov.ro), curățarea și validarea lor |
| Chiriac Daria  | Securitate și conturi | Login și înregistrare (JWT), roluri, protecția API-ului |

## Tehnologii
Python, FastAPI, PostgreSQL, SQLAlchemy, pandas, Microsoft SQL Server, MySQL, SQLite, SQL, Database Design, Data Modeling, ETL, Data Warehousing

## Reguli
- Fiecare lucrează pe branch-ul lui și deschide pull request.
- Fiecare scrie teste pentru codul lui.
# Platformă de analiză a firmelor din Galați --- Frontend

> Platformă web pentru descoperirea, analiza și compararea performanței
> financiare a firmelor din municipiul și județul Galați.

## Cuprins

-   [1. Despre proiect](#1-despre-proiect)
-   [2. Tehnologii](#2-tehnologii)
-   [3. Funcționalități](#3-funcționalități)
-   [4. UI/UX și structură](#4-uiux-și-structură)
-   [5. Structura proiectului](#5-structura-proiectului)
-   [6. Integrarea cu backend-ul](#6-integrarea-cu-backend-ul)
-   [7. Modele de date TypeScript](#7-modele-de-date-typescript)
-   [8. Gestionarea stărilor și a
    datelor](#8-gestionarea-stărilor-și-a-datelor)
-   [9. Instalare și rulare locală](#9-instalare-și-rulare-locală)
-   [10. Deployment](#10-deployment)
-   [11. Securitate și bune practici](#11-securitate-și-bune-practici)
-   [12. Etapele de dezvoltare](#12-etapele-de-dezvoltare)
-   [13. Obiectivul final](#13-obiectivul-final)

------------------------------------------------------------------------

## 1. Despre proiect

Aplicația este o platformă web care permite utilizatorilor să descopere,
să analizeze și să compare cele mai profitabile firme din municipiul
Galați și județul Galați, în funcție de domeniul de activitate și de
indicatorii financiari disponibili.

Scopul platformei este să ofere o imagine de ansamblu asupra mediului de
afaceri local prin statistici, grafice, clasamente și informații
financiare relevante.

Utilizatorii vor putea identifica rapid:

-   Cele mai profitabile firme din Galați.
-   Firmele cu cele mai mari cifre de afaceri.
-   Domeniile de activitate cu cele mai bune rezultate financiare.
-   Evoluția financiară a firmelor de-a lungul anilor.
-   Firmele cu cea mai mare creștere a profitului.
-   Comparații între companii din același domeniu de activitate.

Platforma va fi disponibilă online și va avea o interfață modernă,
intuitivă și responsive.

## 2. Tehnologii

  Tehnologie                Utilizare
  ------------------------- ---------------------------------------
  React                     Construirea interfeței utilizator
  Vite                      Development server și build
  TypeScript                Tipizare statică și siguranța codului
  React Router              Navigare între pagini
  Tailwind CSS              Stilizarea interfeței
  Recharts                  Grafice și vizualizări financiare
  Lucide React              Iconuri
  Axios                     Comunicare cu backend-ul
  React Context / Zustand   Gestionarea stării globale

**Deployment:** Render --- Static Site.

## 3. Funcționalități

### 3.1. Dashboard

Dashboard-ul este pagina principală și punctul central al platformei.

**Statistici generale:**

-   Numărul total de firme analizate.
-   Profitul net cumulat al firmelor.
-   Cifra de afaceri totală.
-   Numărul domeniilor de activitate analizate.
-   Numărul firmelor profitabile.

**Grafice:**

-   Distribuția firmelor în funcție de domeniul de activitate.
-   Evoluția profitului în ultimii ani.
-   Top domenii după profitul cumulat.
-   Comparația dintre cifra de afaceri și profit.

**Clasamente rapide:**

-   Top 5 cele mai profitabile firme.
-   Top 5 firme după cifra de afaceri.
-   Top 5 domenii de activitate.

### 3.2. Lista firmelor

Pagină dedicată tuturor firmelor din baza de date.

**Funcționalități:**

-   Afișarea firmelor într-un tabel.
-   Căutare după numele firmei.
-   Filtrare după domeniul CAEN.
-   Filtrare după localitate.
-   Filtrare după profit.
-   Filtrare după cifra de afaceri.
-   Sortare crescătoare și descrescătoare.
-   Paginare.
-   Accesarea paginii individuale a unei firme.

**Coloane în tabel:**

  Câmp                     Descriere
  ------------------------ ----------------------------
  Numele firmei            Denumirea companiei
  CUI                      Codul unic de identificare
  Domeniul de activitate   Domeniul asociat firmei
  Cifra de afaceri         Valoarea cifrei de afaceri
  Profitul net             Profitul net raportat
  Numărul de angajați      Numărul de angajați
  Anul raportării          Anul raportării financiare

### 3.3. Top firme

Pagină dedicată clasamentelor firmelor din Galați.

Clasamente disponibile:

-   Top firme după profit net.
-   Top firme după cifra de afaceri.
-   Top firme după numărul de angajați.
-   Top firme după creșterea profitului.
-   Top firme după rata profitului.

Utilizatorii vor putea selecta anul pentru care doresc să consulte
clasamentele.

### 3.4. Domenii de activitate

Secțiunea permite analizarea performanței financiare în funcție de
domeniul de activitate.

**Funcționalități:**

-   Listarea domeniilor de activitate.
-   Identificarea celor mai profitabile domenii.
-   Compararea domeniilor după profitul total.
-   Compararea domeniilor după cifra de afaceri.
-   Afișarea numărului de firme din fiecare domeniu.
-   Afișarea profitului mediu per firmă.
-   Evoluția domeniilor în timp.

Domeniile vor putea fi identificate folosind codurile CAEN.

### 3.5. Pagina individuală a unei firme

Fiecare firmă va avea o pagină proprie cu informații detaliate.

**Informații generale:**

-   Denumirea firmei.
-   CUI.
-   Sediul social.
-   Localitatea.
-   Domeniul de activitate.
-   Codul CAEN.
-   Starea firmei, dacă informația este disponibilă.

**Indicatori financiari:**

-   Cifra de afaceri.
-   Profitul net.
-   Numărul de angajați.
-   Rata profitului.
-   Datoriile, dacă datele sunt disponibile.

**Grafice și istoric:**

-   Evoluția cifrei de afaceri.
-   Evoluția profitului net.
-   Evoluția numărului de angajați.
-   Evoluția ratei profitului.
-   Istoricul financiar pentru anii disponibili.

### 3.6. Comparație între firme

Platforma va permite selectarea a două sau mai multe firme pentru
compararea performanțelor financiare.

**Indicatori comparabili:**

-   Profit net.
-   Cifră de afaceri.
-   Număr de angajați.
-   Rata profitului.
-   Evoluția financiară anuală.

Rezultatele vor fi prezentate prin grafice și tabele comparative.

## 4. UI/UX și structură

### Direcție vizuală

-   Design de tip SaaS / Financial Analytics Dashboard.
-   Aspect minimalist și profesional.
-   Paletă cromatică bazată pe albastru închis, alb și accente verzi.
-   Carduri pentru indicatorii financiari.
-   Grafice interactive.
-   Tabele clare și ușor de filtrat.
-   Navigare intuitivă.

### Layout general

**Sidebar:**

-   Dashboard
-   Firme
-   Top firme
-   Domenii de activitate
-   Comparații
-   Despre platformă

**Header:**

-   Logo-ul platformei.
-   Bara de căutare.
-   Selectarea anului financiar.
-   Profil utilizator, dacă va exista autentificare.

**Main Content:**

-   Conținutul paginii active.
-   Carduri statistice.
-   Grafice.
-   Tabele și clasamente.

Interfața trebuie să fie responsive și optimizată pentru desktop,
laptop, tabletă și telefon mobil.

## 5. Structura proiectului

Structura recomandată pentru frontend:

``` text
frontend/
├── public/
│   ├── logo.svg
│   └── favicon.ico
├── src/
│   ├── assets/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Select.tsx
│   │   │   └── Loading.tsx
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Header.tsx
│   │   │   └── MainLayout.tsx
│   │   ├── dashboard/
│   │   │   ├── StatsCard.tsx
│   │   │   ├── ProfitChart.tsx
│   │   │   └── TopCompanies.tsx
│   │   ├── companies/
│   │   │   ├── CompaniesTable.tsx
│   │   │   ├── CompanyFilters.tsx
│   │   │   └── CompanyCard.tsx
│   │   └── charts/
│   │       ├── RevenueChart.tsx
│   │       └── ComparisonChart.tsx
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Companies.tsx
│   │   ├── CompanyDetails.tsx
│   │   ├── Rankings.tsx
│   │   ├── Domains.tsx
│   │   ├── Comparison.tsx
│   │   └── About.tsx
│   ├── services/
│   │   ├── api.ts
│   │   ├── companyService.ts
│   │   └── statisticsService.ts
│   ├── hooks/
│   │   ├── useCompanies.ts
│   │   └── useStatistics.ts
│   ├── types/
│   │   ├── company.ts
│   │   └── statistics.ts
│   ├── utils/
│   │   ├── formatCurrency.ts
│   │   └── formatNumbers.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── .env.example
├── .gitignore
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

## 6. Integrarea cu backend-ul

Frontend-ul va comunica cu backend-ul prin intermediul unui API REST.

URL-ul backend-ului nu va fi hardcodat în componente. Se va utiliza o
variabilă de mediu:

``` env
VITE_API_URL=https://backend-url.com/api
```

### Configurare Axios

``` typescript
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export default api;
```

Endpoint-urile vor fi stabilite împreună cu echipa responsabilă de
backend.

### Endpoint-uri propuse

  Metodă   Endpoint                Descriere
  -------- ----------------------- -------------------------------------
  GET      `/companies`            Lista firmelor
  GET      `/companies/:id`        Detalii firmă
  GET      `/companies/top`        Top firme
  GET      `/domains`              Lista domeniilor
  GET      `/statistics`           Statistici generale
  GET      `/statistics/profit`    Statistici privind profitul
  GET      `/statistics/revenue`   Statistici privind cifra de afaceri
  GET      `/companies/compare`    Compararea firmelor

> Endpoint-urile sunt propuneri și trebuie corelate cu implementarea
> efectivă a backend-ului.

## 7. Modele de date TypeScript

Se vor defini interfețe pentru toate entitățile principale.

### Company

``` typescript
export interface Company {
  id: number;
  name: string;
  cui: string;
  address: string;
  city: string;
  caenCode: string;
  domain: string;
  revenue: number;
  netProfit: number;
  employees: number;
  year: number;
}
```

### DashboardStatistics

``` typescript
export interface DashboardStatistics {
  totalCompanies: number;
  totalRevenue: number;
  totalProfit: number;
  profitableCompanies: number;
  totalDomains: number;
}
```

Valorile financiare vor fi afișate în RON, cu formatare corespunzătoare.

## 8. Gestionarea stărilor și a datelor

Aplicația trebuie să gestioneze corect:

-   Încărcarea datelor.
-   Erorile de comunicare cu backend-ul.
-   Lipsa rezultatelor.
-   Filtrele active.
-   Paginarea rezultatelor.
-   Actualizarea datelor la schimbarea anului selectat.

Se recomandă utilizarea unor componente reutilizabile pentru stările:

-   `Loading`
-   `Error`
-   `Empty State`

Datele demonstrative (*mock data*) pot fi utilizate în etapa inițială,
până când backend-ul este disponibil. Acestea trebuie separate clar de
datele reale.

## 9. Instalare și rulare locală

După inițializarea proiectului și instalarea dependențelor:

``` bash
npm install
npm run dev
```

> Comenzile presupun existența scripturilor corespunzătoare în
> `package.json`.

Creați fișierul `.env` pe baza `.env.example` și configurați URL-ul
backend-ului:

``` env
VITE_API_URL=https://backend-url.com/api
```

## 10. Deployment

Aplicația frontend va fi publicată pe Render ca **Static Site**.

  Setare              Valoare
  ------------------- --------------------------------
  Service Type        Static Site
  Root Directory      `frontend`
  Build Command       `npm install && npm run build`
  Publish Directory   `dist`

**Variabilă de mediu:**

``` env
VITE_API_URL=https://backend-url.com/api
```

### Configurarea rutării

Deoarece aplicația utilizează React Router, trebuie configurat un
rewrite pe Render pentru ca rutele interne să funcționeze corect.

  Source   Destination     Action
  -------- --------------- ---------
  `/*`     `/index.html`   Rewrite

Astfel, accesarea directă a unor pagini precum `/companies/123` nu va
genera eroarea 404.

Deployment-ul poate fi conectat la repository-ul GitHub, astfel încât
modificările publicate pe branch-ul principal să declanșeze automat un
nou deployment.

## 11. Securitate și bune practici

-   Utilizarea TypeScript pentru reducerea erorilor.
-   Validarea datelor introduse de utilizatori.
-   Gestionarea corespunzătoare a erorilor API.
-   Nu se vor stoca parole sau chei secrete în frontend.
-   Variabilele Vite cu prefixul `VITE_` sunt publice și nu trebuie să
    conțină secrete.
-   Comunicarea cu backend-ul trebuie realizată prin HTTPS în producție.
-   Componentele trebuie să fie reutilizabile.
-   Codul trebuie organizat modular.
-   Se vor evita duplicările de cod.
-   Interfața trebuie să respecte principiile de accesibilitate.

## 12. Etapele de dezvoltare

### Etapa 1 --- Inițializarea proiectului

-   Configurarea Vite cu React și TypeScript.
-   Instalarea dependențelor.
-   Configurarea Tailwind CSS.
-   Configurarea React Router.
-   Organizarea structurii proiectului.

### Etapa 2 --- Interfața principală

-   Implementarea layout-ului general.
-   Crearea Sidebar-ului.
-   Crearea Header-ului.
-   Implementarea Dashboard-ului.
-   Implementarea componentelor statistice.

### Etapa 3 --- Modulul de firme

-   Implementarea tabelului cu firme.
-   Implementarea căutării.
-   Implementarea filtrelor.
-   Implementarea sortării și paginării.
-   Implementarea paginii individuale a firmei.

### Etapa 4 --- Analiza financiară

-   Implementarea clasamentelor.
-   Implementarea paginii domeniilor de activitate.
-   Implementarea graficelor.
-   Implementarea comparațiilor între firme.

### Etapa 5 --- Integrarea cu backend-ul

-   Configurarea serviciilor API.
-   Conectarea componentelor la backend.
-   Eliminarea datelor demonstrative.
-   Tratarea erorilor și a stărilor de încărcare.

### Etapa 6 --- Testare și deployment

-   Testarea funcționalităților.
-   Testarea responsive.
-   Optimizarea performanței.
-   Configurarea Render.
-   Publicarea aplicației online.

## 13. Obiectivul final

Rezultatul final trebuie să fie o platformă web profesională care
permite explorarea și analiza mediului de afaceri din Galați.

Utilizatorii trebuie să poată identifica rapid cele mai profitabile
firme, să compare companii, să analizeze domenii de activitate și să
urmărească evoluția indicatorilor financiari.

Frontend-ul trebuie să ofere o experiență intuitivă și fluentă, să fie
ușor de extins și să permită integrarea ulterioară a unor
funcționalități noi.

**Principiul principal de dezvoltare:** platforma trebuie construită
modular, astfel încât fiecare secțiune să poată fi dezvoltată și
întreținută independent, fără a afecta restul aplicației.

## 14. Împărțirea responsabilităților în echipa de 4 persoane

Pentru a lucra în paralel și pentru a evita suprapunerea responsabilităților, dezvoltarea frontend-ului poate fi împărțită astfel:

### Nedelcu Laura — Configurarea proiectului, layout și Dashboard

**Responsabilități:**

- Inițializarea proiectului React + Vite + TypeScript.
- Configurarea Tailwind CSS și React Router.
- Organizarea structurii de directoare și a rutelor principale.
- Implementarea layout-ului general: `Sidebar`, `Header` și `MainLayout`.
- Crearea componentelor comune reutilizabile: butoane, input-uri, selectoare, carduri și stări de încărcare.
- Implementarea paginii Dashboard.
- Afișarea statisticilor generale și a graficelor principale.
- Verificarea aspectului responsive al layout-ului.

**Fișiere și zone principale:**

- `src/components/common/`
- `src/components/layout/`
- `src/components/dashboard/`
- `src/pages/Dashboard.tsx`
- `src/App.tsx`, `src/main.tsx`, `src/index.css`

**Rezultat așteptat:** aplicația pornește, navigarea funcționează, există un layout comun, iar Dashboard-ul afișează statistici și grafice folosind date demonstrative.

### Buzila Robert — Modulul Firme

**Responsabilități:**

- Implementarea paginii cu lista tuturor firmelor.
- Crearea tabelului cu informații despre firme: denumire, CUI, domeniu CAEN, cifră de afaceri, profit net și număr de angajați.
- Implementarea căutării după numele firmei.
- Implementarea filtrelor după domeniul CAEN, localitate, profit și cifră de afaceri.
- Implementarea sortării și paginării.
- Implementarea paginii individuale a unei firme.
- Afișarea informațiilor generale și a indicatorilor financiari.
- Realizarea graficelor cu evoluția cifrei de afaceri, profitului și numărului de angajați.

**Fișiere și zone principale:**

- `src/components/companies/`
- `src/pages/Companies.tsx`
- `src/pages/CompanyDetails.tsx`

**Rezultat așteptat:** utilizatorul poate găsi o firmă, poate filtra și sorta lista, poate naviga la profilul firmei și îi poate consulta istoricul financiar disponibil.

### Adrian Dinu — Top firme și Domenii de activitate

**Responsabilități:**

- Implementarea paginii Top firme.
- Crearea clasamentelor după profit net, cifră de afaceri și număr de angajați.
- Adăugarea clasamentelor după creșterea profitului și rata profitului.
- Implementarea selectării anului pentru clasamente.
- Implementarea paginii Domenii de activitate.
- Afișarea domeniilor pe baza codurilor CAEN.
- Compararea domeniilor după profitul total și cifra de afaceri.
- Afișarea numărului de firme și a profitului mediu pentru fiecare domeniu.
- Reprezentarea prin grafice a distribuției și evoluției domeniilor.

**Fișiere și zone principale:**

- `src/pages/Rankings.tsx`
- `src/pages/Domains.tsx`
- Componente dedicate clasamentelor și analizelor pe domenii, în directoare separate dacă este necesar.

**Rezultat așteptat:** utilizatorul poate analiza cele mai performante firme și poate identifica domeniile de activitate cu cele mai bune rezultate.

### Grosu Cornelia — Comparații, Despre platformă și coordonarea integrării API

**Responsabilități:**

- Implementarea paginii de comparație între două sau mai multe firme.
- Afișarea comparativă a profitului, cifrei de afaceri, numărului de angajați și ratei profitului.
- Crearea graficelor și tabelelor comparative.
- Implementarea paginii Despre platformă.
- Configurarea stratului de comunicare cu backend-ul folosind Axios, împreună cu ceilalți membri ai echipei.
- Stabilirea și documentarea contractelor comune pentru endpoint-uri și tipurile TypeScript, în colaborare cu echipa.
- Crearea sau coordonarea serviciilor API și a hook-urilor comune, astfel încât fiecare modul să poată prelua datele necesare.
- Verificarea integrării dintre paginile dezvoltate de ceilalți membri.

**Fișiere și zone principale:**

- `src/pages/Comparison.tsx`
- `src/pages/About.tsx`
- `src/services/`
- `src/hooks/`
- `src/types/` (contractele comune se stabilesc împreună cu toată echipa)

**Rezultat așteptat:** utilizatorul poate compara firme, poate consulta informațiile despre platformă, iar modulele frontend au o modalitate comună și coerentă de a comunica cu backend-ul.

> **Important:** Persoana 4 nu ar trebui să rămână singura responsabilă pentru integrarea tuturor paginilor cu API-ul. Fiecare persoană își conectează modulul la serviciile și tipurile comune, iar persoana 4 ajută la coordonare și rezolvarea problemelor de integrare.

### Reguli de colaborare

- Stabiliți de la început interfețele TypeScript comune (`Company`, statistici, domenii și răspunsuri API), ca toată lumea să lucreze cu aceeași structură a datelor.
- Conveniți asupra endpoint-urilor și parametrilor API înainte de integrarea finală.
- Până când backend-ul este disponibil, fiecare persoană poate folosi date demonstrative, respectând tipurile comune.
- Folosiți branch-uri Git separate pentru fiecare modul și integrați periodic modificările în branch-ul principal.
- Componentele comune și regulile de design trebuie stabilite de la început pentru a păstra o interfață unitară.
- Fiecare persoană testează modulul propriu, iar echipa testează împreună aplicația după integrare.

### Ordine recomandată de lucru

1. **La început:** Persoana 1 configurează proiectul și layout-ul; în paralel, toți membrii stabilesc tipurile de date și contractele API.
2. **Dezvoltare în paralel:** fiecare persoană implementează paginile și componentele alocate, folosind date demonstrative.
3. **Integrare:** fiecare modul este conectat la serviciile API comune și sunt rezolvate diferențele dintre datele demonstrative și răspunsurile backend-ului.
4. **Finalizare:** echipa verifică navigarea, filtrele, graficele, afișarea pe mobil, stările de încărcare și erorile, apoi pregătește deployment-ul.
# GalaBizz — Misiunea echipei de Testare & Quality Assurance

> **Document de misiune** · Branch: `testing` · Versiune: 1.0 · Proprietar: QA Lead

---

## 1. Contextul proiectului

**GalaBizz** este o aplicație care prezintă **cele mai profitabile firme din România** și care ajută antreprenorii, investitorii și autoritățile locale să identifice **domeniile insuficient reprezentate** la nivelul unui oraș — punctul de plecare fiind **Galați** — corelând oportunitatea economică cu **specificul forței de muncă locale**. Platforma are capacitatea de a **verifica și de a replica aceeași analiză în alte orașe**, astfel încât concluziile să fie comparabile și reproductibile la nivel național.

### 1.1 Cele trei promisiuni ale proiectului

| # | Promisiune către utilizator | Ce înseamnă concret pentru QA |
|---|---|---|
| **P1** | Clasificare corectă a firmelor după profitabilitate | Acuratețea datelor financiare, a perioadei de raportare, a monedei și a unităților de măsură |
| **P2** | Identificarea domeniilor subreprezentate într-un oraș | Corectitudinea agregărilor, a mapării codurilor CAEN și a pragurilor de semnificație |
| **P3** | Verificarea concluziilor în alte orașe | Consistență multi-oraș, comparabilitate reală, izolare corectă a filtrelor geografice |

Fiecare promisiune este tratată ca un **obiectiv de calitate măsurabil**, nu ca o afirmație de marketing.

---

## 2. Misiunea echipei

> **Misiunea echipei de Testare & QA este să garanteze că fiecare cifră, fiecare clasament și fiecare recomandare afișată în GalaBizz este corectă, trasabilă și reproductibilă — indiferent de orașul analizat — astfel încât deciziile economice luate pe baza platformei să poată fi susținute în fața unui investitor, a unui client sau a unei autorități publice.**

Tradus în responsabilități concrete, echipa:

1. **Apără integritatea datelor.** Niciun indicator financiar nu ajunge în interfață fără a fi validat față de sursa oficială și fără a avea o cale de trasabilitate clară.
2. **Apără corectitudinea analizei.** „Domeniul X este subreprezentat în Galați” este o concluzie derivată; o tratăm ca pe un calcul critic care trebuie demonstrat, nu presupus.
3. **Apără comparabilitatea.** Analiza pentru Galați și analiza pentru un alt oraș trebuie să folosească aceleași reguli, aceleași praguri și aceeași semantică — altfel comparația este invalidă.
4. **Apără încrederea utilizatorului.** Orice eroare vizibilă (un clasament greșit, un total inconsistent, un filtru care „uită” un județ) costă credibilitatea proiectului mai mult decât costă un bug de design.

---

## 3. Principii de lucru

| Principiu | Aplicare practică |
|---|---|
| **Corectitudinea înaintea vitezei** | Pentru date financiare și clasamente, un release se amână mai degrabă decât să livreze cifre incerte |
| **Trasabilitate integrală** | Fiecare valoare afișată poate fi urmărită: sursă → transformare → agregare → API → UI |
| **Testăm ipotezele, nu doar ecranele** | Validăm și logica de business (definiția „profitabil”, pragul de „subreprezentare”), nu doar randarea |
| **Automatizare unde aduce valoare** | Regresie, contracte API și reguli de calitate a datelor = automatizate; exploratorul rămâne uman |
| **Calitatea este a echipei, nu a QA** | QA facilitează standardul; Developer, Data și Product răspund împreună de respectarea lui |
| **Failure is a finding** | Un defect re și documentat este un câștig, nu o vină |

---

## 4. Scop și limite (Scope / Out of scope)

### 4.1 În scop

- **Calitatea datelor** — surse, ingestie, normalizare, deduplicare, prospețime, completitudine.
- **Logica de business** — definiții de profitabilitate, praguri, scoring de oportunitate, mapare CAEN → domeniu.
- **Analiza geografică** — agregări pe oraș/județ, identificarea domeniilor subreprezentate, comparații între orașe.
- **API-uri și contracte** — contract testing între `data-analysis` și `frontend`.
- **Interfața** — funcțional, consistență, accesibilitate, responsivitate, localizare (RO).
- **Non-funcțional** — performanță, disponibilitate, securitate, protecția datelor.
- **Proces** — criterii de intrare/ieșire, quality gates, raportare, managementul defectelor.

### 4.2 În afara scopului (dar monitorizat)

- Modelarea economică propriu-zisă (aparține echipei de data analysis; QA validează **implementarea** și **coerența**, nu oportunitatea strategiei).
- Acuratețea surselor oficiale în sine — QA semnalează discrepanțe, dar nu le poate corecta la sursă.
- Decizii de infrastructură și costuri cloud (consiliate, nu decise de QA).

---

## 5. Atributele de calitate urmărite

| Atribut | Definiție operațională | Nivel țintă |
|---|---|---|
| **Acuratețe** | Procentul valorilor afișate care coincid cu sursa oficială, în marja de rotunjire declarată | ≥ 99,5% |
| **Completitudine** | Procentul firmelor eligibile incluse în clasament pentru un oraș | ≥ 98% |
| **Prospețime** | Întârzierea maximă între publicarea datelor la sursă și reflectarea în platformă | ≤ perioada de raportare + 5 zile |
| **Consistență** | Aceleași filtre și praguri produc aceleași rezultate pe orice oraș | 100% |
| **Trasabilitate** | Fiecare valoare are sursă și versiune de pipeline identificabile | 100% |
| **Disponibilitate** | Uptime lunar pentru API-ul public | ≥ 99,5% |
| **Performanță** | Timp de răspuns p95 pentru listări/filtre | ≤ 800 ms |
| **Accesibilitate** | Conformitate WCAG 2.1 nivel AA pe fluxurile principale | 0 blocante |

---

## 6. Strategia de testare

### 6.1 Piramida și nivelurile

| Nivel | Acoperire | Responsabil | Automatizare |
|---|---|---|---|
| Testare unitară | Funcții de transformare, normalizări, formule | Developer | 100% |
| Testare de contract | Scheme și semantică API între `data-analysis` și `frontend` | QA + Dev | 100% |
| Testare de integrare | Pipeline de date, baza de date, agregări | QA | 90% |
| Testare E2E | Fluxuri utilizator: căutare firmă, filtrare oraș/domeniu, comparație între orașe | QA | 80% pe fluxurile critice |
| Testare exploratorie | Scenarii reale, date „murdare”, cazuri-limită | QA manual | 0% (prin definiție) |

### 6.2 Tipuri de testare aplicate

- **Funcțională** — pe fiecare story, cu criterii de acceptanță verificabile.
- **De date (data quality testing)** — validări de tip „expectations”: unicitate CUI, format numeric, plaje de valori, integritate referențială CAEN, absența duplicatelor.
- **De regresie** — suită automată rulată la fiecare Pull Request și nightly pe `testing`.
- **De contract și compatibilitate** — modificările de schemă nu pot rupe consumatorii.
- **De performanță și încărcare** — listări mari, filtre combinate, interogări multi-oraș.
- **De securitate** — OWASP Top 10, control al accesului, expunere de date personale.
- **De accesibilitate** — tastatură, contrast, cititoare de ecran.
- **De localizare** — diacritice, formatare numerică și valutară românească (1.234.567,89 lei).
- **Exploratorie și „adversarială”** — încercăm să spargem logica: orașe fără date, firme cu profit negativ, domenii cu 1 singur agent economic, schimbări de cod CAEN.

---

## 7. Testarea calității datelor (Data QA)

Aceasta este componenta definitorie pentru GalaBizz: produsul **este** datele.

### 7.1 Lanțul de validare

```
Sursă oficială → Ingestie → Normalizare → Deduplicare → Mapare CAEN → Agregare
      ↑               ↑            ↑              ↑             ↑           ↑
   validare 1     validare 2   validare 3    validare 4    validare 5  validare 6
```

Pentru fiecare verigă se definesc **reguli explicite, versionate și testate**:

| Verigă | Exemple de reguli de calitate |
|---|---|
| Ingestie | Toate înregistrările din fișierul sursă sunt contorizate; zero pierderi neexplicate |
| Normalizare | CUI valid (modul 11), denumire fără spații multiple, județ/oraș din listă închisă |
| Deduplicare | Un CUI = o firmă = o intrare în clasament |
| Mapare CAEN | Fiecare cod CAEN mapează către exact un domeniu de afișare |
| Agregare | Suma pe oraș = suma pe județ − alte localități; totalurile se reconciliază |
| Publicare | Valorile afișate sunt identice cu cele din stratul agregat, fără rotunjiri ascunse |

### 7.2 Testarea „verificării în alte orașe”

Capacitatea de verificare în alte orașe este un **avantaj competitiv** și, în același timp, o **sursă majoră de risc**. Se testează explicit:

- **Izolarea geografică** — filtrarea pe orașul A nu include firme din orașul B (inclusiv firme cu sediu social diferit de punctul de lucru).
- **Comparabilitate** — aceleași praguri și aceeași definiție a „subreprezentării” se aplică identic în toate orașele.
- **Scalabilitate a analizei** — adăugarea unui oraș nou nu alterează rezultatele orașelor existente (idempotență).
- **Reconciliere națională** — însumarea orașelor analizate rămâne coerentă cu totalul național.
- **Cazuri-limită** — orașe cu volum mic de date, orașe în care un domeniu are un singur jucător (risc de concluzie falsă de „oportunitate”).
- **Transparență** — interfața declară explicit numărul de firme pe care se bazează fiecare concluzie.

---

## 8. Medii și date de test

| Mediu | Scop | Date |
|---|---|---|
| `local` | Dezvoltare, teste unitare | Fixtures sintetice |
| `staging` | Integrare, E2E, regresie | Snapshot anonimizat + seturi sintetice |
| `production` | Verificare post-deploy (smoke) | Date reale, read-only |

**Reguli privind datele de test:**
- Nu se folosesc date cu caracter personal în medii neproducție; identificatorii se pseudonimizează.
- Seturile de date trebuie să acopere: firme profitabile, firme cu pierdere, firme inactive, CUI invalide, domenii cu un singur agent economic, orașe fără date.
- Fiecare set de date de test este versionat și documentat (ce scenariu acoperă).

---

## 9. Managementul defectelor

### 9.1 Severitate și SLA

| Severitate | Definiție | SLA remediere |
|---|---|---|
| **S1 — Blocant** | Date financiare afișate greșit; clasament invalid; scurgere de date personale | 4 ore (hotfix) |
| **S2 — Critic** | Flux principal indisponibil; concluzie de oportunitate eronată | 1 zi lucrătoare |
| **S3 — Major** | Funcționalitate secundară incorectă; inconsistență vizibilă | 3 zile lucrătoare |
| **S4 — Minor** | Defecte cosmetice, texte, aliniere | Următorul sprint |

### 9.2 Ciclul de viață

`New → Triaged → In progress → Fixed → In retest → Verified → Closed`
(respins: `Rejected`, amânat: `Deferred`, duplicat: `Duplicate`)

Orice defect S1/S2 generează automat: **test de regresie adăugat** + **post-mortem scurt** în maxim 5 zile.

---

## 10. Criterii de calitate (Quality Gates)

### 10.1 Criterii de intrare în testare

- Criteriile de acceptanță sunt scrise și verificabile.
- Build-ul este stabil, mediul `staging` este disponibil cu date la zi.
- Contractul API este publicat și versionat.

### 10.2 Criterii de ieșire (Definition of Done pentru release)

- ✅ Zero defecte S1 și S2 deschise.
- ✅ S3 cunoscute documentate și acceptate explicit de Product.
- ✅ Regresia automată verde pe `testing`.
- ✅ Toate regulile de calitate a datelor trec pe ultimul snapshot.
- ✅ Verificarea multi-oraș trecută pe minimum 2 orașe de referință.
- ✅ Smoke test post-deploy în `production` reușit.

---

## 11. Metrici și KPI

| Metrică | Descriere | Țintă |
|---|---|---|
| **Defect escape rate** | Defecte găsite în producție / total defecte | < 5% |
| **Densitatea defectelor** | Defecte per story | ≤ 0,5 |
| **Acuratețea datelor** | Eșantion verificat față de sursă | ≥ 99,5% |
| **Acoperire automată** | Fluxuri critice acoperite de E2E | ≥ 80% |
| **Flaky rate** | Teste instabile / total teste automate | < 2% |
| **Timp mediu de remediere (MTTR)** | De la raportare la verificare, pe severitate | Conform SLA |
| **Lead time QA** | Timp de la „ready for QA” la semnare | ≤ 2 zile |
| **Uptime API** | Disponibilitate lunară | ≥ 99,5% |
| **Lighthouse** | Performanță / accesibilitate pe paginile cheie | ≥ 90 / ≥ 95 |

Metricile se raportează **săptămânal** și se discută în retrospectiva de sprint.

---

## 12. Structura echipei

| Rol | Responsabilități principale |
|---|---|
| **QA Lead** | Strategie, quality gates, raportare, relația cu Product |
| **Test Automation Engineer** | Framework E2E și de contract, mentenanța suitei, CI |
| **Data QA Engineer** | Reguli de calitate a datelor, reconciliere, validarea pipeline-ului și a agregărilor |
| **Manual / Exploratory Tester** | Scenarii reale, cazuri-limită, testare adversarială, UAT |
| **Performance & Security** | Teste de încărcare, scanări de securitate, verificări OWASP |
| **Accessibility Champion** | Audit WCAG, verificări cu cititor de ecran |

*(În forma actuală, rolurile pot fi cumulate; responsabilitățile rămân explicit atribuite.)*

---

## 13. Unelte

| Categorie | Unelte propuse |
|---|---|
| E2E / UI | Playwright (Chromium, Firefox, WebKit) |
| API / contract | Postman + Newman, Pact sau schema-based contract testing |
| Calitatea datelor | `pytest` + Great Expectations / dbt tests |
| Performanță | k6 |
| Securitate | OWASP ZAP, `npm audit` / `pip-audit` |
| Accesibilitate | axe-core, audit manual cu tastatură și cititor de ecran |
| CI/CD | GitHub Actions (PR checks + nightly pe `testing`) |
| Calitate cod | SonarQube (coverage, code smells) |
| Observabilitate | Grafana / dashboard de calitate, alerte pe S1 |
| Management | GitHub Issues (defecte) + Projects (board QA) |

---

## 14. Conformitate și etică

- **GDPR** — GalaBizz prelucrează date despre firme, dar și date de contact care pot fi personale (administratori, reprezentanți). QA verifică explicit că astfel de câmpuri nu sunt expuse nejustificat și că sunt minimizate.
- **Surse și citare** — fiecare cifră afișată indică sursa și perioada de raportare.
- **Disclaimer de acuratețe** — interfața informează că rezultatele au caracter informativ și se bazează pe date publice raportate.
- **Fără concluzii absolute** — recomandările de tip „domeniu oportun” sunt prezentate cu grad de încredere și volumul de date pe care se bazează.

---

## 15. Riscuri principale și mitigare

| Risc | Impact | Mitigare |
|---|---|---|
| Surse oficiale cu întârzieri sau format modificat | Date învechite / pipeline rupt | Monitorizare a ingestiei + alertă pe scădere bruscă a volumului |
| Definiții inconsistente ale „profitabilității” între ecrane | Clasamente contradictorii | Definiție unică, versionată, testată la nivel de contract |
| Duplicare de firme (aceeași entitate, CUI-uri diferite istorice) | Clasament umflat | Reguli de deduplicare + verificare manuală pe eșantion |
| Concluzie de „oportunitate” bazată pe prea puține date | Recomandare înșelătoare | Prag minim de volum + afișarea gradului de încredere |
| Extinderea la orașe noi rupe analiza existentă | Regresie funcțională | Test de idempotență la fiecare oraș adăugat |
| Date personale expuse accidental | Risc legal | Scanări automate + teste de acces + review de privacy |

---

## 16. Plan inițial (primul ciclu)

1. **Săptămâna 1** — Inventar de riscuri, definirea atributelor de calitate, baseline de metrici.
2. **Săptămâna 2** — Reguli de calitate a datelor pe sursele existente; primul raport de acuratețe.
3. **Săptămâna 3** — Suită E2E pe fluxurile critice (căutare firmă, clasament, filtru oraș/domeniu).
4. **Săptămâna 4** — Test de contract `data-analysis` ↔ `frontend`; primul test multi-oraș (Galați + 1 oraș de control).
5. **Săptămâna 5** — Performanță și accesibilitate; definitivarea quality gates în CI.

---

## 17. Colaborare cu celelalte echipe

| Echipa | Interfața cu QA |
|---|---|
| `data-analysis` | Contracte de date, reguli de calitate, reconciliere, trasabilitate |
| `frontend` | Contracte API, E2E, accesibilitate, consistență vizuală |
| `testing` (acest branch) | Suita de testare, rapoarte, indicatori, documentație de proces |
| Product | Criterii de acceptanță, prioritizarea defectelor, acceptarea riscurilor |

---

## 18. Ipoteze deschise

Aceste elemente trebuie confirmate cu Product / `data-analysis` înainte de a fi transformate în teste formale:

- Definiția exactă a „celei mai profitabile firme” (profit net? marjă? profit absolut pe an fiscal?).
- Pragurile numerice care definesc un domeniu „subreprezentat”.
- Lista surselor oficiale de date și frecvența de actualizare.
- Setul de orașe de referință pentru validarea multi-oraș.
- Nivelul de detaliu acceptat pentru datele de contact (implicații GDPR).

---

## 19. Glosar

| Termen | Definiție |
|---|---|
| **CAEN** | Clasificarea activităților din economia națională — standardul de mapare a firmelor pe domenii |
| **CUI** | Codul unic de identificare al firmei |
| **Domeniu subreprezentat** | Sector economic cu prezență redusă (număr de firme / profit agregat) raportat la potențialul forței de muncă locale |
| **Quality gate** | Condiție obligatorie care trebuie îndeplinită pentru promovarea unui build |
| **Trasabilitate** | Capacitatea de a urmări o valoare afișată până la sursa și transformările ei |
| **Snapshot** | Copie consistentă a datelor la un moment dat, folosită pentru testare |

---

*Document viu — se actualizează la fiecare modificare a definirii proiectului sau a strategiei de testare.*

---

# GalaBizz — Echipa Marketing

> Facem ca GalaBizz să fie cunoscut, înțeles și folosit: transformăm datele echipei `data-analysis` în mesaje clare pentru antreprenori, investitori și autorități locale.

| Membru | Rol |
|---|---|
| Bors Iulia | Coordonator de proiect |
| Dediu George Cosmin | Analist de piață și cercetare |
| Hura Vladut Antonio | Strateg de marketing |
| Udrea Alexandra | Responsabil comunicare și creație |

- **Documentația completă a echipei:** [README-marketing.md](README-marketing.md) — misiunea, etapele M1–M7, fluxul de lucru și colaborarea cu celelalte echipe.
- **Identitatea de brand:** [identitate-brand.md](identitate-brand.md) — logo, culori și sloganuri.
