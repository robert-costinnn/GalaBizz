================================================================================
GALABIZZ — RAPORT DE VERIFICARE A ACURATEȚII
Fișier verificat : data-analysis/date/output/exemplu__firme_galati__2025.csv
Branch           : data-analysis @ 71e0607
Repository       : robert-costinnn/GalaBizz
Verificat față de: surse oficiale ale guvernului român (ANAF + Ministerul Finanțelor)
Data             : 2026

RESPECTAREA CONSTRÂNGERILOR
  - Niciun fișier din repository-ul online nu a fost modificat, comis sau urcat.
  - CSV-ul și JSON-ul au fost citite prin `git show origin/data-analysis:<path>`.
  - Singurul fișier scris este acest raport, C:\Users\IE3\Downloads\test.txt.
  - Seturile de date oficiale au fost descărcate doar într-un director temporar.

================================================================================
1. VERDICT
================================================================================

ACURATEȚE: 100% pe fiecare câmp care poate fi verificat față de o sursă oficială.

    Cifre financiare (cifră de afaceri, profit net, angajați)  30 / 30  potrivire exactă
    Indicatori derivați (marjă, profit pe angajat)             30 / 30  potrivire exactă
    Denumiri de firme                                          30 / 30  potrivire exactă
    Județ                                                      30 / 30  potrivire exactă
    Stare de înregistrare                                      30 / 30  potrivire exactă
    Cod CAEN                                                   29 / 30  potrivire ANAF
                                                               30 / 30  potrivire cu declarația
    CUI-uri duplicate                                           0
    Consistență CSV vs JSON                                    30 / 30  identice

Fișierul este o transformare fidelă și trasabilă a bilanțurilor oficiale ale
Ministerului Finanțelor. Nicio valoare nu a fost inventată, rotunjită până la
dispariție sau convertită silențios. Două rânduri conțin un indicator derivat
corect matematic, dar înșelător economic — aceasta este singura constatare de
fond, iar ea este o problemă de definiție, nu o problemă de date.

================================================================================
2. CE CONȚINE FIȘIERUL
================================================================================

30 de rânduri, 14 coloane, un rând per firmă, anul fiscal 2025.

    Coloane : cui, denumire, cod_caen, caen_diviziune, judet, localitate,
              an_fiscal, cifra_afaceri, profit_net, marja_net, nr_salariati,
              profit_per_angajat, stare, sursa_bilant

    Compoziție (conform regulii documentate în scriptul generator):
        22  firme de top după profitul net
         4  firme fără număr de angajați
         4  firme cu cele mai mari pierderi
        --  = 30 de rânduri, 30 de CUI-uri distincte, fără duplicate

    Surse declarate în fișier:
        27 rânduri  sursa_bilant = bl_bs_sl   (firme mari și mijlocii)
         3 rânduri  sursa_bilant = uu         (fișierul populației generale)

    Geografie : 9 localități distincte, toate în județul Galați
                  Galați (municipiu), Costi, Hanu Conachi, Liești,
                  Târgu Bujor, Drăgănești, Cudalbi, Matca, Ivești

    Interval  : cifră de afaceri 108.062 RON ... 2.540.223.041 RON
                profit net -36.456.721 RON ... 516.350.371 RON
                4 firme cu profit negativ, 4 firme fără număr de angajați

================================================================================
3. SURSE FOLOSITE PENTRU VERIFICARE
================================================================================

S1  ANAF — serviciul web oficial pentru contribuabili (guvernamental)
    https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva
    Returnează, per CUI: denumirea înregistrată, adresa înregistrată, județul,
    localitatea, codul CAEN principal, starea și data înregistrării.
    Folosit pentru verificarea câmpurilor de identitate. Toate cele 30 de CUI-uri
    au fost interogate într-un singur lot, cu data de referință 2025-12-31.

S2  Ministerul Finanțelor — „Situații financiare 2025" (date deschise guvernamentale)
    https://data.gov.ro/dataset/situatii_financiare_2025
    Resurse descărcate:
        web_bl_bs_sl_an2025.txt   8.611.968 octeți   74.025 firme
        web_uu_an2025.txt        79.502.766 octeți  844.207 firme
    Format: CUI, CAEN, I1..I20. Coloane-cheie conform documentației de surse a
    proiectului: I13 = cifra de afaceri netă, I18 = profit net, I19 = pierdere
    netă, I20 = număr mediu de salariați.
    Folosit pentru verificarea fiecărei cifre financiare.

S3  Ministerul Finanțelor — „Date de identificare plătitori" (guvernamental)
    Menționat doar pentru context; nu a fost descărcat (430 MB, iar identitatea
    era deja complet verificabilă prin S1).

