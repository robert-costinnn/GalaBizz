================================================================================
GALABIZZ — RAPORT PRIVIND PUNCTELE SLABE ALE CODULUI BACKEND-ETL
================================================================================
Branch analizat : backend-etl @ 65ec8e5 ("feat(etl): pipeline MF->DB functional")
Repository      : robert-costinnn/GalaBizz
Domeniu acoperit: backend/app/**  +  backend/tests/**  +  backend/docs/**
Data            : rulare 2026
Metodă          : citire statică a fiecărui fișier sursă, plus execuția directă a
                  modulelor pure (normalizers, validators, caen, readers) într-un
                  interpretor izolat, pentru a confirma comportamentul

RESPECTAREA CONSTRÂNGERILOR
  - Repository-ul online NU a fost modificat: niciun commit, niciun push, nicio
    schimbare de branch.
  - Codul a fost citit prin `git show origin/backend-etl:<path>`; modulele pure au
    fost executate trimițând conținutul fișierului către un interpretor Python
    (niciun fișier scris, niciun virtualenv creat, niciun pachet instalat).

================================================================================
1. REZUMAT EXECUTIV
================================================================================

ETL-ul este cu mult peste nivelul obișnuit al unui proiect de student: citire CSV
în streaming, aritmetică Decimal pentru bani, calcul defensiv al ratelor, un
raport de calitate real, upsert idempotent în PostgreSQL și o suită pytest
veritabilă, cu fixture-uri.

Slăbiciunea lui nu este neglijența — este că **codul este încrezător exact acolo
unde ar trebui să fie suspicios**. Fiecare risc documentat (ambiguitatea unității,
CAEN Rev.2/Rev.3, SIRUTA, encoding) este recunoscut în comentarii și apoi tratat
printr-o euristică ce eșuează silențios, în loc să eșueze zgomotos.

Constatări: 31 în total

    S1 — Blocant (corupe cifrele publicate sau rupe contractul de date)  :  5
    S2 — Serios (date greșite în cazuri specifice, sau risc documentat
         fără nicio protecție)                                           : 12
    S3 — Moderat (robustețe, trasabilitate, mentenabilitate)             : 14

Verificate prin execuție (nu doar prin citire): 7 constatări
    B1, B2, C1, C2, C7, D1 și maparea diviziunii CAEN

Cea mai periculoasă constatare este **B1**: `parse_decimal("1234.567")` returnează
`1234.567` în loc de `1234567` — o eroare silențioasă de factor 1000 pe orice
sursă care folosește punctul ca separator de mii cu un grup inițial de patru
cifre. A doua este **B2**: un cod CAEN trunchiat este completat cu zerouri până
devine un *alt* cod valid, astfel încât firma este încadrată în sectorul
economic greșit, fără niciun avertisment.

================================================================================
2. DOCUMENTE ANALIZATE ȘI CE SUSȚIN
================================================================================

Fiecare slăbiciune de mai jos este atribuită documentului a cărui promisiune este
încălcată de cod.

D1  backend/docs/etl.md
    Susține: 6 reguli explicite (un CUI = o firmă; lipsa de date = null, niciodată
    0; CUI invalid respins cu dovadă; indicatori derivați defensivi; diviziunea
    CAEN ca nivel sigur de comparație; upsert idempotent cu --db), o structură
    definită a raportului de calitate și o listă de „limitări cunoscute”.

D2  backend/docs/api-contract.md
    Susține: 7 endpoint-uri REST sub /api/v1, payload-uri camelCase, `id` = CUI,
    `sort` restricționat la o listă albă, cu 400 la încălcare, și `confidence` +
    `companiesCount` obligatorii pe /opportunities.

D3  backend/app/etl/normalizers.py (docstring de modul)
    Susține: „orice token necunoscut devine None” (nu inventează niciodată valori);
    CUI ca întreg, fără prefix RO, validat cu cifra de control; CAEN „păstrăm
    codul din sursă”; localitate „normalizate la nomenclatorul INS”.

D4  backend/app/etl/pipeline.py (docstring de modul)
    Susține: un CUI = o firmă = o intrare; lipsă = None, niciodată zero; sume în
    RON „așa cum vin din sursă (unitatea se confirmă în E1)”; fiecare cifră
    trasabilă sursă -> rând -> fișier de output.

D5  backend/app/etl/readers.py (docstring de modul)
    Susține: în loc să presupunem separator/encoding/header, „le detectăm și le
    raportăm” — astfel încât E1 (validarea surselor) devine reproductibilă.

D6  backend/app/etl/caen.py (docstring de modul)
    Susține: pentru că bilanțurile din 2025 amestecă CAEN Rev.2 cu Rev.3,
    comparațiile sigure se fac la nivel de diviziune (2 cifre), nu de clasă
    (4 cifre).

D7  backend/app/etl/validators.py (docstring de modul)
    Susține: fiecare regulă returnează un motiv, nu doar True/False, astfel încât
    raportul de calitate să poată explica *de ce* un rând a fost respins.

D8  data-analysis/documentatie/surse.md
    Susține: I13 = cifra de afaceri netă, I18 = profit net, I19 = pierdere netă,
    I20 = număr mediu de salariați; unitatea (RON vs mii RON) este încă de
    confirmat; bilanțurile din 2025 amestecă CAEN Rev.2 și Rev.3.

D9  data-analysis/documentatie/README-data.md (§7, §9, §10)
    Susține: `marja_net = profit_net / cifra_afaceri` cu condiția
    `cifra_afaceri > 0`; `cui` este cheia primară; snake_case; lipsă = null.

D10 testing/README.md (§5, §7.1, §7.2, §10.2)
    Susține: acuratețe >= 99,5% față de sursa oficială; „toate înregistrările din
    fișierul sursă sunt contorizate, zero pierderi neexplicate”; trasabilitate
    100%; reconcilierea totalurilor.

================================================================================
3. S1 — CONSTATĂRI BLOCANTE
================================================================================

--------------------------------------------------------------------------------
B1 — Eroare silențioasă de factor 1000 la parsarea zecimalelor              S1
--------------------------------------------------------------------------------
Document : D3 (docstring normalizers.py: „nu inventează valori”)
Fișier   : backend/app/etl/normalizers.py :: parse_decimal()
Afirmație: Tokenii necunoscuți devin None; parserul nu inventează niciodată o
           valoare.
Realitate: Euristica pentru punctul-ca-separator-de-mii unește grupurile doar
           când grupul inițial are <= 3 cifre. Cu un grup inițial de 4 cifre,
           punctul este tratat ca separator zecimal.

           VERIFICAT PRIN EXECUȚIE:
               parse_decimal('1.234')      -> Decimal('1234')        corect
               parse_decimal('12.345')     -> Decimal('12345')       corect
               parse_decimal('1.234.567')  -> Decimal('1234567')     corect
               parse_decimal('1234.567')   -> Decimal('1234.567')    GREȘIT
                                                                     (ar trebui 1234567)

Impact   : Orice sursă care folosește punctul ca separator de mii cu un grup
           inițial de patru cifre produce cifre de afaceri și profituri de 1000
           de ori mai mici. Pentru că valoarea este un Decimal valid, niciun
           validator nu se declanșează, nicio anomalie nu este contorizată și
           rândul este publicat. Aceasta încalcă direct ținta de acuratețe de
           99,5% (D10 §5) și este nedetectabilă în aval.
Corecție : 1. Nu deduce separatorul dintr-un singur token. Parsează mai întâi
              întreaga coloană, calculează distribuția lungimilor grupurilor și
              decide o singură dată per coloană (o coloană este fie în format
              românesc, fie cu punct-ca-separator-de-mii, niciodată amestecat).
           2. Adaugă un parametru explicit `decimal_format` la parse_decimal și
              setează-l per fișier sursă în profilul cititorului (care înregistrează
              deja encoding și separator — adaugă acolo și formatul numeric).
           3. Când un token este ambiguu (exact un punct, 3 cifre după el, 4+
              cifre înainte), returnează None și contorizează-l ca
              `format_ambiguu` în raportul de calitate, în loc să ghicești.
           4. Adaugă un test de regresie cu '1234.567' și '12.345.678'.

--------------------------------------------------------------------------------
B2 — Codurile CAEN trunchiate sunt completate cu zerouri într-un alt sector
     valid                                                                   S1
--------------------------------------------------------------------------------
Document : D3 („CAEN: păstrăm codul din sursă”) și D6 (diviziunea este nivelul
           sigur de comparație)
Fișier   : backend/app/etl/normalizers.py :: normalize_caen(), caen_division()
           backend/app/etl/caen.py :: section_for_division()
Afirmație: Codul CAEN din sursă este păstrat; comparațiile se fac la nivel de
           diviziune.
Realitate: Codurile scurte sunt completate cu zerouri la STÂNGA, ceea ce
           schimbă diviziunea.

           VERIFICAT PRIN EXECUȚIE:
               normalize_caen('251')  -> '0251'  -> diviziune '02' -> secțiune 'A'
                                                     (Agricultură, silvicultură)
               normalize_caen('25')   -> '0025'  -> diviziune '00' -> secțiune None
               normalize_caen('2510') -> '2510'  -> diviziune '25' -> secțiune 'C'
                                                     (Industria prelucrătoare)

Impact   : O citire trunchiată a CAEN 2510 (construcții metalice, diviziunea 25,
           industria prelucrătoare) este încadrată la diviziunea 02 (agricultură).
           Firma apare în sectorul greșit în fiecare agregare pe domenii, în
           dashboard și în analiza de oportunitate. Un cod de 2 cifre produce
           diviziunea '00', care nu se rezolvă la nicio secțiune și niciun
           domeniu — firma dispare silențios din statisticile pe domenii, dar
           continuă să conteze în totaluri, astfel încât sumele pe sectoare nu se
           mai reconciliază.
Corecție : 1. Respinge orice CAEN care nu are exact 4 cifre: returnează None și
              contorizează-l ca `caen_lungime_invalida`.
           2. Nu completa niciodată cu zerouri. Completarea fabrică un cod care
              există în nomenclator, dar înseamnă altceva — cea mai rea reparație
              posibilă.
           3. Validează față de lista oficială CAEN (INS `caen-clase-rev2` pe
              data.gov.ro) și contorizează `caen_inexistent`.
           4. Tratează diviziunea '00' ca invalidă, nu ca „necunoscută, dar
              acceptabilă”.

--------------------------------------------------------------------------------
B3 — Numărul de rânduri este înregistrat, dar niciodată reconciliat          S1
--------------------------------------------------------------------------------
Document : D1 (regula 3: rândurile respinse păstrează dovada) și D10 §7.1
           („toate înregistrările din fișierul sursă sunt contorizate, zero
           pierderi neexplicate”)
Fișier   : backend/app/etl/pipeline.py :: read_bilanturi(), finalize()
Afirmație: Raportul de calitate este artefactul QA care demonstrează că nu s-a
           pierdut nimic.
Realitate: `citite`, `respingeri` și `duplicate` sunt populate independent, dar
           codul nu verifică niciodată
               bilant_linii == acceptate + respinse + duplicate
           iar raportul nu are niciun câmp care să spună dacă identitatea este
           respectată.

Impact   : Raportul *pare* complet — are toate contoarele — dar nu poate
           demonstra completitudinea. Un bug în cititor (de exemplu o linie
           sărită, un generator trunchiat, un `limit` aplicat la mijlocul
           fișierului) produce un raport plauzibil pe interior și greșit pe
           exterior. Acesta este exact modul de eșec pe care documentul QA îl
           interzice.
Corecție : 1. Adaugă în QualityReport:
               "reconciliere_randuri": {
                   "citite": n, "acceptate": a, "respinse": r,
                   "duplicate": d, "diferenta": n - (a + r + d), "ok": bool
               }
           2. Ridică o excepție (sau, la minimum, emite un avertisment blocant)
              când `ok` este fals.
           3. Adaugă un test care verifică identitatea pe fixture.
           4. Fă la fel și la nivel de valori: suma cifrei de afaceri acceptate +
              suma cifrei de afaceri respinse trebuie să egaleze totalul coloanei
              din sursă.

--------------------------------------------------------------------------------
B4 — profit_net = I18 − I19 presupune că I18 este profit brut                 S1
--------------------------------------------------------------------------------
Document : D8 (surse.md: „I18 = profit net · I19 = pierdere netă”)
           D4 (docstring pipeline: sumele „așa cum vin din sursă”)
Fișier   : backend/app/etl/pipeline.py :: read_bilanturi()
Afirmație: I18 este profit net, I19 este pierdere netă.
Realitate: Codul calculează `profit_net = profit - pierdere` și numește câmpul
           intermediar `profit_net_brut` — adică tratează I18 ca o valoare BRUTĂ
           de profit. Asta contrazice documentul sursă, care etichetează I18 ca
           profit net.

Impact   : Dacă I18 este deja net (cum afirmă surse.md), atunci pentru orice
           firmă care raportează atât profit, cât și pierdere în același an,
           pierderea este scăzută de două ori, subevaluând profitul. Fiecare
           clasament, marjă și agregare moștenește eroarea. Dacă I18 este într-adevăr
           brut, atunci documentația este greșită și numele câmpului
           `profit_net_brut` este înșelător. În ambele cazuri, unul dintre cele
           două artefacte este incorect — iar ambiguitatea nu este rezolvată
           nicăieri: nici în cod, nici în teste, nici în documentație.
Corecție : 1. Decide semantica în E1 și înregistrează decizia în docs/etl.md,
              împreună cu rândurile-egantion care o justifică.
           2. Redenumește câmpurile conform deciziei (`i18_brut` / `i18_net`).
           3. Adaugă un fixture în care I18 > 0 și I19 > 0 și verifică explicit
              cifra netă așteptată.
           4. Emite un avertisment când ambele sunt nenule, deoarece acesta este
              singurul caz în care interpretarea contează.

--------------------------------------------------------------------------------
B5 — Contractul API documentat are zero implementare                        S1
--------------------------------------------------------------------------------
Document : D2 (api-contract.md: 7 endpoint-uri, camelCase, id = CUI, listă albă
           pentru sort cu 400, confidence/companiesCount obligatorii)
Fișier   : backend/app/main.py (doar /health), backend/app/etl/pipeline.py
           :: record_to_json() (snake_case)
Afirmație: Există un contract REST v1 pentru frontend și pentru teste.
Realitate: `grep '@app.get|@router.get'` pe întreg branch-ul returnează exact o
           rută: /health. ETL-ul emite chei snake_case (`cod_caen`, `profit_net`,
           `marja_net`), în timp ce contractul specifică camelCase (`caenCode`,
           `netProfit`, `netMargin`) și `id` = CUI.

Impact   : Frontend-ul nu se poate integra. Documentul de contract este în acest
           moment specificația unui lucru care nu există, ceea ce este mai rău
           decât absența unui document: creează impresia că integrarea este o
           chestiune de configurare.
Corecție : 1. Marchează explicit docs/api-contract.md ca „SPECIFICAȚIE — neimplementată”
              până când routerele există.
           2. Implementează routerele conform contractului, sau generează
              contractul din cod (FastAPI produce deja OpenAPI la /openapi.json —
              fă din acesta singura sursă de adevăr și șterge documentul scris
              manual).
           3. Adaugă un test de contract care compară /openapi.json cu
              așteptările frontend-ului.

================================================================================
4. S2 — CONSTATĂRI SERIOASE
================================================================================

--------------------------------------------------------------------------------
C1 — Nicio limită maximă pentru CUI; un număr de 13 cifre validează ca firmă S2
--------------------------------------------------------------------------------
Document : D3 / D7 („CUI validat cu cifra de control”)
Fișier   : normalizers.py :: parse_cui();  validators.py :: validate_cui()
Realitate: parse_cui acceptă orice șir de cifre. validate_cui verifică doar că
           valoarea are >= 2 cifre. Un CUI real are cel mult 10 cifre.

           VERIFICAT PRIN EXECUȚIE:
               is_valid_cui(1234567890123) -> True      (13 cifre!)
               is_valid_cui(12345678901)   -> False
               is_valid_cui(1590082)       -> True      (OMV Petrom, corect)

Impact   : Un CNP, un număr de telefon sau un câmp concatenat poate trece drept
           identificator de firmă. Pentru că cifra de control se potrivește
           întâmplător pentru unele valori de 13 cifre, rândul este acceptat și
           poluează tabela de firme.
Corecție : Adaugă `if not (2 <= len(str(cui)) <= 10): return "cui_lungime_invalida"`
           în validate_cui, plus un test cu intrări de 11 și 13 cifre.

--------------------------------------------------------------------------------
C2 — Detectarea separatorului poate alege ',' pe un fișier cu '^'             S2
--------------------------------------------------------------------------------
Document : D5 („le detectăm și le raportăm”)
Fișier   : readers.py :: _detect_delimiter()
Realitate: Scorul este `consistență × număr mediu de apariții`. Pe un fișier cu
           2 coloane al cărui câmp text conține virgule, virgula câștigă.

           VERIFICAT PRIN EXECUȚIE:
               header 'CUI^DENUMIRE', rânduri '1000^FIRMA A, B, C, D, E SRL'
               -> separator detectat: ','   (așteptat '^')

           Pe un fișier cu 6 coloane, aceleași date sunt detectate corect, deci
           eșecul este specific fișierelor cu puține coloane și text bogat în
           virgule — exact forma fișierului de identificare (DENUMIRE, LOCALITATE).

Impact   : Parsare catastrofal de greșită: fiecare rând ajunge cu un număr greșit
           de celule, numele sunt trunchiate, iar fallback-ul pozițional citește
           apoi coloanele greșite. Profilul este raportat ca „confirmat”, deci
           validarea E1 pare să fi trecut.
Corecție : 1. Scorează după *consistența numărului de coloane*, nu după numărul
              brut de apariții: pentru fiecare candidat, parsează primele 50 de
              linii și cere același număr de câmpuri pe fiecare linie.
           2. Preferă candidatul care produce numărul așteptat de coloane
              (>= 5 pentru fișierul de bilanț, >= 4 pentru identificare).
           3. Refuză să continui când doi candidați sunt la egalitate — ridică o
              excepție și cere un `--delimiter` explicit.

--------------------------------------------------------------------------------
C3 — Fallback-ul latin-1 nu eșuează niciodată, deci mojibake este raportat ca
     confirmat                                                              S2
--------------------------------------------------------------------------------
Document : D5
Fișier   : readers.py :: _read_head()
Realitate: Lista de candidați este (utf-8, cp1250, latin-1). latin-1 decodează
           orice secvență de octeți fără eroare, deci bucla reușește mereu și
           profilul raportează mereu un encoding concret. Nu există nicio
           verificare de plauzibilitate a textului decodat.
Impact   : Un fișier cp1251 sau cu encoding amestecat este decodat ca latin-1 și
           produce „Galaþi” în loc de „Galați”. Raportul de calitate declară
           encoding-ul ca și cum ar fi fost verificat, iar normalize_judet
           respinge apoi județul ca `judet_nerecunoscut` — simptomul apare
           departe de cauză.
Corecție : 1. Elimină latin-1 din candidații automatici; folosește-l doar când
              este cerut explicit.
           2. După decodare, rulează o verificare de plauzibilitate: numără
              diacriticele românești (ă â î ș ț) și U+FFFD; dacă raportul este
              implauzibil, încearcă următorul candidat.
           3. Înregistrează `encoding_confidence` în profilul fișierului.

--------------------------------------------------------------------------------
C4 — errors="replace" corupe silențios numele, fără niciun contor            S2
--------------------------------------------------------------------------------
Document : D4 („fiecare cifră e trasabilă”)
Fișier   : readers.py :: iter_rows()
Realitate: Fișierul este deschis cu errors="replace". Octeții nedecodabili devin
           U+FFFD, iar rândul continuă. Nimic nu contorizează înlocuirile.
Impact   : Numele firmelor sunt publicate cu caractere de înlocuire. Defectul
           este invizibil în raport și apare doar în interfață.
Corecție : Contorizează aparițiile U+FFFD per fișier; adaugă `caractere_inlocuite`
           în raportul de calitate; avertizează peste un prag; opțional, respinge
           rândurile care conțin U+FFFD în câmpul de nume.

--------------------------------------------------------------------------------
C5 — Deduplicarea păstrează un rând și aruncă datele celuilalt               S2
--------------------------------------------------------------------------------
Document : D1 regula 1 („Duplicatele sunt eliminate păstrând rândul cel mai
           complet”)
Fișier   : pipeline.py :: read_bilanturi(), _richness()
Realitate: `_richness` numără câte dintre 4 câmpuri sunt nenule. Rândul mai
           bogat îl înlocuiește complet pe celălalt; câmpurile prezente doar în
           rândul aruncat se pierd. La egalitate, câștigă arbitrar primul rând.
Impact   : Două depuneri parțiale pentru același CUI (una cu cifra de afaceri,
           una cu angajați) produc o firmă cu doar unul dintre cele două. Raportul
           contorizează un duplicat, dar nu înregistrează că s-a pierdut
           informație.
Corecție : Fuzionează câmp cu câmp, în loc să alegi un câștigător:
               merged = {k: a[k] if a[k] is not None else b[k] for k in fields}
           și contorizează `campuri_recuperate_la_merge` în raport.

--------------------------------------------------------------------------------
C6 — marja_net este calculată pe cifră de afaceri negativă                    S2
--------------------------------------------------------------------------------
Document : D9 („condiție: cifra_afaceri > 0”)
Fișier   : pipeline.py :: _ratio()
Realitate: Protecția este `if divisor == 0: return None`. Numitorii negativi
           trec mai departe.
Impact   : O firmă cu cifră de afaceri negativă primește o marjă cu semnul
           inversat. Valoarea este finită, deci niciun validator nu se declanșează.
Corecție : Schimbă protecția în `if divisor <= 0: return None` pentru marjă și
           profit pe angajat, și contorizează `numitor_nepozitiv` în raport.

--------------------------------------------------------------------------------
C7 — Localitatea nu este normalizată ca majuscule/minuscule; „TECUCI” != „Tecuci” S2
--------------------------------------------------------------------------------
Document : D3 („localitate normalizate la nomenclatorul INS”)
Fișier   : normalizers.py :: normalize_localitate()
Realitate: Funcția elimină prefixele administrative și aplică 7 aliasuri
           hardcodate, apoi returnează `text[:1].upper() + text[1:]`. Asta doar
           capitalizează prima literă; nu transformă restul în minuscule.

           VERIFICAT PRIN EXECUȚIE:
               normalize_localitate('TECUCI') -> 'TECUCI'   (nu 'Tecuci')

Impact   : Gruparea pe localitate produce găleți separate pentru „TECUCI” și
           „Tecuci”. Comparația multi-oraș (diferențiatorul produsului) desparte
           silențios un oraș în două. Docstring-ul recunoaște că SIRUTA nu este
           folosit, dar plierea majusculelor este o corecție de o linie care
           lipsește de asemenea.
Corecție : 1. `return text[:1].upper() + text[1:].lower()` imediat.
           2. Încarcă nomenclatorul SIRUTA (INS `siruta-2025` pe data.gov.ro) și
              potrivește cu ajutorul funcției existente `_key()`; returnează None
              când nu se potrivește și contorizează `localitate_nerecunoscuta`.
           3. Adaugă un test cu 'TECUCI', 'Tecuci', 'Municipiul Tecuci'.

--------------------------------------------------------------------------------
C8 — Firmele insolvente nu sunt contorizate ca inactive                      S2
--------------------------------------------------------------------------------
Document : D10 §7.1 (filtrul „firmă activă” pentru clasamente)
Fișier   : pipeline.py :: finalize()
Realitate: `firme_inactive_sau_radiate` numără doar
           {radiata, suspendata, faliment, lichidare}. `insolventa` — o valoare
           pe care normalizatorul o produce explicit — este exclusă. `unknown`
           este de asemenea exclus și nu este contorizat nicăieri.
Impact   : Metrica de acoperire subevaluează firmele inactive, iar firmele fără
           potrivire în identificare (stare="unknown") sunt invizibile în raport.
Corecție : Definește vocabularul activ/inactiv o singură dată, într-o singură
           constantă, și derivă din ea atât harta normalizatorului, cât și
           contorul de acoperire. Adaugă `firme_cu_stare_necunoscuta` ca propriu
           contor.

--------------------------------------------------------------------------------
C9 — Livrabilul JSON pierde separarea brută profit/pierdere                  S2
--------------------------------------------------------------------------------
Document : D4 (trasabilitate) și D1 (tabelul de livrabile)
Fișier   : pipeline.py :: OUTPUT_COLUMNS vs record_to_json()
Realitate: OUTPUT_COLUMNS conține `profit_net_brut` și `pierdere_neta_brut`;
           record_to_json() le omite pe amândouă.
Impact   : CSV-ul este auditabil până la I18/I19; JSON-ul — formatul consumat de
           backend și frontend — nu este. Trasabilitatea depinde de fișierul pe
           care îl deschizi.
Corecție : Generează cheile JSON din OUTPUT_COLUMNS (singura sursă de adevăr) și
           adaugă un test care verifică `set(json_keys) == set(OUTPUT_COLUMNS)`.

--------------------------------------------------------------------------------
C10 — Ambiguitatea unității (RON vs mii RON) este semnalată, niciodată tratată S2
--------------------------------------------------------------------------------
Document : D8 („De verificat unitatea RON vs mii RON”) și limitarea cunoscută din D1
Fișier   : pipeline.py :: _add_unit_warning(); normalizers.py :: scale()
Realitate: `scale()` există și nu este apelată niciodată. Avertismentul apare
           doar când există >= 100 de înregistrări și p99(cifra de afaceri) <
           10.000.000. Pe fixture (5 înregistrări) nu poate apărea niciodată. Nu
           se aplică nicio conversie și niciun indicator nu reține ce unitate a
           fost presupusă.
Impact   : O rulare pe date în mii RON publică valori de 1000 de ori mai mici,
           cu doar un avertisment soft care este sărit pe eșantioane mici.
           Combinat cu B1, este aceeași clasă de eroare care sosește pe o a doua
           rută.
Corecție : 1. Fă unitatea un argument explicit de CLI (`--unit ron|mii-ron`) fără
              valoare implicită, astfel încât operatorul să decidă.
           2. Înregistrează `unitate_sursa` și `factor_aplicat` în meta-raportul.
           3. Aplică `scale()` la citire, într-un singur loc.
           4. Păstrează euristica p99 ca verificare încrucișată care *eșuează*
              rularea la contradicție, nu ca singura apărare.

--------------------------------------------------------------------------------
C11 — Suita de teste nu poate detecta niciuna dintre cele de mai sus          S2
--------------------------------------------------------------------------------
Document : D1 („python -m pytest”) și D10 §10.2 (poartă de regresie)
Fișier   : backend/tests/** și backend/pyproject.toml
Realitate: Trei fișiere de test, toate conduse de un fixture de 5 firme / 7
           rânduri. Nu există configurare de coverage, nu există niciun workflow
           CI pe niciun branch și nu există teste pentru ambiguitatea
           parse_decimal, completarea CAEN, lungimea CUI, detectarea
           separatorului, fuziunea la duplicat sau reconcilierea rândurilor.
Impact   : Fiecare constatare S1 de mai sus trece de suita actuală. Suita
           demonstrează că fluxul normal funcționează; nu sondează modurile de
           eșec pe care comentariile codului le semnalează.
Corecție : 1. Adaugă `pytest-cov` și o poartă `--cov-fail-under=85`.
           2. Adaugă `tests/test_edge_cases.py` cu un test pentru fiecare
              constatare din acest raport (toate sunt ieftine: funcții pure, fără
              I/O).
           3. Adaugă un workflow GitHub Actions care rulează pytest + ruff la
              fiecare PR.
           4. Adaugă un al doilea fixture cu 200+ rânduri, astfel încât euristica
              p99 pentru unitate să fie efectiv exercitată.

--------------------------------------------------------------------------------
C12 — Fallback-ul pozițional citește silențios coloanele greșite             S2
--------------------------------------------------------------------------------
Document : D5 („mapare coloane prin nume ... sau pozițional, cu warning”)
Fișier   : readers.py :: _resolve_columns()
Realitate: Când există header, dar un nume de coloană nu este găsit, codul
           revine la un index hardcodat și scrie un avertisment în log. Rularea
           continuă.
Impact   : Un fișier sursă care adaugă o coloană deplasează toate pozițiile;
           cifra de afaceri este citită din coloana de profit. Singurul semnal
           este o linie de log pe care nimeni nu o citește într-o rulare batch.
Corecție : Eșuează rularea când există header și o coloană obligatorie lipsește.
           Maparea pozițională ar trebui permisă doar pentru fișierele fără
           header și doar cu un flag explicit `--positional`.

================================================================================
5. S3 — CONSTATĂRI MODERATE
================================================================================

D1a parse_int trunchiază în loc să rotunjească. `parse_int('50.9') -> 50`
    (verificat). Numărul mediu de angajați este subevaluat sistematic.
    Corecție: folosește ROUND_HALF_UP, sau respinge valorile neîntregi și
    contorizează-le.

D2  Dovada respingerilor este plafonată silențios. `esantion_respins` se oprește
    la 50, iar `MAX_REJECTED` la 10.000, fără avertisment când se atinge vreo
    limită.
    Corecție: adaugă `esantion_truncat: true` și totalul real în raport.

D3  Firmele cu bilanț, dar fără rând de identificare, sunt invizibile. Primesc
    denumire=None, judet=None, stare="unknown" și nu apar în niciun contor.
    Corecție: adaugă `firme_fara_identificare` în blocul de acoperire.

D4  `_is_header` folosește o euristică „>= 2 indicii” și poate da greș pe un rând
    de date a cărui primă celulă conține „CUI”.
    Corecție: cere ca header-ul să conțină cel puțin o coloană I sau 3+ indicii.

D5  `iter_rows` presupune că header-ul este primul rând CSV; o linie goală sau un
    BOM la început deplasează sărirea și header-ul este parsat ca date.
    Corecție: sari până la primul rând nevid, apoi aplică regula de header.

D6  /health are două payload-uri diferite: `{"status":"ok"}` pe backend-api vs
    `{"status":"ok","env":...}` pe backend-etl.
    Corecție: o singură schemă partajată, o singură implementare.

D7  Lista albă pentru `sort` și răspunsul 400 sunt documentate, dar
    neimplementate.
    Corecție: implementează cu un enum Pydantic, sau elimină din contract.

D8  `confidence` și `companiesCount` sunt declarate obligatorii pe /opportunities,
    dar ETL-ul nu produce niciunul.
    Corecție: calculează-le pe amândouă în pipeline; datele există deja (numărul
    per diviziune).

D9  `RawBilant` nu are `an_fiscal`; anul vine doar din flag-ul CLI, deci un
    fișier care conține mai mulți ani este etichetat silențios cu ce s-a transmis
    în `--year`.
    Corecție: citește anul din sursă unde este disponibil și verifică
    potrivirea.

D10 `validate_financial` este aplicat doar cifrei de afaceri și profitului, cu un
    singur plafon global de 1e12. Angajații și pierderea sunt nevalidate.
    Corecție: limite per câmp (angajați <= 1e6, pierdere <= 1e12) și aplicare la
    toate câmpurile numerice.

D11 `_richness` numără 4 câmpuri și rupe egalitățile arbitrar (câștigă primul
    rând).
    Corecție: departajare deterministă (de exemplu rândul cu cea mai recentă
    linie sursă) și contorizarea egalităților.

D12 `reconciliere` doar însumează output-ul; nu este niciodată comparată cu un
    total din sursă.
    Corecție: citește totalul coloanei din sursă în timpul streamingului și
    compară.

D13 Rulările cu `--limit` produc un raport de calitate imposibil de distins de o
    rulare completă.
    Corecție: înregistrează `"partial": true, "limit": n` în meta-raport.

D14 Diviziunea '00' nu se rezolvă la nicio secțiune și niciun domeniu, silențios.
    Corecție: trateaz-o ca CAEN invalid (vezi B2) și contorizeaz-o.

================================================================================
6. PUNCTE SLABE TRANSVERSALE DE PROCES
================================================================================

P1  Niciun CI pe niciun branch (0 workflow-uri). Suita există, dar nu rulează
    niciodată automat, deci nu poate acționa ca poartă de regresie (D10 §10.2).
P2  Nicio măsurare a acoperirii. Mai multe module (loaders, cli, models, schemas)
    nu au deloc teste.
P3  Singurul fixture are 5 firme / 7 rânduri. Orice comportament dependent de
    scară (euristica unității la 100 de înregistrări, upsert pe bucăți la 1000,
    plafoanele de respingere) este netestat prin construcție.
P4  Documentația și codul au derivat deja (B5: 7 endpoint-uri documentate, 1
    implementat; D6: două payload-uri /health; B4: semantica I18).
P5  Nu există nicio migrație `alembic`, deși `alembic` este în requirements —
    schema bazei de date nu poate fi creată din repository.
P6  `loaders.load_to_db` este netestat și necesită PostgreSQL; nu există
    docker-compose sau container de test, deci afirmația de idempotență (D1
    regula 6) este neverificată.

================================================================================
7. PLAN DE ÎMBUNĂTĂȚIRE PRIORITIZAT
================================================================================

Săptămâna 1 — oprește coruperea silențioasă (toate sunt modificări mici, locale)
  1. B2  respinge CAEN care nu are 4 cifre; elimină completarea cu zerouri (~10 linii)
  2. C1  adaugă limite de lungime pentru CUI                          (~2 linii)
  3. C6  `divisor <= 0` în loc de `== 0`                              (~1 linie)
  4. C7  transformă în minuscule partea de după prima literă a localității (~1 linie)
  5. B1  fă formatul zecimal explicit per fișier sursă                (~30 linii)
  6. Scrie un caz pytest pentru fiecare corecție de mai sus           (~60 linii)
  Rezultat: cele mai ieftine șase constatări închise, fiecare cu test de regresie.

Săptămâna 2 — fă raportul demn de încredere
  7. B3  adaugă reconcilierea rândurilor cu un flag `ok`              (~20 linii)
  8. C9  generează cheile JSON din OUTPUT_COLUMNS                     (~5 linii)
  9. C4  contorizează înlocuirile U+FFFD                              (~5 linii)
 10. D2/D13 înregistrează trunchierea și flag-urile de rulare parțială (~10 linii)
 11. B4  decide semantica I18, documenteaz-o, adaugă un fixture       (~1 oră + doc)

Săptămâna 3 — întărește ingestia
 12. C2  detectarea separatorului după consistența numărului de coloane (~40 linii)
 13. C3  elimină fallback-ul automat latin-1 + verificare de plauzibilitate (~25 linii)
 14. C12 eșuează la coloane lipsă din header                         (~5 linii)
 15. C10 argument explicit `--unit`, aplică `scale()` o singură dată  (~20 linii)

Săptămâna 4 — închide golurile de proces
 16. C11 pytest-cov + `--cov-fail-under=85` + fișier de teste pentru cazuri-limită
 17. P1  workflow GitHub Actions (pytest + ruff) la fiecare PR
 18. P3  un fixture de 200 de rânduri care exercită euristica p99 pentru unitate
 19. B5  marchează api-contract.md ca specificație, sau generează-l din OpenAPI

Amânate (corect listate ca limitări cunoscute în D1, nu ca defecte):
  - parser pentru anul N-1, pentru `creștere_ca`
  - tabelul complet de mapare CAEN Rev.2 -> Rev.3
  - normalizare strictă SIRUTA (parțial adresată de C7)
  - snapshot anonimizat pentru staging

================================================================================
8. ANEXA A — DOVEZI DE VERIFICARE
================================================================================

Toate cele de mai jos au fost executate pe conținutul branch-ului fără a scrie
niciun fișier (sursa modulului trimisă către interpretor, doar biblioteca
standard).

parse_decimal (normalizers.py)
    '1.234'      -> Decimal('1234')        corect
    '12.345'     -> Decimal('12345')       corect
    '1.234.567'  -> Decimal('1234567')     corect
    '1234.567'   -> Decimal('1234.567')    GREȘIT  (B1)
    '1234,56'    -> Decimal('1234.56')     corect
    '1.234,56'   -> Decimal('1234.56')     corect
    '(500)'      -> Decimal('-500')        corect
    '-'          -> None                   corect

normalize_caen / caen_division (normalizers.py, caen.py)
    '251'   -> '0251'  diviziune '02'  secțiune 'A'  Agricultură   GREȘIT  (B2)
    '25'    -> '0025'  diviziune '00'  secțiune None                GREȘIT  (B2)
    '2510'  -> '2510'  diviziune '25'  secțiune 'C'  Industrie     corect

parse_cui / is_valid_cui (normalizers.py, validators.py)
    1590082        -> valid    (OMV Petrom)          corect
    13267213       -> valid    (Hidroelectrica)      corect
    1234567890123  -> valid    13 cifre              GREȘIT  (C1)
    12345678901    -> invalid                        corect

parse_int (normalizers.py)
    '50.9' -> 50                                      trunchiere  (D1a)

normalize_localitate (normalizers.py)
    'TECUCI' -> 'TECUCI'                              fără pliere majuscule  (C7)

_detect_delimiter (readers.py)
    'CUI^DENUMIRE' + '1000^FIRMA A, B, C, D, E SRL'  -> ','   GREȘIT  (C2)
    'CUI^CAEN^I13^I18^I19^I20' + virgule zecimale    -> '^'   corect
    'CUI;CAEN;...' + virgule zecimale                -> ';'   corect

Inventar de rute
    grep '@app.get|@router.get' pe backend/**  ->  1 rută (/health)   (B5)

Inventar de teste
    backend/tests/  -> 3 fișiere de test + 2 fixture-uri, 5 firme / 7 rânduri (C11)
    .github/workflows pe backend-etl -> 0                              (P1)

================================================================================
9. ANEXA B — FIȘIERE ANALIZATE
================================================================================

Citite integral:
  backend/app/main.py
  backend/app/config.py
  backend/app/database.py
  backend/app/etl/__init__.py
  backend/app/etl/caen.py
  backend/app/etl/cli.py
  backend/app/etl/loaders.py
  backend/app/etl/normalizers.py
  backend/app/etl/pipeline.py
  backend/app/etl/readers.py
  backend/app/etl/validators.py
  backend/app/models/__init__.py
  backend/app/models/firma.py
  backend/app/schemas/__init__.py
  backend/docs/api-contract.md
  backend/docs/etl.md
  backend/pyproject.toml
  backend/requirements.txt
  backend/tests/test_normalizers.py
  backend/tests/test_pipeline.py
  backend/tests/test_validators.py
  backend/tests/fixtures/bilant_sample.txt
  backend/tests/fixtures/identificare_sample.txt

Citite parțial (doar structură și importuri):
  backend/app/schemas/firma.py
  backend/app/utils/logging.py

Neanalizate (în afara scopului unui raport de puncte slabe ale codului):
  consistența între branch-uri backend-api vs backend-etl, dincolo de /health (D6)

================================================================================
SFÂRȘITUL RAPORTULUI
================================================================================
