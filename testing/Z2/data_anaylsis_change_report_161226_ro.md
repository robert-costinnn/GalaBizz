RAPORT — MODIFICĂRI ÎN BRANCHUL data-analysis
=============================================

Data: 2026-12-16 · sursă: 5 commituri din 16.12.2026 (b4e74a9 → 1811eb1)
Scop: ce s-a schimbat și ce înseamnă pentru QA și frontend.
Verdict: da, merită raportat — contractul de date s-a extins, au apărut 5 livrabile
noi, iar validarea ETL-ului backend arată 3 probleme blocante.


1. CE S-A SCHIMBAT
------------------

1.1 Contractul de date (§9) are 4 câmpuri noi și 3 reguli noi:
    - noi: `caen_diviziune` (primele 2 cifre), `domeniu` (secțiune CAEN),
      `stare_sursa` (valoarea brută MF), `sursa_bilant` (`uu` / `bl_bs_sl` / `ir`);
    - `cod_caen` e text de 4 cifre (`111` → `0111`), niciodată număr;
    - `marja_net` = **null** dacă cifra de afaceri ≤ 0 (fracție cu 4 zecimale);
    - `cifra_afaceri` **poate fi negativă** (403 firme în 2025);
    - `stare` rămâne enumul backend (`activa`, `radiata`…), `stare_sursa` păstrează
      valoarea MF; maparea `stare_sursa` → `stare` e la E2, încă nelivrată.

1.2 Livrabile noi în `date/output/` (5 fișiere, plus validarea backend):
    - `mf__evolutie__2020_2025__v1.csv` — 19 rânduri: național, Galați,
      Galați fără Liberty, fiecare pe 6 ani;
    - `mf__evolutie_diviziuni__2020_2025__v1.csv` — 999 rânduri, cu `esantion_mic`
      și `afectata_rev3`;
    - `mf__top_profit__2020_2024__v1.csv` — top 100 pe an, național + Galați;
    - `mf__top_profit__2025__v1.csv` și `mf__agregat_diviziuni__2025__v1.csv`
      (167 rânduri, 29 diviziuni marcate `afectata_rev3 = da`);
    - `validare__etl_backend__2025__v1.*` — comparația set derivat vs ETL backend.

1.3 Reguli noi de selecție pentru topuri:
    - intră doar stările `INREGISTRAT`, `TRANSFER(SOSIRE)`, `RELUARE ACTIVITATE`;
    - outlier exclus: CUI 42443305 (2020), CA de 300.000 mld. lei;
    - salariați absurzi (11 rânduri, ex. 777.777.777.777.777) se ignoră doar la
      `nr_salariati`, nu la sume;
    - în serie, rândurile problematice sunt marcate `valoare_suspecta`.

1.4 Distribuția datelor s-a schimbat:
    - o singură arhivă `mf__date_complete__2020_2025__v1.zip` (673 MB,
      SHA-256 `a4c5bd0f…`), înlocuiește cele două arhive anterioare;
    - link SwissTransfer, expiră în jur de **31.12.2026**;
    - staging nou: serie 2020–2025 (5.291.813 rânduri firmă × an) și identitate
      (1.108.058 firme din 1.277.245).

1.5 Board: populația trece de la E la F; tabelul `stare_sursa` → `stare` la A
    (îl așteaptă backend-ul); E3 livrat; E5 poate porni fără E4 (scor provizoriu,
    fără factorul forță de muncă); E4 și E5 încă nelivrate.


2. VALIDAREA ETL-ULUI BACKEND — CE ARATĂ
----------------------------------------

`validare__etl_backend__2025__v1.json` (918.334 firme pe ambele părți):

    marja_net calculată unde trebuia null .......... 403
    localitate diferită ........................... 3.120
    localitate pierdută în ETL .................... 275
    denumire diferită ............................. 393
    denumire pierdută în ETL ...................... 256
    stare: INREGISTRAT → unknown .................. 783.292
    localități rămase doar în ETL ................. 188.750
    firme Galați: set derivat 17.911 / ETL 17.908