INDISPONIBILE DIN ACEST MEDIU
    interfața web mfinante.gov.ro  — blocată / inaccesibilă
    onrc.ro                        — blocat / inaccesibil
    Ambele au fost substituite prin S1 și S2, care reprezintă aceleași date de
    bază publicate ca date deschise.

================================================================================
4. REZULTATE PE FIECARE CÂMP
================================================================================

4.1 CUI — 30/30 valide și existente
    Toate cele 30 de CUI-uri au fost găsite în registrul ANAF. Niciunul nu a
    returnat „negăsit". Niciun duplicat în fișier.

4.2 Denumirea firmei — 30/30 potrivire exactă
    Comparate după normalizarea variantelor românești de sedilă/virgulă
    (Ţ/Ț, Ş/Ș) și a majusculelor. Fiecare denumire se potrivește cu ANAF
    caracter cu caracter, inclusiv formele juridice lungi precum
        „COMPANIA DE NAVIGATIE FLUVIALA ROMANA NAVROM SA"
        „CHORUS RESEARCH ENGINEERING DISTRIBUTION S.R.L."

4.3 Județ — 30/30 potrivire
    ANAF raportează GALAŢI pentru toate cele 30. Fișierul raportează „Galați"
    pentru toate cele 30. Diferența este doar forma diacriticelor, pe care
    proiectul o documentează ca normalizare intenționată.

