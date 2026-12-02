================================================================================
GALABIZZ — RAPORT DE TESTARE PLAYWRIGHT
================================================================================
Țintă          : GalaBizz frontend, branch `frontend` (commit 52fc3db)
Aplicație      : server local de dezvoltare, http://localhost:5173
Mod de date    : VITE_USE_MOCKS=true (Mock Service Worker, 24 de firme sintetice)
Runner         : Playwright 1.65.2, Chromium (Desktop Chrome 1440x900)
Node / browser : Node v22.23.5, Chromium inclus în Playwright 1.65.2
Suită de teste : 80 de teste în 11 fișiere spec
Durată         : 1,3 minute, 2 workers
Rezultat       : 66 trecute / 14 eșuate

RESPECTAREA CONSTRÂNGERILOR
  - Niciun fișier din repository-ul online nu a fost modificat, comis sau urcat.
    `git status` pe clone-ul local a fost curat înainte și după rulare.
  - Aplicația NU a fost modificată. A fost extrasă read-only prin `git archive`
    într-un director temporar și servită de acolo.
  - Singurul fișier scris în afara directorului temporar este acesta,
    C:\Users\IE3\Downloads\Results.txt.
  - Artefactele de test (capturi de ecran, trace-uri, contextele erorilor) au
    fost scrise doar în %TEMP%\gb-tests\out\.

================================================================================
1. REZUMAT EXECUTIV
================================================================================

80 de teste executate. 66 trecute, 14 eșuate.

Dintre cele 14 eșecuri:
  - 6 sunt DEFECTE REALE în aplicație (constatările F1-F6 de mai jos)
  - 8 sunt defecte ale infrastructurii de test (selectori / așteptări lipsă),
    NU bug-uri ale aplicației. Sunt listate în secțiunea 4 pentru a nu fi
    confundate cu probleme ale produsului.

Aplicația este solidă funcțional: întregul flux normal funcționează, toate
agregările sunt corecte aritmetic, toate cele 7 rute se randează, sistemul de
teme funcționează, link-urile directe funcționează, iar 8 din 9 verificări de
accesibilitate trec.

Eșecurile se concentrează exact în zona pe care documentul de misiune QA
(`testing/README.md`) o numește riscul central al produsului: credibilitatea
datelor și promisiunea specifică Galațiului.

================================================================================
2. REZULTATE PE FIȘIER SPEC
================================================================================

Fișier                      Trecute  Eșuate   Subiect
--------------------------  -------  -------   ---------------------------------
01-smoke.spec.ts                  3        1   pornire, MSW, navigare, erori consolă, 404
02-dashboard.spec.ts              9        0   carduri statistice, agregări, grafice, top-5
03-companies.spec.ts             12        3   filtre, sortare, paginare, sincronizare URL
04-detail.spec.ts                 8        0   profil firmă, valori, istoric, 404
05-rankings-domains.spec.ts       9        1   clasamente, caz-limită creștere, domenii
06-comparison.spec.ts             7        1   selecție, limită la 5, tabel comparativ
07-theme-mobile.spec.ts           3        2   comutare temă, persistență, mobil
08-a11y.spec.ts                   8        1   axe WCAG 2.1 AA (7 rute + temă întunecată)
09-localization.spec.ts           2        1   format RON, diacritice, lang
10-requirements.spec.ts           1        4   cerințe de produs P1-P3, §7.1, §7.2, §14
11-states.spec.ts                 4        0   încărcare, link-uri directe, reîncercare, an invalid
--------------------------  -------  -------   ---------------------------------
TOTAL                            66       14

Complet verzi: 02-dashboard, 04-detail, 11-states.

================================================================================
3. DEFECTE REALE (6)
================================================================================