Trei probleme blocante pentru integrarea reală:
    B1. ETL-ul nu mapează `stare` (783.292 de firme ajung `unknown`);
    B2. ETL-ul pierde ori schimbă localitatea și denumirea;
    B3. ETL-ul calculează `marja_net` acolo unde contractul cere `null`.


3. IMPACT PE QA
---------------

- Contractul de testat (L2) trebuie extins: câmpuri noi, `cod_caen` ca text,
  `stare_sursa`, `sursa_bilant`.
- Verificarea D3 devine mai strictă: în output nu are voie să apară cod CAEN cu
  3 cifre, iar `caen_diviziune` trebuie să fie exact primele 2 cifre.
- D3b (versiune CAEN): de adăugat verificarea `afectata_rev3` — 29 de diviziuni
  marcate în agregatul 2025.
- D5 (`null` vs `0`): test dedicat pentru `marja_net = null` când CA ≤ 0;
  cele 403 de rânduri din ETL sunt exact acest caz → defect pentru backend.
- D1–D10: de adăugat verificări pentru `valoare_suspecta`, `esantion_mic` și
  pentru outlierul 42443305.
- D10 (date personale): în identificarea 2025 există 7 plătitori marcați PF.
  De confirmat că niciun nume de persoană nu ajunge în output.
- Exemplul de defect din manualul QA citează `date/output/top_firme.csv`, fișier
  care nu există; numele reale sunt cele din punctul 1.2.
- L4/L5: nicio schimbare de interfață încă; datele reale aduc însă cazuri noi
  (CA negativă, marjă null) care nu sunt acoperite de testele UI actuale.


4. IMPACT PE FRONTEND
---------------------

- `sector` trebuie derivat din `domeniu` (diviziune, 2 cifre), nu din clasa CAEN:
  realul are 88 de diviziuni, demo are 6 domenii; UI-ul trebuie să suporte liste
  lungi (sortare, filtrare, legendă).
- Cifra de afaceri poate fi negativă → `marja_net` null → ecranul trebuie să
  afișeze „Indisponibil”, nu un procent.
- Galați 2025 vs 2024: profitul județului sare de la 0,63 la 2,49 mld. lei doar
  pentru că Liberty (CUI 1639739) nu are bilanț pe 2025. Pentru grafice se
  folosește nivelul `judet_galati_fara_liberty` (2,25 → 2,49 mld.), iar diferența
  trebuie explicată în interfață/raport.
- `stare_sursa` și `sursa_bilant` sunt singurele câmpuri de trasabilitate
  disponibile în livrabile; de afișat în detaliile firmei dacă vrem lanțul
  UI → CSV → sursă.


5. RISCURI DE URMĂRIT
---------------------

- Linkul arhivei expiră ~31.12.2026; după expirare nu se pot regenera seriile
  fără o arhivă nouă de la T.
- Identificarea e din 2026: anii vechi sunt subestimați ca număr de firme (lipsesc
  10,9% în 2020, 2,4% în 2024) și 15,8% dintre firmele din 2020 nu au nume.
- 2025 amestecă CAEN Rev.2 și Rev.3: comparații sigure doar pe diviziune și nu
  pentru 45, 46, 47, 95.
- `stare` depinde de tabelul de mapare E2, încă nelivrat: backend-ul nu poate
  finaliza importul real.
- E4 (INS) și E5 (`indicator_local`) lipsesc; scorul de oportunitate rămâne
  provizoriu.


6. ACȚIUNI RECOMANDATE (ÎN ORDINE)
----------------------------------

1. QA → backend: deschide 3 defecte pe B1, B2, B3 din validarea ETL.
2. QA → data-analysis: confirmă că output-urile nu conțin date personale (7 PF).
3. QA: actualizează contractul L2 și verificările D3/D3b/D5 cu câmpurile noi.
4. Frontend: pregătește UI pentru CA negativă, marjă null, multe diviziuni și
   varianta Galați fără Liberty.
5. Data-analysis: anunță când E2 livrează tabelul `stare_sursa` → `stare` și
   când vine o arhivă nouă (înainte de 31.12).