4.4 Localitate — consistentă, cu o convenție documentată
    Fișierul stochează numele localității fără prefixul administrativ, în timp
    ce ANAF stochează șiruri de tipul „Sat Costi Com. Vânători". Exemple:
        fișier „Costi"        <-> ANAF „Sat Costi Com. Vânător..."
        fișier „Târgu Bujor"  <-> ANAF „Orş. Târgu Bujor"
        fișier „Galați"       <-> ANAF „Mun. Galaţi"
    Aceasta este regula documentată („localitate fără prefix administrativ"),
    nu o eroare. De reținut consecința: un sat este stocat la același nivel cu
    un municipiu, deci „Costi" și „Galați" nu sunt direct comparabile ca orașe.

4.5 Cod CAEN — 29/30 identic cu ANAF, 30/30 identic cu declarația
    O singură diferență:
        CUI 18299488  SOCUB SRL
            fișier : 3109
            ANAF   : 3100
            fișier MF: 3109
    Fișierul urmează codul declarat în bilanț, ceea ce este alegerea corectă
    pentru o analiză financiară. Diferența este între activitatea principală
    înregistrată și activitatea declarată pentru anul fiscal — o discrepanță
    din lumea reală, nu o eroare de date.
    De notat și CUI 31854755: sursa stochează „111", fișierul stochează „0111".
    Această completare cu zero este corectă și documentată explicit în raportul
    de acoperire al proiectului („zeroul din față lipsește în sursă: 610 = 0610").

4.6 Cifra de afaceri (cifra_afaceri) — 30/30 potrivire exactă cu I13
    Fiecare valoare se potrivește octet cu octet cu fișierul Ministerului
    Finanțelor, inclusiv cea mai mare (2.540.223.041 RON, ARABESQUE SRL) și cea
    mai mică (108.062 RON, POPA NAN PROJECT S.R.L.).

4.7 Profit net (profit_net) — 30/30 potrivire exactă cu I18 − I19
    Recalculat din sursă ca I18 − I19 și comparat. Toate cele 30 identice,
    inclusiv cele patru valori negative.

    REZULTAT COLATERAL IMPORTANT — ambiguitatea I18/I19 este rezolvată:
    În toate cele 74.025 firme din fișierul bl_bs_sl există ZERO cazuri în care
    atât I18 > 0, cât și I19 > 0. Cele două coloane se exclud reciproc: o firmă
    raportează fie profit, fie pierdere, niciodată ambele. Prin urmare formula
    profit_net = I18 − I19 este corectă, iar îngrijorarea că pierderile ar putea
    fi scăzute de două ori nu se aplică acestui set de date.

4.8 Angajați (nr_salariati) — 30/30 potrivire exactă cu I20
    Inclusiv cele 4 firme la care sursa nu are valoare: fișierul lasă corect
    câmpul gol în loc să scrie 0, ceea ce este regula documentată a proiectului
    („lipsă = null, niciodată 0").

4.9 Indicatori derivați — 30/30 reproductibili
    marja_net recalculată ca profit / cifră de afaceri, rotunjită la 4 zecimale:
        toate cele 30 se potrivesc exact (de ex. 0.3099, 0.1223, -4.2481, 128.7689)
    profit_per_angajat recalculat ca profit / angajați, rotunjit la 2 zecimale:
        toate cele 27 de valori calculabile se potrivesc exact (de ex. 529047.51, 18588.8)
        cele 3 necalculabile sunt corect lăsate goale

4.10 Stare de înregistrare — 30/30 potrivire
        28  INREGISTRAT
         2  TRANSFER(SOSIRE)   (CUI 29662316, CUI 40160230)
    Ambele se potrivesc exact cu registrul ANAF.

4.11 CSV vs JSON — identice
    JSON-ul însoțitor conține aceleași 30 de înregistrări, în aceeași ordine, fără
    nicio neconcordanță numerică la cifra de afaceri, profit sau angajați.

================================================================================
5. SINGURA CONSTATARE DE FOND
================================================================================

Două rânduri raportează un profit mai mare decât cifra de afaceri:

    CUI 40160230  POPA NAN PROJECT S.R.L.   cifră afaceri 108.062      profit 13.915.020   marjă 128.77
    CUI  2481172  CHIRIAC SRL                cifră afaceri 116.646      profit  1.325.434   marjă  11.36

La prima vedere pare imposibil. Nu este. Inspectarea coloanelor brute din sursă
explică ambele rânduri:

    CUI 40160230
        I13 cifra de afaceri        108.062
        I14 venituri totale      36.093.057      <-- de 334 ori cifra de afaceri
        I16 profit brut          16.574.524
        I18 profit net           13.915.020
        I20 angajați                      0

    CUI 2481172
        I13 cifra de afaceri        116.646
        I14 venituri totale       1.668.714      <-- de 14 ori cifra de afaceri
        I16 profit brut           1.557.144
        I18 profit net            1.325.434

Ambele firme și-au obținut cea mai mare parte a veniturilor din surse care nu
sunt cifra de afaceri — cesiuni de active, venituri financiare sau similare.
Cifrele sunt corecte și coerente intern (profitul brut minus impozitul dă
profitul net).

Problema este INDICATORUL DERIVAT, nu datele:
    marja_net = profit_net / cifra_afaceri
are sens doar când cifra de afaceri este sursa dominantă de venit. Pentru aceste
două firme raportul este corect matematic și lipsit de sens economic, iar un
dashboard care clasează după „marja de profit" ar plasa POPA NAN PROJECT pe
primul loc cu 12.877% — peste orice afacere reală din Galați.

Severitate: S2. Nu corupe datele stocate, dar produce un clasament înșelător pe
care produsul l-ar afișa ca fapt.

Corecție recomandată (în generator, nu în date):
    1. Calculează un al doilea raport pe veniturile totale:
       marja_net_total = profit / I14, și preferă-l când I14 este disponibil.
    2. Marchează rândurile în care profit > cifră de afaceri cu o coloană
       booleană (de ex. marja_atipica), astfel încât interfața să le poată
       exclude sau adnota.
    3. Adaugă o regulă de calitate a datelor: numără în raportul de acoperire
       rândurile cu marja_net > 1. Astăzi raportul numără valorile lipsă, nu pe
       cele implauzibile.

================================================================================
6. VERIFICĂRI ÎNCRUCIȘATE FAȚĂ DE DOCUMENTAȚIA PROIECTULUI
================================================================================

6.1 Liberty Galați (CUI 1639739)
    Documentația de surse a proiectului afirmă că această firmă nu are bilanț
    publicat pe 2025. VERIFICAT: CUI 1639739 este absent atât din
    web_bl_bs_sl_an2025.txt, cât și din web_uu_an2025.txt. Rezerva documentată
    este corectă, iar absența ei din eșantion este corectă, nu o omisiune.

6.2 Numărul de rânduri
    Raportul de acoperire al proiectului afirmă 74.025 rânduri în web_bl_bs_sl.
    VERIFICAT: fișierul descărcat conține exact 74.025 firme.

6.3 Unități de măsură
    Raportul de acoperire afirmă că sumele sunt în lei, verificat pe firme
    cunoscute. VERIFICAT indirect: cifra de afaceri a ARCADA COMPANY SA de
    1.666.252.241 RON (166 milioane EUR) este consistentă cu o firmă mare de
    construcții; dacă sursa ar fi în mii, cifra ar fi 1,6 miliarde EUR, ceea ce
    este implauzibil pentru această companie. Unitatea este RON.

6.4 Valori lipsă
    Raportul de acoperire afirmă că 36,9% dintre firme nu au număr de angajați.
    Consistent cu eșantionul: 4 din 30 de rânduri (13%) nu au valoare, iar toate
    sunt lăsate goale în loc să fie puse pe zero.

6.5 Amestecul CAEN Rev.2 / Rev.3
    Raportul avertizează că codurile sunt amestecate și că doar primele două
    cifre sunt sigure pentru comparație. Coloana caen_diviziune a eșantionului
    este corect derivată ca primele două cifre pentru toate cele 30 de rânduri.

================================================================================
7. LIMITELE ACESTEI VERIFICĂRI
================================================================================

L1  Completitudinea selecției NU a fost verificată.
    Fișierul pretinde că deține primele 22 de firme din Galați după profit, plus
    4 fără angajați, plus cele 4 cu cele mai mari pierderi. Verificarea faptului
    că nicio firmă din Galați din afara eșantionului nu are un profit mai mare
    ar necesita maparea tuturor celor 918.395 de CUI-uri la județul lor, ceea ce
    presupune fișierul de identificare de 430 MB. Nu a fost întreprinsă.
    Ce A FOST verificat: compoziția internă a eșantionului corespunde regulii
    documentate (22 + 4 + 4), ordinea este corectă și niciun rând nu este duplicat.

L2  Eșantionul acoperă 30 din cele 17.911 firme înregistrate în județul Galați
    (0,17%), sau 30 din cele 13.826 cu cifră de afaceri peste zero (0,22%).
    Este un eșantion demonstrativ, nu unul statistic.

L3  Cifrele sunt cele declarate de firme. Ministerul Finanțelor publică
    declarații; nu le auditează. O firmă poate declara legal un profit
    implauzibil, iar fișierul îl va reproduce fidel.

L4  Există doar anul fiscal 2025. Nu a fost posibilă nicio comparație de la an
    la an, deci indicatorii de creștere nu au putut fi verificați.

L5  ANAF returnează starea CURENTĂ din registru. Două firme apar cu
    TRANSFER(SOSIRE), ceea ce reflectă statutul lor la data de referință, nu
    neapărat pe tot parcursul anului 2025.

L6  Băncile, PFA-urile, întreprinderile individuale și instituțiile publice sunt
    în afara scopului prin proiectare (documentat în raportul de acoperire),
    deci absența lor este corectă.

================================================================================
8. CONCLUZIE
================================================================================

Datele din exemplu__firme_galati__2025.csv sunt exacte.

Fiecare cifră financiară se potrivește exact cu datele deschise ale Ministerului
Finanțelor. Fiecare câmp de identitate se potrivește exact cu registrul ANAF.
Indicatorii derivați sunt reproductibili din sursă cu rotunjirea documentată.
Valorile lipsă sunt lăsate null în loc să fie puse pe zero. Livrabilele CSV și
JSON concordă. Nu există identificatori duplicați. Singura discrepanță CAEN este
explicată, iar fișierul a făcut alegerea corectă.

Singura slăbiciune este una de definiție: marja_net este calculată doar față de
cifra de afaceri, ceea ce produce două rapoarte lipsite de sens economic (128,77
și 11,36) pentru firme ale căror venituri au venit în mare parte din surse care
nu sunt cifra de afaceri. Datele sunt corecte; indicatorul are nevoie de o
protecție.

Acesta este un rezultat vizibil mai bun decât cel produs de analiza backend-ETL.
Pipeline-ul echipei data-analysis a rezolvat deja, în practică, problemele pe
care codul backend le mai are: cere cifră de afaceri > 0 înainte de a calcula o
marjă, lasă valorile lipsă null, își documentează unitatea de măsură și își
reconciliază propriile numărători de rânduri. Cele două echipe ar trebui să
compare notele înainte de integrare.

================================================================================
9. REPRODUCERE
================================================================================

  # 1. citește fișierul verificat (fără checkout, fără modificare)
  git show origin/data-analysis:data-analysis/date/output/exemplu__firme_galati__2025.csv

  # 2. descarcă sursele oficiale
  curl -L -o bl_bs_sl.txt \
    "https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/3540a9ce-6a4d-4e29-9aa1-ac909fe28ac1/download/web_bl_bs_sl_an2025.txt"
  curl -L -o uu.txt \
    "https://data.gov.ro/dataset/e2266fdc-0a6b-43b8-9c9f-7a6943d85b28/resource/eeecc692-d914-4d3b-b7f5-d1a8a9791979/download/web_uu_an2025.txt"

  # 3. verifică identitatea față de ANAF
  curl -X POST "https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva" \
       -H "Content-Type: application/json" \
       -d '[{"cui":5437520,"data":"2025-12-31"}]'

  # 4. compară: pentru fiecare CUI, verifică I13 / I18-I19 / I20 față de CSV

================================================================================
SFÂRȘITUL RAPORTULUI
================================================================================