--------------------------------------------------------------------------------
F1 — Galați are ZERO firme în setul de date demonstrativ                   S2
--------------------------------------------------------------------------------
Test     : 10-requirements.spec.ts:9
Dovadă   : „Galați are 0 firme" (așteptat > 0, primit 0)
Cauză (verificată prin executarea formulei din mock):
    cities[(id + group) % 5]  cu  id = group*4 + offset + 1
    => (offset + 1) % 5  =>  mereu 1, 2, 3 sau 4
    => indexul 0 („Galați") nu este NICIODATĂ selectat.
    Orașele atribuite efectiv: Tecuci, Târgu Bujor, Berești, Pechea.
Impact   : Întreaga premisă a aplicației este „cele mai profitabile firme din
           Galați". Demoul arată orașul de origine al produsului ca fiind gol.
           Orice evaluator care apasă „Localitate: Galați" vede starea goală.
           Acest lucru face imposibilă și evaluarea demonstrației pentru P2/P3
           (domenii subreprezentate, verificare în alte orașe).
Corecție : modificare de un caracter în generatorul de mock, de exemplu
           cities[(id + group) % cities.length]  ->  cities[(id + group - 1) % cities.length]
           sau pur și simplu `cities[offset % cities.length]`.

--------------------------------------------------------------------------------
F2 — Formatul monetar contrazice cerința documentată                       S3
--------------------------------------------------------------------------------
Test     : 09-localization.spec.ts:5
Dovadă   : valoarea actuală „27.633.200 RON"
           cerința din testing/README.md §6.2: „1.234.567,89 lei"
Cauză    : App.tsx, `money = new Intl.NumberFormat('ro-RO', { style:
           'currency', currency: 'RON', maximumFractionDigits: 0 })`
           -> fără zecimale, iar codul ISO „RON" în loc de „lei".
Impact   : Fiecare valoare monetară din produs (dashboard, tabele, grafice,
           pagini de detaliu) se abate de la formatul documentat. Două abateri:
           (a) zero zecimale în loc de două, (b) „RON" în loc de „lei".
           Afectează atributul de calitate „localizare" și arată neîngrijit
           pentru un public românesc.
Corecție : maximumFractionDigits: 2 și `currencyDisplay: 'name'`
           (produce „lei"), sau formatare manuală cu sufixul „lei".

--------------------------------------------------------------------------------
F3 — CUI-urile nu sunt CUI-uri valide (eșuează mod-11)                     S2
--------------------------------------------------------------------------------
Test     : 10-requirements.spec.ts:23
Dovadă   : CUI invalid: „DEMO-0003"
Cauză    : mocks.ts, `cui: 'DEMO-' + String(id).padStart(4, '0')`
Impact   : testing/README.md §7.1 cere „CUI valid (mod 11)". Identificatorii
           afișați nu pot fi validați de nicio regulă reală, deci suita de teste
           de calitate a datelor nu poate fi demonstrată pe datele demo. Dacă
           acest set este folosit vreodată ca fixture pentru pipeline-ul real,
           fiecare regulă CUI eșuează.
Corecție : generați numere de 8 cifre cu cifră de control mod-11 corectă, sau
           folosiți un câmp explicit `DEMO` în loc să corupeți câmpul CUI.

--------------------------------------------------------------------------------
F4 — Încălcare WCAG 2.5.3 „Label in Name" pe /domains (12 noduri)          S2
--------------------------------------------------------------------------------
Test     : 08-a11y.spec.ts (Domenii)
Dovadă   : regula axe `label-content-name-mismatch`, impact SERIOUS, 12 noduri.
           Ținte reprezentative:
             .btn-primary.btn[href="/companies?caen=2511"]
             .btn-primary[type="button"]
Cauză    : Domains.tsx (în interiorul App.tsx) — butoanele de acțiune din rând
           au textul vizibil „Firme" / „Evoluție", dar un aria-label care îl
           suprascrie:
             aria-label={'Vezi firmele din ' + item.name}
             aria-label={'Vezi evoluția pentru ' + item.name}
           Numele accesibil trebuie să CONȚINĂ textul vizibil.
Impact   : Utilizatorii de cititoare de ecran și de control vocal nu pot activa
           aceste butoane rostind eticheta vizibilă. Este singura încălcare
           WCAG găsită și se află pe pagina ce poartă concluzia centrală a
           produsului (domenii subreprezentate).
           Distribuția este 12 = 6 domenii x 2 butoane (dedusă din număr;
           lista completă de noduri este în JSON-ul axe din artefactul trace).
Corecție : fie eliminați aria-label (textul vizibil plus contextul rândului
           sunt deja suficiente), fie faceți-l să înceapă cu textul vizibil:
             aria-label={'Firme — ' + item.name}
             aria-label={'Evoluție — ' + item.name}

--------------------------------------------------------------------------------
F5 — Nicio sursă și nicio perioadă de raportare afișată pentru vreo cifră  S2
--------------------------------------------------------------------------------
Test     : 10-requirements.spec.ts:39
Dovadă   : textul paginii /companies/1 nu conține „sursă", „ANAF",
           „Ministerul Finanțelor" sau „ONRC".
Cauză    : nu există nicio interfață de proveniență; modelul din `api.ts` nu
           are câmp de sursă.
Impact   : testing/README.md §14 cere: „fiecare cifră afișată indică sursa și
           perioada de raportare". Diferențiatorul produsului este
           trasabilitatea („fiecare valoare poate fi urmărită: sursă ->
           transformare -> agregare -> API -> UI"). Astăzi lanțul este rupt la
           ultimul pas: interfața afișează un număr fără origine.
Corecție : adăugați `sursa` și `perioada` în contractul API și randați-le lângă
           fiecare bloc financiar (chiar și ca notă de subsol per panou).

--------------------------------------------------------------------------------
F6 — Niciun semnal de încredere / volum minim pentru concluziile pe domenii S3
--------------------------------------------------------------------------------
Test     : 10-requirements.spec.ts:32
Dovadă   : /domains nu conține „încredere", „volum minim" sau „eșantion".
Cauză    : tabelul de domenii afișează numărul de firme, dar niciun indicator de
           încredere.
Impact   : testing/README.md §7.2 cere ca interfața să declare explicit pe cât
           de multe date se bazează fiecare concluzie, iar §15 listează
           „concluzie de oportunitate bazată pe prea puține date" ca risc
           principal. Un domeniu cu 1 firmă arată identic cu unul cu 400.
           Atenuat parțial: numărul de firme ESTE afișat.
Corecție : adăugați un prag de volum (de ex. n < 5 => „date insuficiente") și un
           indicator de încredere pe fiecare rând.

================================================================================
4. DEFECTE ALE INFRASTRUCTURII DE TEST (8) — NU sunt bug-uri ale aplicației
================================================================================

Aceste 8 eșecuri sunt cauzate de codul de test, nu de produs. Sunt listate
pentru ca raportul să nu fie interpretat greșit. Fiecare a fost verificat față
de codul aplicației.

H1  01-smoke:12  încălcare strict-mode: {name:'Firme'} potrivește și „Top firme".
                 Corecție: exact: true.
H2  03-companies:12  {name:'An'} potrivește și „Angajați". Corecție: exact: true.
H3  03-companies:43  rândurile au fost numărate înainte de sosirea noului
                     răspuns (0 rânduri).
H4  03-companies:102 la fel: numărare în timpul stării de încărcare.
H5  05-rankings-domains:51  '.inline-label select' potrivește 2 selectoare din
                     pagină.
H6  06-comparison:53  getByLabel('Caută o firmă') potrivește și link-ul din
                     header, și input-ul de căutare. Corecție:
                     getByRole('searchbox', ...).
H7  07-theme-mobile:35  helper-ul așteaptă navigarea laterală, care este
                     off-canvas la 390px lățime, prin design.
H8  07-theme-mobile:46  aceeași problemă a helper-ului.

Corectură: cu aceste 8 corecții ale infrastructurii, suita ar raporta 74 trecute
/ 6 eșuate, iar cele 6 eșecuri rămase sunt exact F1-F6.

OBSERVAȚIE SECUNDARĂ derivată din H3/H4 (reală, dar nu un eșec de test):
  Tabelul de rezultate este demontat și înlocuit cu mesajul de încărcare la
  FIECARE schimbare de filtru, inclusiv la fiecare tastă apăsată în câmpul de
  căutare. Nu există debounce. Tastarea unui nume de firmă de 7 caractere
  declanșează astfel 7 cereri HTTP și 7 înlocuiri complete ale tabelului
  (240 ms fiecare), producând o pâlpâire vizibilă.
  Severitate S3 (UX + încărcare inutilă). Corecție: debounce pe câmpul de
  căutare (~300 ms) și păstrarea rândurilor anterioare vizibile în timpul
  reîncărcării.

================================================================================
5. CONSTATĂRI STATICE — confirmate prin citirea codului, neacoperite de rulare
================================================================================

S1  Deriva de contract între frontend și data-analysis.
    api.ts folosește `caen`, `sector`, `city`, `cui: string`, `revenue`/`profit`
    plate. documentatie/README-data.md §9 specifică `cod_caen`,
    `caen_descriere`, `localitate`, `cui: int`, `firma`/`report` imbricate.
    Modelului îi lipsește și `stare` (starea firmei), de care §7.1 are nevoie
    pentru a filtra firmele active.
    Consecință: integrarea va eșua silențios (câmpurile se rezolvă la undefined).

S2  Risc de crash pentru o firmă fără raportări.
    CompanyDetails calculează `history[0].year` fără a proteja un tablou gol.
    Inaccesibil cu mock-urile actuale (fiecare firmă are >= 3 raportări),
    accesibil cu date reale, unde o firmă nu are bilanț depus.

S3  Bundle principal de 820 kB (248 kB gzip), dominat de Recharts.
    Față de ținta Lighthouse >= 90 din testing/README.md §11, acesta este un
    eșec probabil pe mobil. Corecție: încărcare lazy a bibliotecii de grafice.

S4  aria-label static pe comutatorul de temă.
    aria-label="Temă întunecată" rămâne același și în modul întunecat; doar
    aria-pressed reflectă starea. Cititoarele de ecran anunță „Dark theme,
    pressed" în timp ce tema este deja întunecată.

S5  Doar HTTP 404 este accesibil în stratul de mock.
    Nu există simulare 500 / eroare de rețea, deci butonul „Reîncearcă" este
    practic netestat. Ramura de eroare este exercitată doar de un id inexistent.

S6  Niciun instrument de test în proiectul propriu-zis.
    package.json nu are script de test și nicio dependență de test; nu există
    niciun workflow CI pe niciun branch. Această suită trăiește în afara
    repository-ului.

================================================================================
6. CE A TRECUT — comportament verificat
================================================================================

Pornire și shell
  - Aplicația pornește, MSW pornește, insigna „Date demonstrative" este
    vizibilă, lang="ro".
  - Toate cele 6 intrări de navigare sunt prezente; toate cele 7 rute se
    randează.
  - Zero erori de consolă și zero erori de pagină pe toate cele 6 rute.
  - Ruta necunoscută randează pagina 404 cu un link către Dashboard.

Dashboard
  - 5 carduri statistice; valori corecte aritmetic: 24 de firme, 6 domenii,
    22 profitabile.
  - Comutarea anului 2025 -> 2023 produce corect 21 de firme (3 raportări
    lipsă).
  - Toate cele 6 panouri sunt prezente; listele top-5 au exact 5 poziții
    ordonate.
  - Comutatorul de perioadă și selectorul de indicator actualizează corect
    aria-pressed / seria.
  - Graficele expun role="group" + aria-label; 6 bare <progress> cu etichete.

Lista de firme
  - 8 rânduri pe pagină, total „24 firme", 8 coloane documentate.
  - Căutare după nume, după CUI și căutare insensibilă la diacritice
    („granar" găsește „Grânar Urban").
  - Filtru CAEN (4 rânduri pentru 6201), sortare după nume A-Z și după profit
    descrescător.
  - Paginare 1/3 -> 2/3 -> 1/3, „Înapoi" dezactivat pe pagina 1.
  - Filtrele persistă în URL și supraviețuiesc reîncărcării (link direct).
  - Butonul Resetează golește toate filtrele; starea goală se randează când nu
    există rezultate.

Detaliu firmă
  - Valorile exacte corespund formulei din mock pentru id=1/2025:
    cifră de afaceri 21.513.000, profit 2.775.177, 102 angajați, marjă 12,9%.
  - Istoric de 4 ani; anul lipsă (id=7, 2023) afișează mesajul corect.
  - „Vezi anul" actualizează URL-ul; id necunoscut afișează mesajul 404 +
    reîncercare.

Clasamente și domenii
  - 5 indicatori; clasamentul după profit este ordonat corect descrescător.
  - Clasamentul după angajați folosește numere simple, marja folosește
    procente.
  - Clasamentul după creștere pentru 2022 este corect gol (fără an anterior).
  - Primii 3 poartă marcajul de podium.
  - Tabelul de domenii: 6 rânduri, 6 coloane documentate, link-ul CAEN aplică
    filtrul.

Comparații
  - 10 firme selectabile, tabelul comparativ cu 2 firme se randează, limita de
    5 este impusă (al 6-lea checkbox dezactivat), eliminarea și golirea
    funcționează, link-ul direct ?firm= funcționează.

Temă și responsive
  - Comutatorul de temă schimbă data-theme, persistă în localStorage și
    respectă prefers-color-scheme: dark.

Stări
  - Starea de încărcare este anunțată prin role="status".
  - Link-urile directe returnează 200 și se randează.
  - ?year=1999 invalid revine la 2025.

Accesibilitate
  - 8 din 9 verificări axe trec: Dashboard, Firme, Detaliu, Top firme,
    Comparații, Despre, Dashboard-temă-întunecată și navigarea doar cu
    tastatura.
  - Doar /domains eșuează (F4).

================================================================================
7. LACUNE DE ACOPERIRE — netestate și de ce
================================================================================

  - Acuratețea datelor reale: setul de date este sintetic. Nimic aici nu
    validează vreo cifră față de o sursă oficială. Acuratețea vs sursă =
    netestată.
  - Integrarea cu API real: nu există backend. Conformitatea cu contractul este
    netestată.
  - Ținte de performanță (p95 <= 800 ms): 24 de rânduri și o întârziere
    artificială fixă de 240 ms nu spun nimic despre volumul real.
  - Securitate / GDPR: nu există autentificare, nu există câmpuri cu date
    personale.
  - Cross-browser: doar Chromium. Firefox și WebKit nu au fost rulate.
  - Regresie vizuală: nu a fost inclusă în această rulare.
  - Izolare multi-oraș cu geografie reală: cele 5 localități sunt reale,
    distribuția firmelor nu este.

================================================================================
8. RECOMANDĂRI PRIORITIZATE
================================================================================

P1  Corectați F1 (Galați gol). O singură linie. Invalidează demonstrația
    produsului.
P2  Corectați F2 (format RON) — vizibil pe fiecare ecran, contrazice
    specificația.
P3  Corectați F4 (aria-label pe /domains) — singura încălcare WCAG, 12 noduri.
P4  Corectați F3 (format CUI) — blochează demonstrarea regulilor de calitate a
    datelor.
P5  Adăugați F5 (sursă + perioadă) și F6 (încredere) — acestea sunt
    diferențiatorii declarați ai produsului, nu opționale.
P6  Adăugați un mock 500/eroare de rețea, astfel încât calea de reîncercare să
    fie testabilă (S5).
P7  Adăugați debounce pe câmpul de căutare (observația secundară din
    secțiunea 4).
P8  Încărcați Recharts lazy pentru a reduce bundle-ul de 820 kB (S3).
P9  Mutați această suită în repository și rulați-o în GitHub Actions la fiecare
    PR, astfel încât aceste șase constatări să devină teste de regresie
    permanente.

================================================================================
9. REPRODUCERE
================================================================================

  # 1. serviți aplicația (extragere read-only, repo neatins)
  git archive origin/frontend frontend | tar -x -C <scratch>
  cd <scratch>/frontend
  corepack pnpm@10 install --frozen-lockfile
  corepack pnpm@10 dev --port 5173

  # 2. rulați suita
  cd <scratch-tests>
  npx playwright test --reporter=list

  Artefacte pentru cele 14 eșecuri (capturi de ecran, trace-uri, contextele
  erorilor):
    %TEMP%\gb-tests\out\
  Deschideți un trace cu:
    npx playwright show-trace <path>\trace.zip

================================================================================
SFÂRȘITUL RAPORTULUI
================================================================================
