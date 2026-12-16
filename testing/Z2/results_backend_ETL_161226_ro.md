================================================================================
RAPORT DE CALITATE A CODULUI - Backend GalaBizz
Branch: backend-etl
================================================================================

Repository        : robert-costinnn/GalaBizz
Branch analizat   : backend-etl
Commit SHA        : 65ec8e5  ("feat(etl): pipeline MF->DB functional + contract API v1
                              + directie de lucru", 2026-12-02 16:27:43Z)
Domeniu analizat  : backend/  (29 fisiere, 1.724 linii de Python in app/ + tests/)
Tip de analiza    : analiza statica, doar citire. Niciun fisier din niciun branch
                    nu a fost modificat, creat sau sters. Nu s-a facut push pe niciun
                    branch.
Instrumente       : citirea fisierelor sursa + reimplementarea izolata a unor
                    algoritmi selectati (cifra de control CUI, parse_decimal,
                    detectarea delimitatorului), rulate in afara repository-ului
                    pentru confirmarea comportamentului.

Scala de severitate
  P1  Coruperea datelor sau rezultate gresite, in silentiu - cifrele livrate pot
      fi gresite fara ca nimeni sa observe.
  P2  Defect real sau risc structural - comportament gresit intr-un caz limita sau
      o decizie de proiectare care va produce erori la scara mare.
  P3  Consistenta, documentatie sau igiena codului - nicio cifra gresita astazi.

--------------------------------------------------------------------------------
REZUMAT EXECUTIV
--------------------------------------------------------------------------------

  Constatari P1 .............. 11
  Constatari P2 .............. 27
  Constatari P3 .............. 22
  Lacune de testare .......... 12
  Build/lint/proces .......... 9

  Per ansamblu, branch-ul este peste media unui proiect de echipa/studentesc: ETL-ul
  este impartit in readers / normalizers / validators / caen / pipeline / loaders,
  cu responsabilitati unice si clare; regula "date lipsa = None, niciodata zero"
  este enuntata, testata si respectata in cea mai mare parte; fiecare modul are un
  docstring care explica regula de business din spate. Adnotarile de tip sunt
  extinse si consecvente.

  Riscul dominant NU este codul dezordonat - ci faptul ca mai multe cai de eroare
  sunt TACUTE. Datele care nu se pot parsa, coloanele care nu se mapeaza, fisierele
  al caror encoding este ghicit gresit si respingerile care depasesc un plafon de
  10.000 de randuri degenereaza in silentiu in valori None sau in dovezi trunchiate.
  Pentru un produs de date orientat spre QA, al carui intreg argument de vanzare
  este "fiecare cifra este trasabila", acesta este lucrul care trebuie reparat
  primul.

--------------------------------------------------------------------------------
CE ESTE FACUT BINE (ca sa fie citite constatarile in context)
--------------------------------------------------------------------------------

  * Stratificare clara: readers.py (I/O + detectarea formatului) ->
    normalizers.py (functii pure) -> validators.py (reguli care intorc motive, nu
    booleeni) -> pipeline.py (orchestrare) -> loaders.py (persistenta). Fara
    importuri circulare.
  * app/etl/** foloseste doar biblioteca standard Python (documentat in
    requirements.txt:20-21). Disciplina dependintelor este deliberata si neobisnuita
    la acest nivel.
  * "None, niciodata zero" este o regula reala a proiectului, implementata
    (parse_decimal intoarce None pentru "", "-", "N/A"), documentata in
    pipeline.py:5 si normalizers.py:8 si impusa prin tests/test_pipeline.py:54-60.
  * Cifra de control CUI mod-11 (validators.py:15-30, ponderi 1..9 de la dreapta
    la stanga) este CORECTA. Verificata pe OMV Petrom (1590082) si Hidroelectrica
    (13267213): le accepta pe ambele. O varianta alternativa de ponderi pe care am
    testat-o (7,5,3,2,1,7,5,3,2) respinge Hidroelectrica, deci implementarea din
    repository este cea buna. Acest lucru este gresit frecvent; aici este corect.
  * Se foloseste Decimal (nu float) pentru bani, cu cuantizare explicita
    ROUND_HALF_UP (_TWO / _FOUR la pipeline.py:47-48).
  * Impartirea defensiva (_ratio, pipeline.py:105-112) nu produce niciodata
    inf/NaN.
  * Raportul de calitate (QualityReport, pipeline.py:78-96) este un livrabil real,
    nu o completare de ultim moment: acoperire, valori nule, reconciliere, esantion
    de randuri respinse.
  * Ordinea deterministica a output-ului (pipeline.py:239-243): profit descendent,
    valorile nule la final, CUI ca departajare. Reproducibil pentru diff-uri QA.
  * encoding/deliminator/header sunt DETECTATE si RAPORTATE, nu presupuse
    (readers.py:136-165), ceea ce este exact instinctul corect pentru fisiere
    oficiale.

================================================================================
P1 - CORUPEREA DATELOR / REZULTATE GRESITE IN SILENTIU
================================================================================

--------------------------------------------------------------------------------
F-01  app/etl/normalizers.py:56-59   (parse_decimal)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
      56|     else:  # doar puncte: separator de mii sau zecimala?
      57|         parts = text.split(".")
      58|         if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
      59|             text = "".join(parts)

  Problemă: euristica "punctul este separator de mii" se activeaza ori de cate ori
  grupul de dupa punct are exact 3 cifre, iar partea dinaintea lui are <= 3 cifre.
  Astfel, valori zecimale legitime sunt inmultite in silentiu cu 1000. Confirmat
  prin executarea logicii exacte a functiei:

      "0.500"  -> 500        (ar trebui 0.5)
      "2.500"  -> 2500       (ar trebui 2.5)
      "1.000"  -> 1000       (ar trebui 1.0)
      "10.500" -> 10500      (ambiguu, dar 10.5 este plauzibil)
      "1.2345" -> 1.2345     (4 zecimale - neambiguu, tratat corect)

  Impact: orice fisier MF/ANAF care emite zecimale cu punct si exact trei zecimale
  in acel grup este umflat de 1000 de ori. Nu exista avertisment, contor sau
  respingere - valoarea ajunge in cifra_afaceri / profit si curge in CSV, in JSON,
  in baza de date si in API. Acest lucru incalca direct promisiunea P1
  ("clasificare corecta dupa profitabilitate") si totalurile de reconciliere din
  pipeline.py:269-275.

  Nota: ambiguitatea este reala (fisierele romanesti folosesc intr-adevar "." pentru
  mii), deci euristica nu poate fi pur si simplu inversata. Solutia este sa nu se
  mai ghicească la nivel de valoare: sa se detecteze conventia O SINGURA DATA per
  fisier in readers.py (asa cum deja se detecteaza delimitatorul si encoding-ul) si
  sa fie transmisa mai departe, sau cazul ambiguu sa returneze None plus un contor
  de anomalie. Un numar gresit cu factorul 1000 este mai rau decat un null.

--------------------------------------------------------------------------------
F-02  app/etl/readers.py:101   (_read_head)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     101|     raw = path.read_bytes()[:max_bytes]

  Problemă: read_bytes() incarca INTREGUL fisier in memorie si abia apoi taie
  primii 16.384 de octeti. Taierea nu economiseste nimic.

  Impact: fisierul de situatii financiare anuale MF (web_bl_bs_sl_an2025.txt) are
  sute de MB pana la multi-GB pentru toata Romania. Astfel el este citit integral in
  RAM doar ca sa fie inspectati 16 KB, dupa care iter_rows() il citeste din nou -
  o a doua trecere de I/O si un risc inutil de OOM exact pe setul de date pe care
  proiectul il vizeaza. La un fisier de 1 GB aceasta este o alocare de 1 GB pentru
  un scop de 16 KB.

  Soluție: with path.open("rb") as handle: raw = handle.read(max_bytes)

--------------------------------------------------------------------------------
F-03  app/etl/readers.py:102-110   (_read_head)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     102|     encoding = "utf-8-sig" if raw.startswith(BOM) else None
     103|     if encoding:
     104|         return raw.decode(encoding, errors="replace"), encoding
     105|     for encoding in CANDIDATE_ENCODINGS:
     106|         try:
     107|             return raw.decode(encoding), encoding
     108|         except UnicodeDecodeError:
     109|             continue
     110|     return raw.decode("latin-1", errors="replace"), "latin-1"

  Problemă: linia 107 decodifica STRICT. Prefixul este taiat la un offset fix de
  octeti (16.384), care cade foarte des in mijlocul unui caracter UTF-8 multi-octet
  (diacriticele romanesti ș/ț/ă au 2 octeti). Aceasta ridica UnicodeDecodeError,
  candidatul UTF-8 este abandonat, iar cp1250 este incercat in continuare - si
  accepta practic orice secventa de octeti. Fisierul este declarat cp1250 si
  recitit la linia 170 cu errors="replace".

  Impact: un fisier UTF-8 perfect valid este detectat gresit ca cp1250 aproximativ
  o data din 3 (ori de cate ori un diacritic este taiat la octetul 16.384).
  Consecinta: fiecare diacritic romanesc din denumire/localitate este corupt
  (ș -> ø, ț -> þ, ă -> ã), iar normalize_judet()/normalize_localitate() nu mai
  gasesc potrivirea in nomenclatorul INS, producand o avalanșă de
  "judet_nerecunoscut" si denumiri de output deteriorate. In silentiu: encoding-ul
  gresit este raportat in raportul QA ca si cum ar fi fost detectat corect
  (pipeline.py:292).

  Soluție: decodati prefixul cu errors="ignore" (sau scoateti pana la 3 octeti
  finali) si preferati o euristica ce numara octetii de inlocuire/diacritici, sau
  folositi charset-normalizer. Cel putin pentru proba, decodati cu
  errors="replace".

--------------------------------------------------------------------------------
F-04  app/etl/readers.py:170 si 221-222   (iter_rows, _cell)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     170|     with profile.path.open("r", encoding=profile.encoding, errors="replace", newline="") as handle:
     ...
     221| def _cell(cells: list[str], index: int) -> str:
     222|     return cells[index] if index < len(cells) else ""

  Problemă: doua mecanisme de pierdere tacuta se cumuleaza. (a) errors="replace"
  transforma in silentiu octetii nedecodabili in U+FFFD, fara contor. (b) _cell
  intoarce "" pentru orice index in afara intervalului, deci un rand trunchiat sau
  scurt produce pur si simplu siruri goale, pe care parse_decimal le converteste
  apoi in None.

  Impact: un rand care si-a pierdut coloanele financiare din cauza unui fisier
  malformat devine un FirmaRecord aparent valid, cu cifra_afaceri=None si
  profit_net=None. Este numarat in "firme_output" fara motiv de respingere si fara
  anomalie. QA nu poate distinge "aceasta firma nu a depus bilant" de "acest rand a
  fost trunchiat". Exact promisiunea de trasabilitate din contract ("fiecare cifra
  e trasabila: sursa -> rand -> fisier de output", pipeline.py:7) este incalcata.

  Soluție: numarati randurile in care len(cells) < numarul de coloane asteptat in
  report.anomalii["rand_trunchiat"], cu numarul liniei; numarati aparitiile U+FFFD
  per fisier in profile.

--------------------------------------------------------------------------------
F-05  app/etl/pipeline.py:161-163   (read_bilanturi)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     161|             profit_net = None
     162|             if profit is not None or pierdere is not None:
     163|                 profit_net = (profit or Decimal(0)) - (pierdere or Decimal(0))

  Problemă: conditia verifica "oricare este prezent", dar corpul transforma AMBELE
  valori lipsa in zero. Astfel, profit lipsa + pierdere prezenta da
  profit_net = 0 - pierdere, iar concret profit="" (None) cu pierdere="0"
  (Decimal 0) produce profit_net = Decimal("0").

  Impact: incalca regula proprie a modulului de la linia 5 ("lipsa de date = None,
  niciodata zero"). O firma al carei profit nu este raportat, dar a carei coloana
  de pierdere este literal "0", este publicata cu profit net 0,0 in loc de null, si
  este apoi numarata in totalul de reconciliere de la liniile 269-275 ca
  contribuitor zero, in timp ce apare in "firme_cu_profit" (linia 260). Suita de
  teste nu acopera aceasta combinatie (tests/test_pipeline.py:54-60 foloseste
  randuri in care AMBELE sunt goale).

  Soluție: profit_net = None daca profit is None si pierdere is None, altfel
       (profit daca nu e None altfel Decimal(0)) -
       (pierdere daca nu e None altfel Decimal(0))
  adica tratati "prezent dar zero" ca zero si "lipsa" ca lipsa, independent.

--------------------------------------------------------------------------------
F-06  app/etl/pipeline.py:151-159   (read_bilanturi)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     151|             profit = normalizers.parse_decimal(raw.profit)
     152|             pierdere = normalizers.parse_decimal(raw.pierdere)
     153|             cifra_afaceri = normalizers.parse_decimal(raw.cifra_afaceri)
     154|             salariati = normalizers.parse_int(raw.salariati)
     155|
     156|             for field_name, value in (("cifra_afaceri", cifra_afaceri), ("profit_net", profit)):
     157|                 issue = validators.validate_financial(value, field_name)
     158|                 if issue:
     159|                     anomalies[issue] += 1

  Problemă: pierdere (linia 152) si salariati (linia 154) sunt parsate, dar NU sunt
  niciodata validate. Tuplul de la linia 156 acopera doar cifra_afaceri si profit.
  De asemenea, nu exista nicio regula de interval pentru nr_salariati (valori
  negative sau 10^9 angajati trec direct in profit_per_angajat la linia 177).

  Impact: o valoare de pierdere absurdă (de exemplu 9e18, un artefact clasic de
  Excel) este acceptata, distruge profit_net si - pentru ca profit_net conduce si
  ordinea de sortare de la liniile 239-243 - reordoneaza in silentiu intregul
  clasament top-N pe care il afiseaza frontend-ul. La fel, un numar negativ de
  angajati produce un profit_per_angajat negativ, afisat ca o cifra fara sens.

  Soluție: validati toate cele patru campuri; adaugati
  validate_count(value, "nr_salariati") cu limite 0..10_000_000 in validators.py.

--------------------------------------------------------------------------------
F-07  app/etl/pipeline.py:26-45 vs 339-357   (OUTPUT_COLUMNS vs record_to_json)   P1
--------------------------------------------------------------------------------
  Problemă: output-ul CSV si output-ul JSON pretind ca sunt acelasi contract de
  date, dar nu contin aceleasi campuri.

      OUTPUT_COLUMNS (liniile 26-45) - 18 campuri: cui, denumire, cod_caen,
      caen_diviziune, domeniu, judet, localitate, stare, an_fiscal,
      cifra_afaceri, profit_net_brut, pierdere_neta_brut, profit_net, marja_net,
      nr_salariati, profit_per_angajat, are_bilant, sursa

      record_to_json (liniile 339-357) - 15 campuri: LIPSESC profit_net_brut,
      pierdere_neta_brut si sursa.

  Impact: firme_AAAA.csv si firme_AAAA.json nu sunt de acord. Orice consumator al
  JSON-ului (frontend src/api.ts, teste, diff-uri QA) pierde valorile brute din
  sursa, necesare pentru a audita profit_net = profit_net_brut - pierdere_neta_brut,
  si pierde provenienta (sursa). Promisiunea de auditabilitate din docstring-ul
  modulului (linia 7) este respectata doar de CSV. tests/test_pipeline.py:105-121
  verifica numele coloanelor CSV si lungimea JSON, dar nu afirma niciodata
  egalitatea intre cele doua, deci suita de teste certifica inconsistenta ca fiind
  corecta.

  Soluție: derivati record_to_json din OUTPUT_COLUMNS (aceeasi bucla getattr ca
  FirmaRecord.as_row, liniile 74-75) si adaugati un test care sa afirme
  set(csv_columns) == set(json_fields).

--------------------------------------------------------------------------------
F-08  app/etl/pipeline.py:299-306 si 301   (_add_rejection)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     299|     def _add_rejection(self, reason: str, raw: readers.RawBilant) -> None:
     300|         """Pastreaza dovada respingerii, dar cu memorie marginita."""
     301|         if len(self.report.esantion_respins) < 50:
     302|             self.report.esantion_respins.append(...)
     305|         if len(self.rejected) < self.MAX_REJECTED:
     306|             self.rejected.append(raw)

  Problemă: respingerile sunt trunchiate in silentiu de doua ori - esantionul din
  raport la 50 (linia 301) si fisierul de dovezi la MAX_REJECTED = 10.000
  (liniile 118 si 305). Niciunul dintre plafoane nu este dezvaluit in
  QualityReport. Contoarele de motive (report.respingeri, care alimenteaza
  totalurile) continua sa numere peste plafon, deci raportul si fisierul de dovezi
  nu pot coincide prin constructie.

  Impact: pe un fisier MF real cu 200k CUI-uri invalide, loaders.write_rejected scrie
  10.000 de randuri, in timp ce raportul declara 200.000 de respingeri, si nimic nu
  spune "dovezi trunchiate la 10.000". QA, citind firme_respinse_2025.csv, va
  sub-audita in silentiu cu 95%. Pentru un proiect in care echipa de testare ar
  trebui sa poata verifica ce s-a aruncat (loaders.py:20), acesta este modul gresit
  de a eșua.

  Soluție: adaugati in report.reconciliere cheile "respingeri_esantionate" /
  "respingeri_truncate" si emiteti o intrare explicita in avertismente cand un
  plafon este atins. Mai bine: esantionati determinist (de exemplu la fiecare al
  N-lea rand) in loc sa luati primele 10.000.

--------------------------------------------------------------------------------
F-09  app/etl/normalizers.py:138-145   (normalize_caen)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     140|     text = re.sub(r"[^0-9]", "", str(value or ""))
     141|     if not text:
     142|         return None
     143|     if len(text) < 4:
     144|         text = text.zfill(4)
     145|     return text

  Problemă: zfill(4) INVENTEAZA un cod CAEN. O valoare din sursa de "62" devine
  "0062", "12" devine "0012", "1" devine "0001". Diviziunea 00 nu exista in CAEN,
  deci acestea sunt coduri fabricate care vor fi rezolvate catre o sectiune prin
  caen.section_for_division() si numarate ca acoperire CAEN valida
  (pipeline.py:258 "firme_cu_caen").

  Impact: fabricare tacuta a unui atribut de clasificare. Contrazice direct
  principiul enuntat in normalizers.py:28 ("Nu inventeaza valori: orice token
  necunoscut devine None"), aplicat numerelor - aceeasi regula nu este aplicata
  codurilor. Mai rau, comportamentul este congelat in suita de teste:
  tests/test_normalizers.py:65 afirma normalize_caen(62) == "0062", deci orice
  corectie viitoare va arata ca o regresie.

  Soluție: o clasa CAEN are intotdeauna 4 cifre; o intrare de 2 cifre este o
  DIVIZIUNE, nu o clasa. Returnati None (si numarati o anomalie) pentru len < 4,
  sau mapati explicit la o inregistrare de nivel diviziune.

--------------------------------------------------------------------------------
F-10  app/etl/validators.py:39-49 + 20-30   (validate_cui, cui_control_digit)   P1
--------------------------------------------------------------------------------
  Cod:
      20|     digits = [int(ch) for ch in str(abs(int(cui)))]
      21|     if len(digits) < 2:
      22|         return -1
      ...
      26|         total += digit * ((position - 1) % 9 + 1)
      ...
      45|     if len(str(cui)) < 2:
      46|         return "cui_prea_scurt"
      47|     if not is_valid_cui(cui):
      48|         return "cui_cifra_control_invalida"

  Problemă: exista o limita inferioara (>= 2 cifre) dar NICIO limita superioara.
  Formula ponderilor se reia cu (position - 1) % 9 + 1, deci pentru un corp mai
  lung de 9 cifre ponderile repornesc, facand verificarea lipsita de sens - totusi
  functia intoarce in continuare o cifra, iar is_valid_cui() (liniile 33-36) va
  raporta True cam o data din 11.

  Impact: un CUI corupt, cum ar fi concatenarea a doua campuri
  ("159008213267213", usor de produs cu un delimitator gresit - vezi F-15) trece
  validarea CUI in aproximativ 9% din cazuri si este apoi acceptat ca cheie
  primara. Intrucat cui este cheia de deduplicare (pipeline.py:182) si cheia
  primara in DB (models/firma.py:33), o cheie gunoi uneste in silentiu firme
  distincte.

  Soluție: un CUI romanesc are 2..10 cifre in total. Respingeti explicit len > 10
  cu un motiv distinct ("cui_prea_lung") si faceti ramura de reluare a ponderilor
  inaccesibila.

--------------------------------------------------------------------------------
F-11  app/etl/readers.py:172-177   (iter_rows)   SEVERITATE P1
--------------------------------------------------------------------------------
  Cod:
     172|         for line_no, cells in enumerate(reader, start=1):
     173|             if not any(cell.strip() for cell in cells):
     174|                 continue  # linii goale
     175|             if line_no == 1 and profile.has_header:
     176|                 continue

  Problemă: sarirea header-ului este legata de contorul de INREGISTRARI CSV al
  enumerate(), iar filtrul de linii goale de la linia 173 ruleaza INAINTE de
  verificarea header-ului. Daca fisierul incepe cu o linie goala (frecvent in
  fisierele .txt exportate), linia goala consuma line_no == 1, iar randul real de
  header ajunge cu line_no == 2 si NU este sarit - este emis ca rand de date.

  Impact: numele de coloane ("CUI", "I13", ...) sunt parsate ca date.
  parse_cui("CUI") intoarce None, deci randul este respins ca "cui_lipsa" (corect,
  din noroc), dar contoarele sunt poluate cu o respingere fantoma, iar orice celula
  de header care arata numeric (de exemplu o coloana de an "2025") este ingerata ca
  firma. Bug-ul este invizibil pe fixture-uri, pentru ca acestea nu au linie goala
  la inceput. De asemenea, docstring-ul de la linia 169 promite "numarul liniei din
  fisier" (numarul fizic al liniei), in timp ce line_no este un index de
  inregistrare - gresit pentru fisiere cu linii goale sau cu campuri citate pe mai
  multe linii.

  Soluție: sariti header-ul dupa continut (comparati cu profile.header) sau
  consumati-l inainte de bucla: it = iter(reader); next(it) daca profile.has_header.
  Urmariti numerele fizice de linie separat (reader.line_num).

--------------------------------------------------------------------------------
P2 - DEFECTE REALE / RISC STRUCTURAL
================================================================================

--------------------------------------------------------------------------------
F-12  app/etl/readers.py:146   (sniff)   SEVERITATE P2
--------------------------------------------------------------------------------
      146|             rows.append(tuple(next(csv.reader([line], delimiter=delimiter))))
  Parsarea unei linii pe rand NU este parsare CSV: un camp citat care contine o
  linie noua (CSV legal, prezent in campurile adresa/denumire ale exporturilor
  reale) este rupt in doua inregistrari incorecte aici, iar sniff() raporteaza apoi
  un numar gresit de coloane.
  Soluție: parsati prefixul cu csv.reader peste un io.StringIO al capului de
  fisier, nu linie cu linie.

--------------------------------------------------------------------------------
F-13  app/etl/readers.py:180-205   (_resolve_columns)   SEVERITATE P2
--------------------------------------------------------------------------------
      195|         missing = [name for name in aliases if name not in mapping]
      ...
     199|             for name in missing:
     200|                 mapping[name] = fallback[name]
  Cand lipsesc coloane din header, codul revine la indici POZITIONALI fixi fara sa
  verifice ca fisierul are intr-adevar atatea coloane. Combinat cu _cell() (F-04),
  rezultatul este siruri goale -> None. Un fisier cu alt layout (de exemplu o
  varianta cu 10 coloane a exportului MF) este ingerat ca "toate datele financiare
  lipsesc" in loc sa fie respins.
  Soluție: comparati profile.n_columns cu indicii necesari si refuzati fisierul
  (ridicati exceptie sau intoarceti o respingere dura) cand layout-ul nu se
  potriveste.

--------------------------------------------------------------------------------
F-14  app/etl/readers.py:115 + 123-124   (_detect_delimiter)   SEVERITATE P2
--------------------------------------------------------------------------------
  Scor = consistenta * media_aparitii, cu valoarea implicita "\t" si scor 0,0 cand
  niciun candidat nu apare (fisier cu o singura coloana). Am executat acest scor pe
  esantioane realiste: fisierele cu caret, cu punct si virgula, cu virgula si cele
  fara delimitator sunt detectate corect, deci NU este defect astazi - dar nu
  exista departajare, nicio validare a castigatorului fata de n_columns, iar
  valorile monetare separate prin virgula ("1.234,56") cresc scorul virgulei.
  Soluție: alegeti candidatul pentru care numarul de coloane rezultat este cel mai
  stabil pe esantion, nu cel cu cele mai multe aparitii brute.

--------------------------------------------------------------------------------
F-15  app/etl/normalizers.py:122-130   (parse_cui)   SEVERITATE P2
--------------------------------------------------------------------------------
      124|     text = _CUI_NOISE.sub("", str(value or "")).upper()
  Fiecare caracter non-alfanumeric este eliminat inainte de parsare, deci
  intrarile malformate sunt reparate in silentiu: "12.345.678" -> 12345678,
  "RO 12 34 56 78" -> 12345678, iar o valoare precum "1590082 / 13267213" se
  colapseaza intr-un singur numar de 14 cifre care poate trece apoi de verificarea
  lipsa de limita superioara (F-10).
  Soluție: respingeti sirurile care contin separatori in pozitii ambigue in loc sa
  concatenati cifrele; cel putin returnati None cand exista mai multe grupuri de
  cifre.

--------------------------------------------------------------------------------
F-16  app/etl/normalizers.py:54-55   (parse_decimal)   SEVERITATE P2
--------------------------------------------------------------------------------
      54|     elif "," in text:  # 1234,56
      55|         text = text.replace(".", "").replace(",", ".")
  Cod mort: aceasta ramura este atinsa doar cand NU exista "." in text (cazul in
  care apar ambele a fost consumat la linia 49), deci .replace(".", "") nu poate
  gasi niciodata nimic. Inofensiv, dar inselator - sugereaza o sanitizare care nu
  are loc.
  Soluție: stergeti operatia fara efect sau restructurati explicit cele trei ramuri.

--------------------------------------------------------------------------------
F-17  app/etl/normalizers.py:71-76   (parse_int)   SEVERITATE P2
--------------------------------------------------------------------------------
      76|     return int(number)
  int() pe un Decimal trunchiaza catre zero: "12.9" salariati -> 12, "-0.5" -> 0.
  Docstring-ul documenteaza trunchierea, dar combinat cu absenta completa a unei
  reguli de interval pentru nr_salariati (F-06) inseamna ca numere fractionare si
  negative de angajati ajung in DB (models/firma.py:67 Integer) fara niciun
  diagnostic.
  Soluție: folositi quantize(Decimal(1), ROUND_HALF_UP) si validati >= 0.

--------------------------------------------------------------------------------
F-18  app/etl/normalizers.py:216-237   (normalize_localitate)   SEVERITATE P2
--------------------------------------------------------------------------------
      235|     if judet and lowered == _key(judet):
     236|         return judet
      237|     return text[:1].upper() + text[1:]
  Doua probleme. (a) Linia 235 confunda orasul cu judetul: o localitate al carei
  nume este egal cu judetul (orasul "Cluj" fata de judetul "Cluj") este inlocuita cu
  sirul judetului, pierzand orasul. (b) Linia 237 pune majuscula doar la primul
  caracter si lasa restul neatins, deci o valoare din sursa scrisa cu MAJUSCULE
  ("TECUCI") ramane "TECUCI", in timp ce una mixta devine "Tecuci" - prezentare
  inconsistenta a aceleiasi valori.
  Soluție: title-case cu regula care tine cont de diacritice si pastrati orasul si
  judetul ca campuri distincte.

--------------------------------------------------------------------------------
F-19  app/etl/normalizers.py:175-183   (_JUDET_ALIASES)   SEVERITATE P2
--------------------------------------------------------------------------------
      "sector 1".."sector 6" -> "București"
  Maparea tuturor celor sase sectoare ale Bucurestiului pe judet pierde sectorul,
  care este singura granularitate geografica semnificativa pentru cazul de
  utilizare enuntat al proiectului ("domenii insuficient reprezentate la nivelul
  unui oras", context normalizers din testing/README.md). Odata colapsat, sectorul
  nu mai poate fi recuperat.
  Soluție: pastrati sectorul ca field normalizat separat sau in localitate.

--------------------------------------------------------------------------------
F-20  app/etl/validators.py:52-58   (validate_financial)   SEVERITATE P2
--------------------------------------------------------------------------------
      56|     if abs(value) > MAX_REASONABLE_VALUE:
  Exista doar o limita superioara de magnitudine. Cifra de afaceri negativa pentru
  o firma (imposibila, in afara de corectii) si o pierdere de 10^11 RON sunt
  acceptate.
  Soluție: adaugati un domeniu per camp (cifra_afaceri >= 0) si un plafon cu sens de
  business, in loc de un singur 10^12 pentru toate.

--------------------------------------------------------------------------------
F-21  app/etl/validators.py:12   (MAX_REASONABLE_VALUE)   SEVERITATE P2
--------------------------------------------------------------------------------
      12| MAX_REASONABLE_VALUE = Decimal("1_000_000_000_000")  # 1 trilion RON
  Comentariul este gresit pentru uzul romanesc: 10^12 este un MILIARD (un bilion) in
  conventia scarii lungi folosita in romana ("un trilion" = 10^18). Un cititor care
  are incredere in comentariu va dimensiona gresit pragul cand valoarea va fi
  ajustata.
  Soluție: corectati comentariul sau exprimati valoarea ca Decimal("1e12").

--------------------------------------------------------------------------------
F-22  app/etl/validators.py:61-73   (Rejection, collect_issues)   SEVERITATE P2
--------------------------------------------------------------------------------
  Dataclass-ul Rejection (liniile 61-69) si collect_issues() (liniile 71-73) nu
  sunt folosite nicaieri in cod (verificat prin grep). pipeline.py foloseste in
  schimb dicte-uri ad-hoc (pipeline.py:303: {"motiv": ..., "linie": ...,
  "cui_brut": ...}). API mort care invita la un al doilea model de respingere,
  divergent.
  Soluție: stergeti, sau folositi-l in pipeline/_add_rejection si write_rejected.

--------------------------------------------------------------------------------
F-23  app/etl/pipeline.py:208-216   (enrich_identificare)   SEVERITATE P2
--------------------------------------------------------------------------------
      208|         wanted = set(companies)
      ...
     216|             if cui is None or cui not in wanted:
     217|                 if cui is None:
     218|                     reasons["cui_lipsa_sau_nevalid"] += 1
     219|                 continue
  Firmele prezente in fisierul de identificare, dar absente din fisierul de
  bilanturi, sunt eliminate FARA contor. Raportul nu poate raspunde la intrebarea
  "cate firme inregistrate nu au bilant" - o intrebare centrala pentru proiect
  (are_bilant exista in schema exact pentru asta, models/firma.py:70, dar nimic nu
  creeaza vreodata o inregistrare cu are_bilant=False; vezi F-24).
  Soluție: numarati reasons["identificare_fara_bilant"] += 1.

--------------------------------------------------------------------------------
F-24  app/etl/pipeline.py:178 vs app/models/firma.py:70   SEVERITATE P2
--------------------------------------------------------------------------------
      pipeline.py:178      are_bilant=True
      models/firma.py:70   are_bilant: Mapped[bool] = mapped_column(Boolean, default=True)
  FirmaRecord declara are_bilant: bool = False (pipeline.py:71), dar singurul apel
  al constructorului seteaza True necondiționat (linia 178), iar coloana din DB are
  valoarea implicita True. are_bilant este deci o constanta, niciodata False, iar
  report.acoperire["firme_cu_bilant"] (linia 255) este mereu egal cu firme_output.
  Discriminator mort + o metrica de acoperire care nu poate arata niciodata un
  deficit.
  Soluție: creati inregistrari doar de identificare cu are_bilant=False, sau
  eliminati coloana si linia de acoperire inselatoare.

--------------------------------------------------------------------------------
F-25  app/etl/pipeline.py:122   (EtlPipeline.__init__)   SEVERITATE P2
--------------------------------------------------------------------------------
      120|     def __init__(self, an_fiscal: int, out_dir: str | Path = "data/output") -> None:
      122|         self.out_dir = Path(out_dir)
  self.out_dir este atribuit si nu este citit niciodata: run() scrie output-urile
  folosind parametrul la nivel de modul out_dir (liniile 397, 406-410). Stare moarta
  care sugereaza ca pipeline-ul detine locatia de output, cand de fapt nu o face.
  Soluție: eliminati-l, sau mutati metodele de scriere in clasa si folositi-l
  efectiv.

--------------------------------------------------------------------------------
F-26  app/etl/pipeline.py:166   (read_bilanturi)   SEVERITATE P2
--------------------------------------------------------------------------------
     166|                 cui=cui,  # type: ignore[arg-type]
  O suprimare de eroare de tip pe cheia primara. Invariantul "cui nu este None
  aici" este garantat doar de apelul validate_cui() de 25 de linii mai sus (liniile
  141-145); verificatorul de tip nu poate vedea asta. Orice refactor care
  reordoneaza acele apeluri produce in silentiu inregistrari cu cui=None.
  Soluție: restrangeti explicit (assert cui is not None, sau restructurati) in loc
  sa suprimati.

--------------------------------------------------------------------------------
F-27  app/etl/pipeline.py:267-275   (finalize, reconciliere)   SEVERITATE P2
--------------------------------------------------------------------------------
     272|             "suma_cifra_afaceri": str(total_ca),
     273|             "suma_profit_net": str(total_profit),
  Acelasi raport amesteca doua conventii de numere: record_to_json() emite numere
  JSON reale (prin _json_number, liniile 331-336), in timp ce reconcilierea emite
  Decimal ca SIRURI. Un consumator care sumeaza ambele trebuie sa trateze special
  cazurile. De asemenea, liniile 269-270 filtreaza cu "if rec.cifra_afaceri"
  (truthiness), ceea ce este in regula pentru None, dar ar sari in silentiu un zero
  - irelevant pentru suma, inselator pentru cititor.
  Soluție: folositi _json_number() si aici, si "is not None" in loc de truthiness.

--------------------------------------------------------------------------------
F-28  app/etl/pipeline.py:308-314   (_add_unit_warning)   SEVERITATE P2
--------------------------------------------------------------------------------
     312|         if len(valori) < 100:
     313|             return
     314|         p99 = valori[int(len(valori) * 0.99)]
  p99 nearest-rank cu index int(n*0.99): pentru n=100 indexul este 99, adica
  MAXIMUL, deci testul "p99" degenereaza intr-un test de maxim exact la dimensiunea
  minima a esantionului, iar pentru n<199 este deviat in sus. Pragurile 100 si 10M
  sunt numere magice fara constante numite, iar functia returneaza in silentiu (fara
  avertisment inregistrat) cand esantionul este prea mic - deci QA nu poate distinge
  "unitati confirmate" de "date insuficiente".
  Soluție: folositi statistics.quantiles sau un nearest-rank documentat cu
  math.ceil, expuneti pragurile ca constante si inregistrati un avertisment explicit
  "unitate_neconfirmata" in cazul esantionului mic.

--------------------------------------------------------------------------------
F-29  app/etl/pipeline.py:397-414   (run)   SEVERITATE P2
--------------------------------------------------------------------------------
  (a) Linia 397 scrie firme_AAAA_staging.csv cu ACELEASI inregistrari si ACEESI
      schema ca output-ul de la linia 406 - un duplicat identic octet cu octet,
      2x I/O pe un set mare de date si nicio valoare pentru reprocesare (comentariul
      de la linia 396 justifica staging-ul prin "debugging si reprocesare", dar
      continutul este final, nu intermediar).
  (b) Linia 374 write_json() construieste intreaga lista de payload in memorie
      ([record_to_json(r) for r in records] apoi json.dumps pe tot string-ul) - o a
      treia materializare completa, risc de OOM la scara nationala.
  (c) Linia 411 scrie raportul cu un report_path.write_text gol, in timp ce
      "fratii" trec prin write_csv/write_json - tratare inconsistenta a erorilor
      (encoding, crearea directorului) intre trei output-uri ale aceleiasi rulari.
  (d) run() nu scrie niciodata fisierul de dovezi ale respingerilor; cli.py:46-48 o
      face separat, deci orice alt apelant pierde dovezile in silentiu.
  Soluție: scrieti staging-ul din inregistrarile de dinainte de finalizare (sau
  eliminati staging-ul); streamati JSON-ul cu json.dump direct in fisierul deschis;
  unificati writer-ele; mutati write_rejected in run().

--------------------------------------------------------------------------------
F-30  app/etl/pipeline.py:184-186   (read_bilanturi, dedup)   SEVERITATE P2
--------------------------------------------------------------------------------
     184|                 if _richness(record) <= _richness(companies[cui]):
     185|                     continue
  _richness (liniile 322-328) numara doar 4 din cele 18 campuri (cifra_afaceri,
  profit_net, nr_salariati, cod_caen) si ignora denumire/judet/localitate/stare -
  adica exact campurile pe care enrich_identificare le completeaza mai tarziu.
  Pentru ca deduplicarea ruleaza INAINTE de imbogatire (run(), liniile 390-392), un
  rand financiar "bogat" cu denumire nula poate invinge un duplicat complet. De
  asemenea, la egalitate castiga in silentiu PRIMUL rand, iar raportul numara doar
  un duplicat.
  Soluție: comparati pe un scor de completitudine definit peste toate campurile
  populate si logati ce campuri au decis alegerea (sau cel putin inregistrati CUI-ul
  in esantion).

--------------------------------------------------------------------------------
F-31  app/etl/loaders.py:44   (load_to_db)   SEVERITATE P2
--------------------------------------------------------------------------------
      44|     rows = list(records)
  Intregul set de date este materializat inainte de impartirea in bucati, anuland
  proiectarea pe bucati si semnatura Iterable. Pentru 1M de firme cu 18 zecimale
  aceasta inseamna sute de MB tinuti in memorie deodata.
  Soluție: iterati bucata cu bucata cu itertools.islice si nu construiti niciodata
  lista completa.

--------------------------------------------------------------------------------
F-32  app/etl/loaders.py:46 + 76 + 106-107   (load_to_db)   SEVERITATE P2
--------------------------------------------------------------------------------
  (a) linia 46: un singur session_scope() acopera intreaga incarcare, deci un set
      national de date tine o singura tranzactie de scriere (cu lacatele si WAL-ul
      ei) pe toata durata rularii. O eroare la bucata 900/1000 da rollback la tot,
      fara raport de progres.
  (b) linia 76: rezultatul lui session.execute(firma_stmt) este aruncat, apoi linia
      106 face total += len(chunk) - numarul returnat "inserted" reprezinta randuri
      de INTRARE, nu randuri afectate, deci cli.py:66 afiseaza un numar care nu
      inseamna "upsertate".
  (c) linia 107: logger.info la fiecare bucata - 1.000 de linii de log pentru 1M de
      randuri.
  Soluție: commit la fiecare bucata (sau la fiecare N bucati), returnati suma
  result.rowcount, logati la nivel debug sau la fiecare a 10-a bucata.

--------------------------------------------------------------------------------
F-33  app/etl/loaders.py:63-76   (load_to_db)   SEVERITATE P2
--------------------------------------------------------------------------------
      64|             firma_stmt = firma_stmt.on_conflict_do_update(
      65|                 index_elements=[Firma.cui],
      66|                 set_={
      67|                     "denumire": firma_stmt.excluded.denumire,
  Acest cod re-leaga acelasi nume in timp ce il refera in interiorul apelului.
  Functioneaza (dict-ul de argumente este evaluat fata de instructiunea insert
  preexistenta, deci .excluded se rezolva corect), dar este fragil si foarte greu
  de revizuit: orice reordonare sau o "simplificare" facuta de editor transforma
  .excluded intr-un atribut al constructului ON CONFLICT si crapa la runtime.
  Soluție: insert_stmt = insert(...); upsert_stmt =
  insert_stmt.on_conflict_do_update(set_={... insert_stmt.excluded ...}) - cu doua
  nume distincte.

--------------------------------------------------------------------------------
F-34  app/models/firma.py:42-45 cu app/etl/loaders.py:92-105   SEVERITATE P2
--------------------------------------------------------------------------------
      43|     actualizat_la: Mapped[datetime] = mapped_column(
      44|         DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
      45|     )
  Upsert-ul este executat ca un INSERT ... ON CONFLICT DO UPDATE la nivel Core, cu
  clauza SET listata explicit (loaders.py:66-74). SQLAlchemy nu adauga valorile
  implicite onupdate la nivel de coloana intr-o clauza SET de tip ON CONFLICT DO
  UPDATE pe care o furnizati dumneavoastra. Consecinta: pentru o firma EXISTENTA
  randul este actualizat, dar actualizat_la nu este niciodata reimprospatat (doar
  server_default-ul lui creat_la se aplica la inserarea initiala). Orice interogare
  de "prospetime a datelor" pe aceasta coloana este atunci gresita.
  Soluție: adaugati "actualizat_la": func.now() in dict-ul set_, sau folositi un
  trigger la nivel de baza de date. (Recomandat sa confirmati cu versiunea de
  SQLAlchemy efectiv instalata.)

--------------------------------------------------------------------------------
F-35  app/models/firma.py:61   SEVERITATE P2
--------------------------------------------------------------------------------
      61|     cui: Mapped[int] = mapped_column(BigInteger, ForeignKey("firme.cui", ondelete="CASCADE"), index=True)
  index=True creeaza ix_firma_financiar_cui, dar UniqueConstraint pe
  ("cui", "an_fiscal") de la linia 55 creeaza deja un index unic a carui prima
  coloana este cui si care serveste integral cautarile pe cui (si verificarile FK).
  Un index este redundant: amplificare a scrierilor pe cea mai fierbinte tabela si
  spatiu suplimentar.
  Soluție: eliminati index=True de la linia 61.

--------------------------------------------------------------------------------
F-36  app/models/firma.py   (indexuri si constrangeri, liniile 34-40, 54-58, 70)   P2
--------------------------------------------------------------------------------
  (a) SAPTE indexuri separate pe o singura coloana in firme (denumire, cod_caen,
      caen_diviziune, domeniu, judet, localitate) - plauzibil pentru filtrele din
      frontend, dar nu exista un index compus pentru tiparul real de interogare
      (filtrare dupa judet SI sortare dupa profit, care sta in cealalta tabela),
      deci API-ul va avea oricum nevoie de un join + sort; costul este platit la
      fiecare upsert.
  (b) Nicio CheckConstraint nicaieri: stare accepta orice sir, in ciuda vocabularului
      inchis impus in normalizers.py:244-268; nr_salariati accepta negative;
      an_fiscal accepta 0 sau 99999. Invariantii la nivel de aplicatie nu sunt
      aparati la nivelul stocarii.
  (c) FirmaFinanciar nu are deloc creat_la/actualizat_la - nicio urma de audit pe
      tabela care tine cifrele.
  Soluție: adaugati CheckConstraints, oglinditi vocabularul lui stare ca Enum/CHECK
  si adaugati timestamp-uri in FirmaFinanciar.

--------------------------------------------------------------------------------
F-37  app/database.py:26-32   (get_session)   SEVERITATE P2
--------------------------------------------------------------------------------
      26| def get_session() -> Iterator[Session]:
      29|     try:
      30|         yield session
      31|     finally:
      32|         session.close()
  Dependinta FastAPI nu face niciodata commit si nici rollback - doar inchide. O
  ruta care scrie si se bazeaza pe dependinta (utilizarea documentata, linia 4)
  pierde in silentiu scrierea, pentru ca close() face rollback la tranzactia
  deschisa. In cod exista acum doua semanticii de sesiune (get_session: fara commit,
  session_scope: cu commit), fara nimic in nume care sa avertizeze apelantul.
  Soluție: redenumiti in get_read_session() si documentati intentia de doar citire,
  sau faceti commit explicit si adaugati rollback pe exceptie.

--------------------------------------------------------------------------------
F-38  app/utils/logging.py:11-13 + 23   (setup_logging)   SEVERITATE P2
--------------------------------------------------------------------------------
      11|     if root.handlers:  # evita duplicarea la import repetat
      12|         root.setLevel(level.upper())
      13|         return
      ...
      23|     root.setLevel(level.upper())
  Doua defecte. (a) Un LOG_LEVEL invalid (o greseala de tastare in .env este un
  scenariu realist) face ca logging.setLevel() sa ridice
  ValueError("Unknown level: ...") - iar apelul se face la importul lui
  app/main.py:15, deci API-ul nu porneste, cu un stack trace care nu pomeneste
  configurarea. (b) Cand exista deja handler-e (ale uvicorn sau pytest), formatul
  definit mai jos nu este niciodata aplicat, deci formatul de log al proiectului nu
  se aplica in silentiu in acele contexte.
  Soluție: validati fata de logging.getLevelNamesMapping() cu fallback si
  avertisment, si folositi logging.basicConfig(..., force=True) sau atasati
  handler-ul indiferent.

--------------------------------------------------------------------------------
P3 - CONSISTENTA, DOCUMENTATIE, IGIENA
================================================================================

F-39  app/etl/pipeline.py:179   f"MF/bilanturi" - f-string fara placeholder.
      Regula ruff F541 este activata (pyproject.toml:17 selecteaza "F") si ar
      semnala-o; nimic nu ruleaza ruff (vezi F-48 / B-01). Soluție: eliminati
      prefixul f.

F-40  app/etl/pipeline.py:19   `from typing import Iterable` - depreciat din PEP
      585; regula ruff UP035 (activata prin "UP", pyproject.toml:17) cere
      collections.abc.Iterable. Acelasi tipar este corect in loaders.py:7, deci
      codul este inconsistent cu el insusi. F-39 si F-40 sunt dovada ca linter-ul
      configurat nu a fost niciodata rulat.

F-41  Noua linii depasesc limita configurata de 100 de caractere
      (app/etl/cli.py:68 - 118 caractere; app/etl/loaders.py:25 - 111; loaders.py:28
      - 106; app/etl/pipeline.py:105 - 107; pipeline.py:265 - 103; pipeline.py:280
      - 111; app/etl/readers.py:225 - 103; readers.py:260 - 115;
      app/models/firma.py:61 - 105), in timp ce pyproject.toml:13 seteaza
      line-length = 100 si pyproject.toml:18 IGNORA E501. Setarea este decorativa:
      lungimea liniei nu este nici impusa, nici respectata consecvent.

F-42  app/etl/caen.py:14-36   SECTION_NAMES sunt scrise FARA diacritice romanesti
      ("Agricultura, silvicultura si pescuit", "Productia si furnizarea de
      energie"), in timp ce normalizers.py:4 enunta conventia proiectului ca
      "diacritice romanesti corecte". Aceste siruri ajung in UI ca `domeniu`
      (pipeline.py:169) - deci exact atributul pe care il afiseaza frontend-ul este
      cel care incalca conventia. Soluție: "Agricultură, silvicultură și pescuit",
      "Producția și furnizarea de energie" etc.

F-43  app/etl/caen.py:71-73   Proprietatea CaenInfo.is_known nu este folosita
      niciodata (verificat). API mort.

F-44  app/etl/caen.py:97   domeniu=SECTION_NAMES.get(sectiune) if sectiune else None
      Conditia este redundanta: .get() intoarce deja None pentru o cheie falsy. De
      asemenea, section_for_division (76-85) este o scanare liniara a 21 de
      intervale, invocata o data per inregistrare (pipeline.py:149) - aproximativ
      21M de comparatii pentru 1M de randuri. Un dict precalculat cu 99 de intrari,
      sau un lru_cache pe functie, elimina ambele probleme.

F-45  app/etl/readers.py:70-81 vs 57-67   RawBilant/RawIdentificare sunt dataclass-uri
      mutabile, in timp ce FileProfile (linia 57) este frozen - imutabilitate
      inconsistenta pentru obiecte care sunt transport pur. Minor, dar inghetarea
      tipurilor de rand brut protejeaza impotriva mutarii accidentale intre reader si
      pipeline.

F-46  app/etl/readers.py:260-282   iter_identificare duplica ~40 de linii din
      iter_bilant (liniile 225-257): acelasi schelet sniff/mapping/generator/limit,
      cu o clasa de rand diferita. Orice corectie la logica de limit (F-47) sau la
      tratarea header-ului (F-11) trebuie aplicata de doua ori - si astazi deja
      este (bug-ul de limit exista in ambele, liniile 245 si 271).

F-47  app/etl/readers.py:245 si 271   `if limit and total > limit` - limit=0 este
      falsy, deci "--limit 0" inseamna FARA LIMITA, opusul oricarei interpretari
      rezonabile, in timp ce cli.py:88 il documenteaza ca "doar primele N randuri".
      Folositi `if limit is not None and total > limit`.

F-48  app/etl/loaders.py:13-14
          if TYPE_CHECKING:  # doar pentru tipuri, ca sa nu depindem de SQLAlchemy la import
              pass
      Un bloc conditional gol. Cod mort care se citeste ca si cum s-ar deferi un
      import. Stergeti.

F-49  app/etl/cli.py:63-69 prinde doar ModuleNotFoundError. O baza de date lipsa,
      un DATABASE_URL gresit sau o conexiune refuzata ridica OperationalError si
      utilizatorul primeste un traceback brut in loc de "nu pot incarca in DB:
      <motiv>". Prindeti SQLAlchemyError in jurul apelului si raportati-l.

F-50  app/etl/cli.py:50-61   Raportul din CLI afiseaza citite, respingeri,
      reconciliere si avertismente, dar omite anomalii, valori_nule, acoperire,
      duplicate si fisiere_sursa - cinci din cele unsprezece sectiuni ale
      QualityReport (pipeline.py:83-93), inclusiv contoarele de anomalii pe care
      F-06/F-08 exista ca sa le produca. Operatorul vede partea cea mai putin
      diagnostica a raportului; cel complet este doar in fisierul JSON. Adaugati un
      --verbose sau afisati acoperire + anomalii necondiționat.

F-51  app/config.py:3-4 vs 25-27 si 44-49
      3| Se citeste din variabile de mediu / fisier `.env`. Nu se pun niciodata
      4| parole sau chei direct in cod.
     25|         database_url: str = (
     26|             "postgresql+psycopg://galabizz:galabizz@localhost:5432/galabizz"
     27|         )
      Regula proprie a modulului este incalcata doua linii mai jos, de doua ori
      (ramura pydantic liniile 25-27, ramura dataclass liniile 44-49). Confort
      local de dezvoltare, dar este tot un credential literal intr-un fisier
      urmarit de git, iar .env.example:12 il duplica. Soluție: valoare implicita
      fara credentiale, sau o valoare goala care ridica o eroare de configurare
      clara.

F-52  app/config.py:13-33   Doua definitii complete ale Settings (pydantic vs
      fallback dataclass) cu 21 de declaratii de camp duplicate. Au deviat deja in
      silentiu ca comportament: versiunea pydantic converteste si valideaza tipurile
      pentru CORS_ORIGINS/DATA_*, versiunea dataclass nu face nici una, nici alta
      (data_raw_dir este un apel Path() brut, fara conversie de env dincolo de str).
      `except ModuleNotFoundError` de la linia 33 este de asemenea prea larg: inghite
      un ModuleNotFoundError ridicat IN INTERIORUL pydantic_settings pentru o
      dependinta tranzitiva lipsa, degradand in silentiu la ramura nevalidata.
      Soluție: faceti pydantic-settings o dependinta obligatorie (este deja in
      requirements.txt:5) si stergeti fallback-ul.

F-53  app/config.py:22 si 40   api_v1_prefix este declarat in ambele definitii
      Settings si nu este referit NICIERI in cod (verificat: exista doar cele doua
      definitii). main.py nu monteaza niciun router si nu foloseste niciodata
      prefixul, deci contractul de versiune al API-ului din docs/api-contract.md nu
      este implementat. Configurare moarta care implica existenta unei
      functionalitati.

F-54  app/schemas/firma.py:39-41
      39|     id: int = Field(description="CUI-ul firmei (cheie primara)")
      41|     cui: str = Field(description="CUI ca string, fara prefix RO")
      Aceeasi identitate este expusa de doua ori, cu tipuri diferite, si un al
      treilea tip in DB (BigInteger). Un frontend trebuie sa decida pe care il
      foloseste ca cheie; JSON-ul livrat de ETL are cui ca int (pipeline.py:342),
      in timp ce API-ul promite str. Acest lucru va produce o nepotrivire reala
      prima data cand un client trimite un CompanyOut inapoi intr-o interogare.
      Soluție: alegeti o singura reprezentare per strat si documentati maparea.

F-55  app/schemas/firma.py:50   net_margin este documentat ca "(0..1)" dar nu are
      nicio constrangere, in timp ce coloana de stocare este Numeric(10, 4)
      (models/firma.py:66), care accepta fara probleme 999999.9999. Nimic nu impune
      domeniul documentat nicaieri. Adaugati Field(ge=-1, le=1) sau un validator.

F-56  app/schemas/firma.py:86-90   PageMeta.page/page_size nu au limite inferioare
      sau superioare (page=0, page_size=1000000 sunt valide), si nu exista nicio
      utilizare a PaginatedResponse. Soluție: Field(ge=1), Field(ge=1, le=100).

F-57  app/schemas/firma.py:69 vs 78   Inconsistenta de denumire in acelasi modul:
      DomainOut.companies_count vs StatisticsOut.total_companies,
      DomainOut.total_revenue vs StatisticsOut.total_revenue (consistent), dar
      companies_count/total_companies denumesc diferit acelasi concept.
      Frontend-ul va avea nevoie de doua reguli pentru o singura idee.

F-58  app/schemas/firma.py:42   `address: str | None` nu are nicio sursa nicaieri in
      ETL (FirmaRecord are judet/localitate dar nu address, pipeline.py:56-61) - un
      camp de API permanent nul.

F-59  app/database.py:4   Typo "sesssion" in docstring-ul modulului. Cosmetic, dar
      acest docstring este singura descriere a contractului de dependency injection.

F-60  app/models/firma.py:31 vs 53   Denumirea tabelelor este inconsistenta:
      "firme" (plural romanesc) vs "firma_financiar" (singular + romanesc). Alegeti
      o conventie inainte ca migratiile alembic sa o fixeze.

================================================================================
SUITA DE TESTE SI LACUNE DE ACOPERIRE
================================================================================

  Cele trei fisiere de test totalizeaza 290 de linii fata de 1.724 de linii de cod
  de aplicatie. Calitatea a ceea ce exista este buna: parametrizata, denumita dupa
  regula de business pe care o protejeaza, iar test_pipeline.py este o rulare
  end-to-end reala pe fixture-uri.

T-01  Niciun test nu acopera app/etl/loaders.py - intreaga cale PostgreSQL
      (load_to_db, idempotenta upsert-ului, write_rejected) este netestata.
      Afirmatia centrala a modulului, "rerularea ETL nu creeaza duplicate"
      (loaders.py:34), este sustinuta doar de un docstring.

T-02  Niciun test nu acopera app/etl/cli.py, app/config.py, app/database.py,
      app/main.py (/health). httpx este in requirements.txt:17 dar nu exista niciun
      test de API.

T-03  tests/test_normalizers.py:65 afirma normalize_caen(62) == "0062", fixand in
      test comportamentul de fabricare a codurilor descris in F-09.

T-04  Niciun test pentru ambiguitatea parse_decimal din F-01: "0.500" -> 500,
      "2.500" -> 2500, "1.000" -> 1000 nu sunt afirmate nicaieri.

T-05  tests/test_validators.py:49 foloseste Decimal("9e15") dar nu testeaza
      niciodata exact limita MAX_REASONABLE_VALUE (10^12) - singura valoare la care
      operatorul de comparatie (>) conteaza este netestata.

T-06  tests/test_validators.py:36-38 afirma doar `!= -1`, o afirmatie slaba care
      trece pentru orice cifra gresita; nu poate detecta o eroare de ponderi.
      Afirmati cifra efectiva (2 pentru 1590082, 3 pentru 13267213).

T-07  Niciun test pentru euristicile din readers.py dincolo de un singur caz fericit
      (test_pipeline.py:129-133): _detect_delimiter pe un fisier cu o singura
      coloana, _read_head pe un fisier cp1250, _read_head pe un fisier UTF-8 al
      carui octet 16.384 taie un diacritic (F-03), _is_header cu mai putin de 2
      indicii.

T-08  Niciun test pentru bug-ul de header cu linie goala la inceput (F-11), pentru
      randurile scurte/trunchiate (F-04), sau pentru un fisier cu layout gresit de
      coloane (F-13).

T-09  test_pipeline.py:105-121 verifica tuplul de header CSV si lungimea JSON, dar
      nu afirma niciodata ca CSV si JSON contin aceleasi campuri - exact asa a
      supravietuit F-07.

T-10  test_pipeline.py:124 hardcodeaza report["citite"]["bilant_linii"] == 7, iar
      linia 42 hardcodeaza == 5 firme: testul se strica ori de cate ori creste
      fixture-ul, chiar daca comportamentul este neschimbat. Cuplare fragila la
      fixture.

T-11  Fixture-ul la nivel de modul `result` (test_pipeline.py:25-36) imparte o
      singura rulare run() intre toate testele, inclusiv un QualityReport mutabil.
      Testele sunt deci dependente de ordine, iar un test viitor care modifica
      raportul le va corupe pe cele vecine.

T-12  Niciun test bazat pe proprietati/fuzz pentru parse_decimal sau pentru
      validatorul CUI, exact cele doua functii unde acoperirea exhaustiva a
      cazurilor limita merita (hypothesis nu este in requirements.txt).

================================================================================
CONSTATĂRI DE BUILD, LINT, DEPENDINTE SI PROCES
================================================================================

B-01  Nu exista CI. Nu exista directorul .github pe acest branch (verificat): nimic
      nu ruleaza pytest sau ruff. Combinat cu F-39/F-40 (cod pe care linter-ul
      configurat l-ar respinge), acest lucru confirma ca pragul de calitate exista
      doar pe hartie.

B-02  Nu exista verificare de tipuri. mypy/pyright lipseste din requirements.txt si
      din pyproject.toml, desi codul este complet adnotat si se bazeaza pe un
      # type: ignore (F-26) pe care doar un verificator l-ar valida. Investitia in
      adnotari nu produce momentan nicio verificare.

B-03  pyproject.toml:12-18 configureaza ruff (line-length 100, select E,F,I,UP,B)
      dar linia 18 ignora E501, deci setarea de lungime a liniei nu are efect -
      vezi F-41. Nu exista [tool.ruff.format] si niciun formatter configurat.

B-04  alembic este cerut (requirements.txt:9) si backend/README.md:104 arata un
      director migrations/, dar NU exista alembic.ini, nici director migrations/ si
      nicio revizie pe branch (verificat). Schema exista doar ca modele SQLAlchemy,
      fara nicio modalitate de a o crea sau versiona intr-un mediu real.

B-05  httpx (requirements.txt:17) este nefolosit (fara teste de API, fara cod de
      client), iar python-dotenv (linia 13) este redundant fata de
      pydantic-settings (linia 5), care citeste deja .env. Ambele sunt cost de
      instalare si de suprafata CVE pentru nimic.

B-06  Toate dependintele sunt intervale nepinuite (>=): fastapi>=0.110,
      SQLAlchemy>=2.0, pydantic>=2.6, psycopg[binary]>=3.1. Un build astazi si unul
      peste sase luni nu vor fi identice, iar o schimbare Pydantic v3 sau SQLAlchemy
      2.1 ar fi preluata automat. Soluție: pinati cel putin versiunile majore, sau
      livrati un lock file.

B-07  Dependintele sunt declarate de doua ori, cu continut diferit: requirements.txt
      (runtime) si pyproject.toml (care are metadate [project] dar NICIO cheie
      dependencies). Metadatele de impachetare sunt incomplete, deci `pip install .`
      instaleaza un backend fara dependinte.

B-08  backend/README.md:114 afirma "fisierul `app/main.py` nu exista inca" - dar
      app/main.py exista si este o aplicatie FastAPI functionala de 35 de linii
      (liniile 17-35). README-ul listeaza de asemenea directoare care nu exista
      (repositories/, routes/, services/, migrations/, liniile 98-104). Linia 110
      spune totusi ca structura este un plan, deci este derivare a documentatiei,
      nu o minciuna - dar primul lucru pe care il citeste un contributor nou este
      gresit.

B-09  .gitignore:14-18 ignora data/raw/ si data/staging/ (atat cu prefix cat si
      fara) dar NU data/output/ - care este directorul in care pipeline-ul scrie
      implicit (pipeline.py:120, 383). Fisierele generate firme_AAAA.csv si .json
      (potential foarte mari) pot fi deci commitate din greseala. Soluție: adaugati
      backend/data/output/ si data/output/.

================================================================================
JURNAL DE VERIFICARE - ce a fost executat si ce ramane neverificat
================================================================================

  Executat (in afara repository-ului, niciun fisier din niciun branch atins):
    * Implementarea cifrei de control CUI comparata cu doua CUI-uri reale cunoscute
      si cu un tipar alternativ de ponderi -> implementarea din repository este
      CORECTA; nu este raportata ca defect.
    * Logica exacta a ramurilor din parse_decimal re-executata pe 24 de intrari ->
      F-01 si F-16 confirmate empiric, coruperea de tipul ".500 -> 500" reprodusa.
    * Scorul din _detect_delimiter re-executat pe esantioane cu caret, cu punct si
      virgula, cu virgula si cu o singura coloana -> detectat corect in toate
      patru; retrogradat din bug suspectat in F-14 (doar risc structural).
    * Afirmatiile de cod mort (Rejection, collect_issues, CaenInfo.is_known,
      api_v1_prefix, self.out_dir) confirmate prin grep pe branch.
    * Incarcarile de linie prea lungi masurate mecanic (9 linii > 100 caractere).
    * Absenta .github, alembic.ini, migrations/ confirmata prin listarea
      directoarelor.

  Neverificat, enuntat ca rationament si nu ca fapt:
    * F-34 (SQLAlchemy nu aplica onupdate la nivel de coloana in interiorul
      ON CONFLICT DO UPDATE): comportament documentat al SQLAlchemy, dar ar trebui
      confirmat pe versiunea instalata printr-un test cu doua rulari inainte de a
      actiona.
    * Rata de "1 din 3" din F-03 este o estimare a cat de des un offset fix de
      16.384 de octeti taie un caracter de 2 octeti, nu o cifra masurata; defectul
      in sine (decodare stricta a unui prefix trunchiat) este sigur.
    * Intervalele de sectiuni CAEN Rev.2/Rev.3 (app/etl/caen.py:39-61): tabelul de
      intervale se potriveste cu Rev.2; docstring-ul modulului afirma ca maparea
      este valida pentru ambele revizii, ceea ce nu a fost verificat independent
      fata de nomenclatorul Rev.3 si este semnalat doar ca risc de documentatie.

--------------------------------------------------------------------------------
TOP 10 ACȚIUNI, IN ORDINE
--------------------------------------------------------------------------------
   1. F-01  Opriti ghicirea conventiei zecimale per valoare (corupere 1000x).
   2. F-02  Nu cititi fisiere intregi pentru a inspecta 16 KB.
   3. F-03  Decodati proba cu errors="ignore"/"replace" ca UTF-8 sa nu fie
            detectat gresit ca cp1250 (diacriticele sunt produsul).
   4. F-04  Numarati randurile trunchiate si octetii nedecodabili in loc sa
            produceti in silentiu None.
   5. F-07  Faceti CSV si JSON sa contina aceleasi campuri; adaugati un test de
            egalitate.
   6. F-08  Dezvaluiti trunchierea respingerilor in raport, sau eliminati plafonul.
   7. F-09  Opriti fabricarea codurilor CAEN cu zfill; corectati testul care o
            fixeaza.
   8. F-10  Adaugati limita superioara lipsa la validarea CUI.
   9. F-11  Sariti header-ul dupa continut, nu dupa indexul inregistrarii.
  10. B-01/B-03  Activati ruff + pytest in CI - doua reguli configurate sunt
            incalcate chiar pe acest branch, ceea ce dovedește ca pragul nu ruleaza.

================================================================================
SFÂRȘITUL RAPORTULUI - analiza doar-citire a branch-ului backend-etl @ 65ec8e5
Niciun fisier din niciun branch al repository-ului robert-costinnn/GalaBizz nu a
fost creat, modificat sau sters.
================================================================================
