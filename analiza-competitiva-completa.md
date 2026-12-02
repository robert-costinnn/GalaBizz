# GalaBizz câștigă prin metodă, nu prin date

*Analiză competitivă și de strategie de produs. Data cercetării: 2 decembrie 2026. Proiect de master FEEA Galați, disciplina E-Business, Tema 2.*

**Răspunsul pe scurt:** merită construit, dar nu ca „încă o bază de date cu firme” și nici ca „singura platformă care arată ce lipsește în Galați”. Ultima formulare este falsă la data cercetării. **ListaFirme publică deja, gratuit, pentru Galați, un tabel „Concurență” și un tabel „Oportunități: domeniile CAEN nereprezentate deloc”** ([ListaFirme, harta Galați](https://listafirme.ro/harta/galati-galati.htm)). Termene.ro (cu modulul PASP), RisCo (studii sectoriale cu „top județe cu potențial”), targetare.ro și TopFirme acoperă deja căutarea, filtrele, clasamentele și analiza pe CAEN și județe, unele gratuit. Spațiul liber real este mai îngust și mai interesant. Nu am găsit nicio platformă românească care să pună lângă lista de firme **populația, forța de muncă locală și un indicator de cerere** și să explice metoda transparent. Nu am găsit nici una care să **compare sistematic Galațiul cu orașe similare**. Asta nu dovedește că un astfel de produs nu există, ci doar că nu a apărut în sursele verificate. În afara României, combinația există de mult, dar e centrată pe SUA și în mare parte cu plată: Esri Business Analyst calculează „leakage/surplus” din cerere și ofertă, Lightcast folosește coeficientul de localizare (LQ) și analiza shift-share, iar US Census Business Builder (gratuit) combină firme, demografie și forță de muncă cu comparații între zone. Prin urmare, GalaBizz nu inventează o categorie. Adaptează o metodă cunoscută la un oraș românesc, pe date publice cu licență de reutilizare, într-un moment în care Galațiul trece printr-un șoc industrial (Liberty Galați în concordat preventiv, scăderea cifrei de afaceri la Damen) și primește fonduri de diversificare (Tranziție Justă). **Poziționarea recomandată:** *observatorul economic deschis al Galațiului: ce sectoare lipsesc, de ce, dacă există oameni pentru ele și cum arată comparația cu orașe asemănătoare*. Modelul de afaceri plauzibil este B2G/parteneriat instituțional plus rapoarte sectoriale. Abonamentele individuale vin abia ulterior.

> **Cum se citește raportul.** Faptele confirmate au link la sursă. Ipotezele și recomandările sunt marcate explicit („**Ipoteză**”, „**Recomandare**”). Statusurile funcționalităților sunt: **C** = confirmată (văzută pe pagina oficială sau într-o sursă primară, la 2.12.2026); **P** = parțială (există, dar limitată, doar cu cont/plată sau doar dintr-o sursă secundară); **I** = indisponibilă (platforma spune explicit că nu o oferă); **NV** = neverificată (nu am găsit dovezi; **nu** înseamnă că lipsește). Conform regulii echipei, cifrele despre Galați publicate de concurenți sunt marcate „publicat de concurent” și servesc doar la comparație, niciodată ca sursă pentru dimensiunea pieței.

---

## 1. Peisajul competitiv: 6 concurenți direcți, o duzină de indirecți și repere de metodă

Competitorii sunt grupați după răspunsul la întrebarea pe care și-o pune utilizatorul GalaBizz: „ce afacere ar avea succes în Galați și de ce?”. **Direcții** răspund parțial la aceeași întrebare, pe date românești la nivel de firmă, sector și localitate. **Indirecții** rezolvă alte nevoi (verificarea partenerilor, risc de credit, date globale despre firme), dar concurează pentru același buget sau aceeași atenție. **Complementarii** sunt fie surse de date pe care GalaBizz le poate folosi, fie produse străine care servesc drept model de metodă, fără să concureze pe piața din Galați.

### 1.1 Concurenți direcți (România)

**ListaFirme (listafirme.ro, Borg Design, activ din 2004)** este concurentul cel mai apropiat. Pagina publică a hărții economice pentru Galați conține tabelul **„Concurență”** (domeniile CAEN supra-reprezentate față de media națională) și tabelul **„Oportunități: domeniile CAEN nereprezentate deloc”**. Ambele au fost verificate direct în browser pe 2.12.2026 ([ListaFirme, harta Galați](https://listafirme.ro/harta/galati-galati.htm)). Pe pagina principală apar modurile de afișare „Tabel, Statistici, Termodinamic, Proximitate, Excel, Grilă”, selecția după „Oraș / Județ / Domeniu” și filtrele „Financiar, Capital, Organizare, Mărime, Localități, Operator, Stare”, împreună cu afirmațiile de scară „3.7M firme, 800K utilizatori, 24 ani experiență, actualizări zilnice” ([ListaFirme](https://listafirme.ro/)). Clasamentul anual „Top ListaFirme” din 4 noiembrie 2026, pe bilanțurile din 2025, conține topuri pe județe după profitul cumulat și după numărul firmelor profitabile, profitul pe cele 8 regiuni de dezvoltare și hărți. Articolul care îl prezintă spune că utilizatorii își pot construi clasamente personalizate după profit, cifră de afaceri, angajați, domeniu sau localitate ([Revista Biz](https://www.revistabiz.ro/top-listafirme-judetele-cu-cel-mai-mare-profit-cumulat-al-companiilor-si-harta-celor-mai-profitabile-firme-din-romania/)). **Prețuri confirmate pe 2.12.2026:** contul gratuit vine cu 20 de credite la înscriere, „fără export complet de date”; pachetele anuale sunt StartUp (500 credite) la 602 RON/an, Office (1.000 credite) la 987 RON/an și Business (3.000 credite) la 2.094 RON/an; pachetul Nelimitat costă 756 RON/lună ([ListaFirme, pachete](https://listafirme.ro/pachete-acces.asp)). Pagina are comutatoare „fără TVA / cu TVA” și RON/EUR, iar varianta afișată implicit nu a fost verificată. **API v3** (REST/JSON) funcționează pe credite. Căutarea după CUI este gratuită, celelalte căutări costă 0,02 credite, iar selecțiile după criterii (inclusiv cod SIRUTA și CAEN) costă 0,02 credite pe pagina de 50 de firme. Pachetul nelimitat lunar **nu este eligibil pentru API**, iar rapoartele detaliate **nu sunt disponibile prin API** ([specificații API v3](https://listafirme.ro/specificatii/api-info-v3.asp)). Pe partea de **AI**, pagina principală oferă un mesaj de conectare pentru „ChatGPT, Claude sau alt asistent AI”. Specificația API pomenește o listă de lucru comună „pe site, în ANIA și prin MCP”, ceea ce sugerează un asistent propriu și un server MCP. Există și un conector MCP terț prin Boost.space ([ListaFirme](https://listafirme.ro/); [Boost.space](https://boost.space/integrations/lista-firme/?view=mcp)). ListaFirme are și un program de parteneriat educațional ([ListaFirme, parteneriat educațional](https://listafirme.eu/articole/parteneriat-educational.asp)). **Ce nu știm:** formula exactă a tabelului „Oportunități”. Pe paginile citite metoda pare a fi numărul de firme raportat la media națională, iar populația, forța de muncă și cererea **nu apar** în descriere.

**Termene.ro (Termene Just SRL, Ploiești)** este liderul pe profunzime de date, risc și AI. Termene a cumpărat **Confidas.ro**: tranzacția a fost anunțată de ZF pe **22 februarie 2023**, clienții Confidas urmau să migreze pe Termene, iar prețul nu a fost făcut public ([ZF](https://www.zf.ro/companii/tranzactie-intre-doua-platforme-de-analiza-a-companiilor-termene-ro-21630762); [StartupCafe](https://www.startupcafe.ro/afaceri/tranzactie-termene-cumpara-platforma-confidas.htm)). Pe 2.12.2026, www.confidas.ro redirecționa în browser către termene.ro. Comparația Contera din 11.09.2026, care încă listează planuri Confidas, pare deci depășită pentru acest brand ([Contera](https://contera.ro/verificare-firme/comparatie)). **API-ul Termene are prețuri publice**, ceea ce confirmă afirmația din documentul echipei: Starter (500 interogări/lună) la **99 € + TVA/lună**, Growth (1.500) la 199 € + TVA, Scale (5.000) la 499 € + TVA, plan personalizat peste 5.000. Există add-on-uri, de exemplu „Bilanț extins” (50 de interogări pentru 485 EUR) și „Indicatori financiari” (100 de interogări pentru 100 EUR), „primele 1.200 date generale gratuite/an” și un trial de 100 de interogări sau 2 săptămâni ([apis.termene.ro](https://apis.termene.ro/)). Tehnic, API-ul are un singur endpoint REST, interogarea se face **doar după CUI, nu după nume**, iar pagina spune explicit că „nu este un produs de monitorizare în timp real” ([termene.ro/produs-api](https://termene.ro/produs-api)). Pe aceeași pagină apare și comparația a „până la 3 companii”. **PASP** (Prospectare, Analiză și Studii de Piață) filtrează piața după peste 60 de criterii (CAEN, județ, localitate, angajați, indicatori financiari, risc), oferă statistici despre structura pieței și export Excel ([termene.ro/produs-pasp](https://termene.ro/produs-pasp)). Prețul PASP nu este public: /preturi și /abonamente au întors 404 pe 2.12.2026, iar Contera notează „licențe anuale pe ofertă”. Pagina principală arată un reper la nivel de firmă („Poziția în domeniu: #35 din 4.184 firme cu același CAEN”) și un raport demonstrativ care „a costat 24 credite (~2,40 RON)”. Tot acolo apar **Termene Agentic**, un agent care primește întrebări în limbaj natural și citează sursele, un rating de insolvență pe 6/12/24 luni cu „AUC 0,89”, detecția grupurilor de firme și indicatorul public „Pulsul economiei” ([termene.ro](https://termene.ro/)). Ofertele sunt segmentate pe persoane: o soluție pentru contabili și una pentru antreprenori ([soluție contabil](https://termene.ro/solutie-contabil); [soluție antreprenor](https://termene.ro/solutie-antreprenor)). Pagina județului Galați ([termene.ro/firme/galati](https://termene.ro/firme/galati)) listează firmele grupate pe localități. Un fragment din rezultatele de căutare indică 18.237 de firme cu cifră de afaceri raportată pe 2025 și o cifră de afaceri cumulată de circa 34,9 mld. RON. *Cifra este publicată de concurent, a fost văzută doar în fragmentul de căutare (pagina a întors 403 la descărcarea automată) și se folosește doar ca exemplu că agregatele județene sunt deja expuse gratuit, nu ca dată de piață.*

**RisCo (risco.ro)** este singurul concurent românesc cu un produs explicit de „potențial” pe sectoare și județe. Lista de prețuri este publică: rapoarte pentru 20 de firme la 900 RON + TVA, pentru 50 de firme la 1.600 RON + TVA, Nelimitat la 1.700 RON + TVA, Premium Nelimitat la 3.300 RON + TVA (cu opțiuni de 6/12 luni) și **„1 Studiu Sectorial” la 50 RON + TVA** (60,50 RON cu TVA) ([RisCo, Produse și Prețuri](https://www.risco.ro/produse)). Conținutul studiilor sectoriale a fost verificat de coordonator: dinamica domeniului pe 10 ani, estimări pe 3 ani, evoluția pe județe și regiuni și „topul județelor cu potențial”. **RisCo Student** este un cont gratuit cu 25 de rapoarte financiare, 25 de rapoarte de piață și 3 studii sectoriale ([RisCo Student](https://www.risco.ro/produse/student); [ghid ASE, nov. 2025](https://cig.ase.ro/wp-content/uploads/2025/11/Ghid-pentru-utilizarea-eficienta-a-contului-tau-educational-RisCo-Student-Facultatea-Contabilitate-si-Informatica-de-Gestiune_Academia-de-Studii-Economice-din-Bucuresti.pdf)). Pentru publicul studențesc, RisCo este deci un concurent **gratuit** al GalaBizz. Metodologia „potențialului” nu este publicată pe pagina de prețuri, iar granularitatea este județul, nu orașul.

**KeysFin (keysfin.com)** listează serviciile „GeoBiz Analysis (BETA)”, „Industry Study”, „Competition Analysis”, „Macroeconomics Study”, „Data Feed Integration” și altele, fără descrierea metodei sau a rezultatelor și **fără prețuri publice** ([KeysFin](https://www.keysfin.com/)). În presă a publicat analize la nivel de județ, de exemplu că primele zece județe concentrează aproape jumătate din salariații țării, pe date din 2019 ([puterea.ro](https://www.puterea.ro/?p=9224)). Acestea sunt conținut editorial, nu un instrument de tip self-service. Pentru GalaBizz, KeysFin este concurentul cu cea mai mare incertitudine: „GeoBiz” ar putea acoperi teritoriul geografic, dar nimic nu se poate verifica public.

**targetare.ro** oferă căutare gratuită („nu necesită înregistrare”) cu filtre după CAEN, încasări, profit, localitate, județ, număr de angajați și starea firmei, plus meniurile „Top Industrii România”, „Top firme pe județe” și „Top firme pe categorii”. Pe paginile de firmă apare „poziția în industrie”, iar sursele declarate sunt onrc.ro, mfinante.ro, portal.just.ro, anaf.ro, scj.ro și data.gov.ro ([targetare.ro](https://targetare.ro/)). Paginile de top pe județe nu au fost deschise, așa că metricile lor rămân neverificate. Pagina /preturi întoarce 404.

**TopFirme.com** are clasamente gratuite, fără cont: top național după cifra de afaceri, angajați și profit, selector pentru cele 41 de județe plus București, top domenii CAEN și „Top județe” după numărul de agenți economici, cifra de afaceri și angajați ([TopFirme](https://www.topfirme.com/)). Anul datelor nu apare pe pagina principală. Pagina are și un semnal de calitate îngrijorător: Banca Transilvania apare cu un profit de „108,2 Miliarde lei”, valoare neplauzibilă. Exemplul arată de ce trasabilitatea cifrelor este un avantaj real, nu un detaliu.

### 1.2 Concurenți indirecți și înlocuitori

Câteva produse rezolvă alte probleme, dar ocupă spațiul mental al aceluiași utilizator. **Contera** este o platformă de contabilitate și verificare a partenerilor. Are un plan „Free nelimitat”, date de bază fără cont, scor de risc 0–100, Altman Z, bilanțuri pe 10 ani, etichete CAEN Rev.3 și asistentul AI „Max”. Pagina ei de comparație este însă o autoevaluare și deci părtinitoare ([Contera](https://contera.ro/verificare-firme/comparatie)). **firme.info** arată gratuit numărul de firme pe județe. Pentru Galați afișează 71.169, dar cifra include firmele active, dizolvate și radiate de după 1990, deci nu este un indicator de densitate. *Cifra este publicată de concurent și se folosește doar ca exemplu de metrică înșelătoare* ([firme.info](https://www.firme.info/)). **ICAP CRIF** a lansat platforma MYRA, cu rapoarte de business și risc de credit pe o bază de peste 4,4 milioane de firme din România, Grecia și Bulgaria ([wall-street.ro](https://www.wall-street.ro/articol/credite-si-depozite-bancare/icap-crif-dezvaluie-myra.html)). **Coface** oferă iCON/URBA360 la nivel global ([Coface](https://biz.coface.com/icon)). Pentru niciuna dintre ele nu am găsit o listă publică de prețuri în România. **DoingBusiness.ro** are o secțiune „Major Companies” cu cifra de afaceri, profitul, numărul de angajați și localitatea pe 2025, grupate pe sectoare ([doingbusiness.ro](https://www.doingbusiness.ro/)). **Topul Național al Firmelor (CCIR)** este un clasament instituțional prevăzut de lege, cu ediții județene ale camerelor de comerț. Ediția 2026 cuprinde 12.943 de firme pe primele 10 locuri ([Informat.ro](https://informat.ro/en/economy/industry-the-most-profitable-sector-in-ccirs-2026-tnf-145421)). Pentru antreprenorul mic din Galați, cel mai puternic înlocuitor rămâne combinația „contabil, consultant, ce zic prietenii”, cum notează și analiza M2 a echipei.

La nivel internațional, **Orbis (Moody's)** declară „650+ million” de entități pe pagina proprie, dar alte pagini Moody's dau 625M sau 635M ([Moody's Orbis](https://www.moodys.com/web/en/us/capabilities/company-reference-data/orbis.html)). Accesul se face prin licențe universitare „for academic and non-commercial research purposes only” ([Aalto DataHub](https://datahub.aalto.fi/en/data-source/orbis)). **Dun & Bradstreet** afirmă „650M+ entities” pe pagina „Our data” și „640M+” pe alte pagini, fără să definească „entitatea” ([D&B Our Data](https://www.dnb.com/en-us/why-dnb/our-data.html); [D&B Data Cloud](https://www.dnb.com/about-us/data-cloud.html)). Are și asistentul generativ ChatD&B ([ChatD&B](https://www.dnb.com/en-us/products/chatdnb.html)). Afirmația „650 de milioane” din documentul echipei este deci **confirmată ca afirmație de marketing**, nu ca cifră auditată. **Crunchbase** se concentrează pe startup-uri și finanțări. Pagina oficială de prețuri nu a putut fi citită, iar sursele secundare se contrazic: Pro la 99 $/utilizator/lună lunar după [G2](https://www.g2.com/products/crunchbase/pricing), 79 $ anual după [PricingSaaS](https://pricingsaas.com/companies/crunchbase/diffs/2025Q2). Prețurile Crunchbase rămân deci neverificate. **Dealroom** are prețuri confirmate: Premium la 250 €/loc/lună, Premium Plus la 325 €/loc/lună cu conexiune MCP read-only, Enterprise la preț personalizat, trial de 3 zile și **nicio ofertă academică menționată** ([Dealroom pricing](https://dealroom.co/pricing)). Mai relevant pentru GalaBizz este că vinde orașelor și guvernelor un **portal de ecosistem white-label** și declară peste 120 de clienți guvernamentali sau de ecosistem ([Dealroom, governments & enablers](https://www.dealroom.co/client-types/governments-enablers)).

### 1.3 Produse complementare și repere de metodă

Esri, Census Business Builder, Lightcast, StatsAmerica, Placer.ai, OECD Local Data Portal, Eurostat și EU Regional Competitiveness Index nu concurează în Galați. Ele arată însă cum se face analiza pe care GalaBizz o promite și sunt detaliate în secțiunea 3. Sursele oficiale românești (Ministerul Finanțelor și ONRC pe data.gov.ro, serviciile web ANAF, INS Tempo, AJOFM) sunt materia primă a GalaBizz și înlocuitorul „fă-o singur” al produsului. Proiectul open-source **anaf-mcp** (licență MIT) folosește exact aceste surse fără cont sau cheie API: ANAF TVA v9, ANAF /bilant, ONRC și MF pe data.gov.ro, plus cursurile BNR ([GitHub, anaf-mcp](https://github.com/sergiudanstan/anaf-mcp)). Este util ca referință tehnică, dar nu garantează drepturile de reutilizare.

---

## 2. Matricea comparativă: funcțiile de bază sunt comoditate, golul e la context

Matricea e împărțită în trei tabele pentru lizibilitate. Coloana GalaBizz descrie funcțiile **planificate** în README-ul proiectului (conform analizei M2), nu funcții livrate. Statusurile reflectă sursele citate în secțiunea 1. Un „NV” înseamnă doar că nu am găsit dovezi.

### 2.1 Date, căutare, clasamente și analiză sectorială

| Platformă | Date despre companii | Istoric financiar | Căutare și filtre | Clasamente | Analiză CAEN / industrii |
|---|---|---|---|---|---|
| **GalaBizz** (planificat) | planificat | planificat (3–5 ani) | planificat | planificat | planificat |
| ListaFirme | C | C | P (filtre confirmate, folosire completă cu cont/credite) | C (Top ListaFirme; topuri personalizate conform articolului) | C (tabelele de pe hartă) |
| Termene.ro | C | P (10 ani conform auditului Contera) | P (PASP, peste 60 de filtre, cu plată) | P (poziția în domeniu) | P (PASP, cu plată) |
| RisCo | C | C | P | NV | P (studiu sectorial, 50 RON + TVA) |
| KeysFin | P (servicii listate, fără detalii) | NV | NV | NV (analize în presă) | NV („Industry Study” fără descriere) |
| targetare.ro | C | NV | C (gratuit, fără cont) | C (meniuri de top) | C (meniu „Top Industrii”) |
| TopFirme.com | P (doar listele de top) | NV | P (selector de județ) | C | C (top domenii CAEN) |
| firme.info | C | NV | P (pe județe) | NV | NV |
| Contera | C | C (10 ani) | NV | NV | NV |
| ICAP CRIF MYRA | C (4,4M+ firme RO/GR/BG) | NV | NV | NV | NV |
| CCIR – Topul Național | P (doar firmele din top) | NV | NV | C (anual, cu ediții județene) | P (pe sectoare) |
| Orbis (Moody's) | C (global) | C | NV | NV | NV |
| D&B | C (global) | NV | NV | NV | NV |
| Crunchbase | P (startup-uri/finanțări) | NV | NV | NV | NV |
| Dealroom | P (startup-uri/ecosisteme) | NV | NV | NV | NV |
| Esri Business Analyst | P (date de business în modelul de ofertă) | NV | NV | NV | C (pe categorii de retail) |
| US Census Business Builder | P (statistici agregate, nu firme) | C (serii de timp) | C | C (clasamente geografice) | C (arborele de industrii NAICS) |
| Lightcast | P (ocupare, nu financiare) | C (shift-share pe creștere) | NV | NV | C (LQ și shift-share) |

### 2.2 Analiză geografică, oportunități, hărți și tehnologie

| Platformă | Analiză geografică | Comparații orașe / regiuni | Sectoare subreprezentate | Benchmarking | Hărți | API | AI |
|---|---|---|---|---|---|---|---|
| **GalaBizz** (planificat) | planificat (Galați) | planificat | planificat, cu forța de muncă | planificat | NV în plan | nu în MVP | nu în MVP |
| ListaFirme | C (hartă pe localitate) | P (clasament pe regiuni, în presă) | **C** („Oportunități”, față de media națională) | NV | C (Termodinamic, Proximitate) | C (credite; I pentru pachetul nelimitat lunar) | C (mesaj pentru asistenți AI; P pentru ANIA/MCP) |
| Termene.ro | P (PASP; pagina publică a județului) | NV | NV | C (comparație până la 3 firme; poziția în CAEN) | NV | C (99–499 € + TVA/lună; I pentru căutarea după nume și monitorizarea în timp real) | C (Termene Agentic) |
| RisCo | P (județ/regiune în studii) | P (top județe cu potențial) | P („potențial”, metodă nepublicată) | P (rapoarte de piață) | NV | NV | NV |
| KeysFin | NV (GeoBiz BETA, fără descriere) | NV | NV | NV | NV | P (Data Feed Integration) | NV |
| targetare.ro | P (top pe județe, nedeschis) | NV | NV | C (poziția în industrie) | NV | P (meniu „API date firme”) | NV |
| TopFirme.com | C (pe județ) | P (clasament al județelor) | NV | NV | NV | NV | NV |
| firme.info | P (doar numărul de firme) | NV | NV | NV | NV | NV | NV |
| Contera | NV | NV | NV | P (scor de risc, Altman Z) | NV | NV | C (Max) |
| Dealroom | C (ecosisteme) | P (portaluri de oraș) | NV | NV | NV | C (add-on) | C (MCP) |
| Esri Business Analyst | C (zone comerciale personalizate, SUA) | C | **C** (leakage/surplus) | P | C | NV | NV |
| US Census Business Builder | C (stat → tract) | **C** (comparație și clasament geografic) | NV (nu are scor de „gol”) | C | C | NV pentru CBB | NV |
| Lightcast | C | C | **C** (LQ < 1 ca semnal) | C | NV | P (produs Developer) | NV |
| OECD Local Data Portal | C (225.000+ zone locale) | C (41 de țări) | NV | C | NV | NV | NV |

### 2.3 Prețuri și public țintă

| Platformă | Prețuri (confirmate, cu sursă) | Acces gratuit | Public țintă |
|---|---|---|---|
| **GalaBizz** | (de stabilit) | planificat gratuit, fără cont | antreprenori, studenți, consultanți, autorități din Galați |
| ListaFirme | 602 / 987 / 2.094 RON/an; Nelimitat 756 RON/lună; SMS „de la 5,1 €” ([pachete](https://listafirme.ro/pachete-acces.asp)) | 20 de credite + pagini publice | prospectare B2B, analiști, public larg |
| Termene.ro | API 99 / 199 / 499 € + TVA/lună ([apis.termene.ro](https://apis.termene.ro/)); platforma fără preț public | date de bază fără cont; cont gratuit | vânzări, risc, contabili, antreprenori |
| RisCo | 900–3.300 RON + TVA; studiu sectorial 50 RON + TVA ([RisCo](https://www.risco.ro/produse)) | RisCo Student | risc/credit, departamente financiare, studenți |
| KeysFin | nepublic | NV | credit, AML, corporații |
| targetare.ro | nepublic (/preturi 404) | căutare fără cont | vânzări/prospectare |
| TopFirme.com | NV | da | public larg |
| Contera | Free nelimitat; Premium (preț NV) | da | contabili, IMM-uri |
| Dealroom | 250–325 €/loc/lună ([pricing](https://dealroom.co/pricing)) | trial de 3 zile | investitori, guverne, ecosisteme |
| Esri BA | fără preț public; G2 indică 1.100 $/utilizator/an (2024, parțial) ([G2](https://g2.com/products/arcgis-business-analyst/pricing)) | licențe academice | retail, real estate, dezvoltare economică |
| US Census Business Builder | gratuit (instrument .gov) | da | antreprenori, dezvoltatori economici |
| Lightcast | nepublic ([G2](https://www.g2.com/products/lightcast/pricing)) | NV | agenții de dezvoltare economică, educație |

**Ce arată matricea.** Datele despre firme, istoricul financiar, filtrele și clasamentele sunt **comoditate** în România, unele gratuite (targetare, TopFirme) și altele adânci, dar cu plată (Termene, RisCo). Pe coloana „sectoare subreprezentate” există deja un jucător confirmat (ListaFirme), unul parțial (RisCo) și unul neclar (KeysFin GeoBiz). Golurile apar pe două coloane, „comparații între orașe” și „forța de muncă/populație/cerere”. La niciun concurent românesc acestea nu au status C. În străinătate le au CBB, Esri și Lightcast.

---

## 3. Combinația firme + populație + forță de muncă + cerere există, dar nu pentru Galați

Răspunsul la întrebarea (5) este **da, astfel de produse există**, iar ele se împart în două familii metodologice pe care GalaBizz le poate prelua explicit.

**Familia „cerere versus ofertă” (Esri).** Retail MarketPlace din Esri Business Analyst compară ofertele de retail ale unei zone (vânzările unităților, estimate din date de business) cu cererea (cheltuielile estimate ale gospodăriilor). Rezultatul este un factor **Leakage/Surplus = (Cerere − Ofertă)/(Cerere + Ofertă) × 100**, pe o scală de la +100 (cererea „scapă” în afara zonei, deci posibilă oportunitate) la −100 (zona atrage clienți din afară) ([Esri, metodologia 2013](https://downloads.esri.com/support/whitepapers/other_/2013_USA_ESRI_Retail_Marketplace_Methodology.pdf); [Esri, metodologia 2017](https://support.esri.com/en-us/technical-paper/2017-retail-marketplace-methodology-3567)). Esri publică câte o declarație metodologică pentru fiecare generație de date. Partea de ofertă a folosit date D&B, ceea ce arată direct cum datele despre firme alimentează un instrument de „gol de cerere”. Acoperirea pentru România nu a fost verificată.

**Familia „specializare și competitivitate” (Lightcast, BLS, dashboard-uri statale).** Lightcast documentează public **coeficientul de localizare LQ = (X/Y)/(X'/Y')**, adică ponderea unui sector în zonă împărțită la ponderea lui în zona de referință. Pragul uzual de concentrare este LQ > 1,2 ([Lightcast KB, LQ](https://kb.lightcast.io/en/articles/7124870-location-quotient)). Lightcast folosește și **shift-share**, care arată ce sectoare sunt competitive regional ([Lightcast KB, shift-share](https://kb.lightcast.io/en/articles/6957549-understanding-shift-share)), cu avertismentul că shift-share descrie trecutul și nu trebuie folosit pentru prognoză ([Penn State NERCRD](https://nercrd.psu.edu/shift-share-analysis)). Instrumente LQ gratuite publică Minnesota DEED, Purdue și Missouri MERIC ([MN DEED](https://mn.gov/deed/data/data-tools/qcew/qcew-location-quotient.jsp); [Purdue PCRD](https://pcrd.purdue.edu/regionalclusters/about/faq.php); [MERIC](https://meric.mo.gov/industry-research/industry-concentration-dashboard)).

**Analogul public cel mai apropiat este US Census Business Builder**, un instrument gratuit, cu versiunea 5.12 revizuită pe 8 septembrie 2026. Are dashboard personalizabil cu serii de timp, **comparații și clasamente geografice**, hărți interactive și rapoarte descărcabile ([Census CBB](https://www.census.gov/data/data-tools/cbb.html)). Combină American Community Survey (demografie), Economic Census și County Business Patterns, iar ediția pentru firme mici adaugă **Quarterly Workforce Indicators**. Granularitatea coboară de la stat la oraș, cod poștal și census tract ([CBB flyer](https://www.census.gov/content/dam/Census/data/data-tools/cbb/cbb-flyer.pdf)). Lecția pentru GalaBizz este importantă: **CBB nu calculează un scor de „gol” sau de oportunitate**. Pune datele una lângă alta și lasă interpretarea utilizatorului. Agenția statistică a SUA a evitat, cu bună știință sau nu, exact pasul pe care GalaBizz vrea să-l facă. Asta impune prudență la „scorul de oportunitate”.

Alte repere: **StatsAmerica II3** construiește un indice de inovare din 5 sub-indici, cu județele ca unitate de bază ([StatsAmerica](https://www.statsamerica.org/innovation/)). **OECD Local Data Portal** compară gratuit date municipale și locale din 41 de țări, cu peste 100 de indicatori în 10 teme, inclusiv economie, și peste 225.000 de zone locale ([OECD Local Data Portal](https://www.oecd.org/en/data/tools/oecd-local-data-portal.html)). Nu am verificat dacă include localități românești. **Eurostat** publică demografia întreprinderilor pe NACE și NUTS 3, cu un decalaj de circa doi ani ([Eurostat, bd_h_esms](https://ec.europa.eu/eurostat/cache/metadata/en/bd_h_esms.htm)). **EU Regional Competitiveness Index** este doar la nivel NUTS 2 (Galați intră în Sud-Est, RO22) și este un indice compozit, nu un detector de goluri ([EC, RCI](https://ec.europa.eu/regional_policy/whats-new/newsroom/27-03-2023-how-competitive-is-your-region-commission-publishes-the-regional-competitiveness-index_en)). **Placer.ai** are o versiune gratuită limitată și acces academic la cerere, dar folosește date de mobilitate centrate pe SUA ([Placer.ai](https://www.placer.ai/company/privacy-faq)).

**În România** nu am găsit nicio platformă care să pondereze golurile sectoriale cu populația, forța de muncă sau cererea. „Oportunitățile” ListaFirme numără firmele față de media națională. Studiile RisCo nu își publică metoda. KeysFin GeoBiz nu poate fi evaluat. **Infrastructura** (drumuri, port, parcuri industriale, utilități) nu apare ca strat de date la niciun produs verificat, nici în România, nici în reperele internaționale citate. Formularea onestă este: *„nu am găsit” un astfel de produs pentru un oraș românesc*, nu *„nu există”*. Platformele globale (Orbis, D&B, Crunchbase, Dealroom) au date despre firme, dar în sursele citite nu le combină cu cererea sau forța de muncă locală pentru a sugera sectoare.

---

## 4. Diferențierea reală: cinci spații înguste, niciunul „unic”

Ideea „ce lipsește în Galați” nu diferențiază singură produsul, pentru că ListaFirme o face deja public. Diferențierea vine din *cum* se răspunde la întrebare. Spațiile de mai jos sunt **ipoteze de diferențiere**, susținute de golurile din matrice, care trebuie validate cu utilizatori.

**(a) Normalizare la populație și forță de muncă.** Indicatori ca firmele la 1.000 de locuitori, salariații la 1.000 de locuitori și LQ pe salariați și pe cifra de afaceri pe diviziuni CAEN, cu România ca referință, plus contextul pieței muncii pentru județ: salariul mediu, numărul de salariați și șomajul înregistrat din INS/AJOFM ([INS, reutilizare](https://insse.ro/cms/en/content/re-use-ess-statistics); [AJOFM Galați](https://www.anofm.ro/galati/wp-content/uploads/sites/20/2026/03/Situatie-somaj-inregistrat_ian-2026.pdf)). Este cerința explicită a Temei 2 („specificul forței de muncă locale”) și coloana unde niciun concurent românesc nu are status C. **Ipoteză:** un antreprenor are mai multă încredere într-un „gol” dacă vede alături „există X șomeri sau salariați în meserii apropiate”. Datele pe ocupații la nivel de oraș s-ar putea să nu existe public (neverificat).

**(b) Verificarea pe orașe comparabile.** Tema cere „verificare pe alte orașe”. Un gol care apare doar în Galați, nu și în orașe de mărime și structură asemănătoare, este un semnal mai puternic decât unul raportat la media națională, dominată de București. Platformele românești verificate compară cel mult județe sau regiuni, iar Termene compară firme. CBB și OECD arată că comparația geografică e un model de UX consacrat.

**(c) Metodă publică și trasabilitate.** Fiecare indicator ar avea formula, anul datelor, sursa și data descărcării, după modelul declarațiilor metodologice Esri și al bazei de cunoștințe Lightcast. Contraexemplele justifică direcția: cifrele inconsecvente ale D&B și Orbis și profitul neplauzibil de pe TopFirme. Formula „Oportunități” a ListaFirme nu este documentată pe paginile citite, la fel „potențialul” RisCo. Avantajul se poate copia ușor, dar este coerent cu regula de aur a echipei.

**(d) Explicație în limbaj simplu și cadrare prudentă.** „Semnal de investigat”, nu „recomandare de investiție”. O fișă pe sector ar arăta de ce apare golul, ce bariere ar putea explica absența (cerere mică, reglementare, logistică) și ce firme apropiate există deja. ListaFirme afișează un tabel, RisCo vinde un PDF de 50 RON + TVA.

**(e) Ancorare locală și instituțională.** Galațiul trăiește un moment care face întrebarea urgentă. Liberty Galați este în concordat preventiv din martie 2025, iar instanța a admis pe 28 ianuarie 2026 un plan de restructurare modificat ([Europa Liberă](https://romania.europalibera.org/a/modificarea-plannului-de-restructurare-a-combinatului-siderurgic-liberty-galati-aprobata-de-instanta/33662488.html)). Licitațiile din 2026 nu au avut ofertanți ([Digi24](https://www.digi24.ro/digieconomic/companii/liberty-galati-nu-si-a-gasit-cumparator-la-licitatia-de-joi-si-cand-sta-mananca-14-mil-euro-pe-luna-ce-urmeaza-pentru-combinat-91355); [Economedia](https://economedia.ro/esec-si-la-a-doua-licitatie-pentru-liberty-galati-cinci-investitori-au-cumparat-caietul-de-sarcini-dar-nu-au-depus-oferte.html)). Cifra de afaceri a Damen Galați a scăzut de la 1,009 mld. lei în 2024 la 422 mil. lei în 2025, deci cu 58,2% ([Forbes România](https://www.forbes.ro/?p=521379)). În paralel, CJ Galați a semnat în martie 2026 primele contracte din apelul pentru microîntreprinderi din Programul Tranziție Justă, care avea peste 22,57 mil. €, cu granturi de 50.000–300.000 € ([CJ Galați](https://cjgalati.ro/wp-content/uploads/2026/03/Semnare-contracte-microintreprinderi.pdf)). Nu am găsit un portal municipal de date deschise. Strategia orașului este publicată ca PDF ([Primăria Galați, strategie](https://primariagalati.ro/portal/galati/portal.nsf/AllByUNID/721C276725A8787BC2258C67003D5B7A/$FILE/STRATEGIA%20DE%20DEZVOLTARE%20DURABILA%202021-2027%20v2.pdf)). Parteneriatul FEEA/UDJG, cu planul strategic antreprenorial și incubatorul SAS-UDJG, aduce o credibilitate locală pe care o platformă națională nu o are ([UDJG, plan antreprenorial](https://calitate.ugal.ro/images/Metodologii_regulamente/Doc_directoare/13.DD_Plan_strategic_de_dezvoltare_antreprenoriala_UDJG.pdf)).

**Ce nu este diferențiere:** gratuitatea în sine (targetare, TopFirme, ListaFirme public, RisCo Student și Contera Free sunt gratuite), lista de firme, clasamentele, filtrele și pagina de firmă. Toate trebuie să existe în produs, dar nu pot fi argumente de vânzare.

---

## 5. SWOT GalaBizz

| **Puncte tari** | **Puncte slabe** |
|---|---|
| Întrebare clară, locală, legată direct de Tema 2 | Proiect nou, fără notorietate, fără istoric de date |
| Doar date publice oficiale, cu licență de reutilizare comercială cu atribuire (OGL-ROU 1.0 / CC BY 4.0) ([data.gov.ro, licențe](https://data.gov.ro/pages/licence)) | Acoperire mult mai mică decât Termene sau ListaFirme (fără risc, juridic, monitorizare, API) |
| Metodă transparentă, ușor de explicat (LQ, densitate la populație) | Datele financiare sunt anuale și întârziate (setul 2025 creat pe 11.06.2026) ([data.gov.ro, 2025](https://data.gov.ro/dataset/situatii_financiare_2025)) |
| Combinația firme + populație + forță de muncă + orașe comparabile, neîntâlnită la concurenții români verificați | Echipă de master: continuitatea după susținere este incertă |
| Acces la mediul FEEA/UDJG (utilizatori pilot, validare) | Fără buget de marketing sau de date comerciale |

| **Oportunități** | **Amenințări** |
|---|---|
| Șocul industrial (Liberty, Damen) și fondurile PTJ creează nevoia de dovezi pentru diversificare | ListaFirme are deja „Oportunități” gratuit pentru Galați și poate adăuga oricând populația |
| Lipsa unui portal municipal de date deschise: GalaBizz poate deveni stratul de date economice al orașului | RisCo Student și programul educațional ListaFirme acoperă gratuit studenții |
| Start-Up Nation (până la 250.000 lei pe firmă, curs obligatoriu de 40 de ore) și PTJ cer planuri de afaceri ([StartupCafe](https://www.startupcafe.ro/startup-nation-2026-deschide-noua-sesiune-inscrieri-program-antreprenorial-ajutoare-tineri-patroni-107638)) | Termene (Agentic, PASP) poate răspunde la întrebări sectoriale prin AI |
| Modelul Dealroom de portal white-label pentru orașe (120+ clienți declarați) | O singură cifră greșită compromite încrederea; datele CAEN sunt în tranziție |
| Replicabil pe alte orașe cu aceleași surse naționale | Bugete publice mici și achiziții lente; KeysFin GeoBiz poate fi deja un produs geografic (neverificat) |

**Strategii rezultate (recomandare).** *S+O:* „Observatorul economic Galați” propus CJ, Primăriei, CCI Galați și ADR Sud-Est ca parteneriat universitate–administrație, pe tema diversificării post-Liberty. *W+O:* validare prin pilot și scrisori de intenție, nu prin venituri. *S+T:* comunicarea pe metodă și context, niciodată pe „lista domeniilor care lipsesc”. *W+T:* QA pe fiecare cifră, data și sursa afișate pe fiecare grafic.

---

## 6. Public țintă: consultantul de fonduri plătește, studentul validează

Publicul nu este omogen. Fiecare segment are altă întrebare, altă disponibilitate de plată și alt concurent. Tabelul combină datele găsite cu recomandări. Disponibilitatea de plată este **ipoteză** în toate cazurile, pentru că nu am găsit sondaje despre disponibilitatea IMM-urilor românești de a plăti pentru date locale.

| Segment | Caz de utilizare concret | Concurent actual | Disponibilitate de plată (ipoteză) |
|---|---|---|---|
| Antreprenor / viitor antreprenor din Galați | „Vreau să deschid o afacere: ce sectoare sunt sub-reprezentate față de orașe similare și există oameni pentru ele?” | ListaFirme „Oportunități”, prieteni, contabil | mică; gratuit pentru a ajunge la el |
| Consultant de fonduri (PTJ, Regio, SUN) | Anexa de analiză de piață sau sectorială pentru cererea de finanțare | RisCo (studiu la 50 RON + TVA), cercetare manuală | **medie**; consultanța a fost cheltuială eligibilă în SUN (plafon de 8.000 lei într-un draft din 2017, dată veche) ([StartupCafe](https://startupcafe.ro/startup-nation-2025-finantarea-europeana-si-decontarea-un-mare-avantaj-fata-de-alte-editii-pretul-consultantei-pentru-romanii-care-vor-sa-acceseze-ajutorul-de-50-000-eur-pentru-mi-79375)) |
| CJ / Primăria / ADR Sud-Est / CCI Galați | Diagnostic economic, țintirea granturilor pe CAEN-uri sub-reprezentate, monitorizare anuală | studii PDF rare, consultanți | **medie, lentă** (achiziții publice) |
| Student / cercetător FEEA | Date structurate pentru lucrări, cu metodologie citabilă | RisCo Student, ListaFirme educațional | zero; canal de validare și distribuție |
| Bancă, contabil, leasing | Liste locale de prospecți, lead-gen pentru firme noi | Termene (soluția pentru contabili), ListaFirme | medie; doar după ce există trafic |
| Companie existentă | „Unde mă extind: Galați, Brăila sau Constanța?” | PASP Termene, consultanți | medie |

---

## 7. Modelul de business: B2G și rapoarte înainte de abonamente

### 7.1 Business Model Canvas (recomandare)

| Bloc | Conținut |
|---|---|
| **Segmente de clienți** | Plătitori: instituții locale și regionale (CJ, Primărie, ADR Sud-Est, CCI Galați), consultanți de fonduri, apoi bănci și contabili. Utilizatori gratuiți: antreprenori, studenți, cercetători, presă locală |
| **Propunere de valoare** | „Ce sector lipsește în Galați, de ce, dacă există oameni pentru el și cum stăm față de orașe asemănătoare”, cu metodă publică și sursă pe fiecare cifră |
| **Canale** | Site gratuit fără cont; FEEA/UDJG, incubatorul SAS-UDJG; evenimente precum Galați Business Week (19–23 oct. 2026) ([Logos Press](https://logos-pres.md/noutati/galati-business-week-2026-va-incepe-la-galati-si-va-continua-la-chisinau/)); conținut distribuibil („Ce lipsește în Galați?”); presă locală |
| **Relații cu clienții** | Self-service pentru public; parteneriat și raport anual pentru instituții; asistență la comandă pentru rapoartele sectoriale |
| **Fluxuri de venit** | Licență sau sponsorizare instituțională; rapoarte sectoriale plătite; ulterior nivel Pro, API și lead-gen (vezi 7.2) |
| **Resurse cheie** | Pipeline de date (MF, ONRC, INS, ANAF), metodologia documentată, echipa (date, backend, frontend, QA, marketing), credibilitatea academică |
| **Activități cheie** | Actualizarea anuală și lunară a datelor, QA, corespondența CAEN Rev.2↔Rev.3, redactarea explicațiilor, parteneriate |
| **Parteneri cheie** | FEEA/UDJG, CCI Galați, CJ Galați, ADR Sud-Est, AJOFM (date de șomaj), eventual consultanți de fonduri ca revânzători |
| **Structura costurilor** | Găzduire și calcul (mic), timp de dezvoltare și mentenanță (principalul cost), eventual date comerciale (API Termene de la 99 € + TVA/lună, doar dacă devine necesar) |

### 7.2 Trei modele de monetizare

**Modelul 1: Observatorul economic Galați (B2G / sponsorizare instituțională).** Un dashboard public, cu brand comun și reîmprospătat anual, plus un raport sectorial anual pentru CJ, Primărie, ADR sau CCI. Precedentul internațional există: Dealroom vinde portaluri de ecosistem white-label orașelor și declară peste 120 de clienți ([Dealroom](https://www.dealroom.co/client-types/governments-enablers)). Singurele ancore publice de preț sunt britanice: o licență comună The Data City + Dealroom pentru autorități locale „de la 10.000 £/an” pentru 3 utilizatori ([The Data City](https://thedatacity.com/?p=10467)) și un contract public de 35.000 £ pe un an atribuit Dealroom ([Contracts Finder](https://www.contractsfinder.service.gov.uk/Notice/425c7e6c-d933-44a3-8704-7fce9003b29e)). **Ipoteză:** bugetele municipale românești sunt mult mai mici. Nu am găsit niciun contract românesc comparabil, deci prețul trebuie descoperit prin discuții, iar forma realistă la început este un acord de parteneriat sau un livrabil de proiect, nu un contract comercial.

**Modelul 2: Rapoarte sectoriale de oportunitate, plătite per raport.** Un „Raport de oportunitate sectorială Galați” pe un cod CAEN, cu densitate față de orașe comparabile, LQ, tendința pe 3–5 ani, principalii jucători și contextul forței de muncă, gândit ca anexă la planurile de afaceri pentru PTJ, Regio sau SUN. Ancora românească directă este studiul sectorial RisCo la **50 RON + TVA** ([RisCo](https://www.risco.ro/produse)). Un raport GalaBizz mai local și mai explicat ar putea justifica un preț mai mare, dar asta este **ipoteză de testat**. Trebuie verificat în fiecare ghid de finanțare dacă și cum este eligibil costul.

**Modelul 3: Freemium Pro + API + lead-gen.** Nucleul rămâne gratuit. Un nivel Pro ar adăuga exporturi, alerte, comparații cu orice oraș și un API pentru consultanți și contabili. Lead-gen-ul ar însemna recomandări plătite către contabili, bănci sau consultanți pentru cei care pornesc o firmă. Băncile folosesc deja programele de finanțare pentru achiziția de IMM-uri, de exemplu ghidul BCR pentru Start-Up Nation ([BCR](https://cdn0.erstegroup.com/content/dam/ro/bcr/www_bcr_ro/Business/ghiduri-practice/2023/bcr-StartUpNation-ghid-redesign-2023.pdf)). Repere de conversie: 3–5% este „bun” pentru freemium self-serve, 8–12% este „foarte bun” ([ChartMogul](https://chartmogul.com/reports/saas-conversion-report/)). Pentru prețuri, reperul pieței este pachetul de intrare ListaFirme de 602 RON/an. **Recomandare:** acesta este ultimul model de activat, pentru că necesită trafic recurent, pe care un produs local cu utilizare rară probabil nu îl va avea devreme.

---

## 8. MVP și roadmap: întâi date corecte, apoi „goluri”, abia la final scoruri

### 8.1 Disponibilitatea datelor (fapte)

Datele necesare există și sunt reutilizabile. **Ministerul Finanțelor** publică pe data.gov.ro situațiile financiare anuale pentru 2008–2025. Setul 2025 are 28 de resurse (TXT + CSV de specificație), a fost creat pe 11.06.2026 și actualizat pe 14.10.2026. Datele de identificare a plătitorilor sunt într-un set separat ([data.gov.ro, 2025](https://data.gov.ro/dataset/situatii_financiare_2025)). **ONRC** publică aproape lunar instantanee „Firme înregistrate”. Ultimul, din 04.11.2026, conține OD_FIRME, OD_CAEN_AUTORIZAT, OD_STARE_FIRMA și alte fișiere ([data.gov.ro, firme-04-11-2026](https://data.gov.ro/dataset/firme-04-11-2026)). Nomenclatoarele marchează versiunea CAEN a fiecărei activități ([ONRC pe data.gov.ro](https://data.gov.ro/organization/onrc)). **ANAF** oferă servicii REST fără autentificare: TVA v9 (maximum 100 de CUI-uri pe cerere) și /bilant (un CUI și un an pe cerere), ambele limitate la **o cerere pe secundă** ([ANAF, doc_WS_V9](https://static.anaf.ro/static/10/Anaf/Informatii_R/Servicii_web/doc_WS_V9.txt); [ANAF, doc_WS_Bilant_V1](https://static.anaf.ro/static/10/Anaf/Informatii_R/doc_WS_Bilant_V1.txt)). Prin urmare, încărcarea în masă se face din seturile data.gov.ro, iar API-ul ANAF servește doar verificărilor punctuale. **INS Tempo** cere citarea „INS, www.insse.ro” ([INS](https://insse.ro/cms/en/content/re-use-ess-statistics)). **Eurostat** permite reutilizarea comercială cu atribuire ([Eurostat, copyright](https://ec.europa.eu/eurostat/help/copyright-notice)). Lista exactă a coloanelor din CSV-urile MF și ONRC și codurile tabelelor Tempo nu au fost verificate în această cercetare. Sunt prima sarcină tehnică.

### 8.2 Prioritizarea MVP (recomandare)

| Funcție | Valoare pentru utilizator | Dificultate tehnică | Disponibilitatea datelor | Prioritate |
|---|---|---|---|---|
| Pagina „Metodologie și surse” (formule, an, licență, data descărcării) | mare (încredere) | mică | — | **MVP** |
| Dashboard Galați: firme active, cifră de afaceri, profit, salariați pe secțiuni și diviziuni CAEN | mare | medie (join MF ↔ ONRC după CUI) | bună (MF, ONRC) | **MVP** |
| Top firme din Galați după cifră de afaceri, profit, angajați, creștere | medie (comoditate, dar așteptată) | mică | bună | **MVP** |
| Densitate la 1.000 de locuitori + LQ pe salariați și cifră de afaceri, față de România | **mare (diferențiator)** | medie | bună (MF + INS populație) | **MVP** |
| Comparație Galați vs. 2–4 orașe comparabile (de ex. Brăila, Constanța și orașe de mărime similară) | **mare (diferențiator, cerut de temă)** | medie | bună (aceleași surse naționale) | **MVP** |
| Lista exploratorie „sectoare sub-reprezentate”, cu explicație și avertismente | mare | medie | bună, cu caveat CAEN | **MVP** |
| Context forță de muncă (salariu mediu, salariați, șomaj pe județ) | mare | mică–medie | medie (INS/AJOFM pe județ; pe oraș neverificat) | **MVP (nivel județ)** |
| Evoluție pe 3–5 ani, deflatată | medie | medie (IPC, ruptura CAEN) | bună | v1.1 |
| Pagina firmei cu istoric și sursă (fără PFA/II) | medie | mică | bună | v1.1 |
| Indicator de tip „leakage” pentru retail și servicii (cifra de afaceri locală vs. populația × media națională pe cap de locuitor) | mare | medie–mare | medie (lipsesc cheltuielile gospodăriilor la nivel local) | v1.2, etichetat „estimare” |
| Hartă | medie | medie | sediul social, nu punctele de lucru | v1.2 |
| Scor compozit de oportunitate | atractiv, dar riscant | mare | ponderi nevalidate | **după validare** |
| API, AI conversațional, comparație internațională | mică pentru MVP | mare | inegală | în afara orizontului de 12 luni |

**Recomandare metodologică pentru MVP:** marcați un sector ca „semnal de sub-reprezentare” când LQ-ul pe salariați sau pe cifra de afaceri e **sub aproximativ 0,8** față de România. Pragul este o convenție de lucru propusă aici, nu un standard publicat. Lightcast documentează doar pragul de concentrare 1,2. Semnalul trebuie confirmat și în comparația cu orașe similare și însoțit de contextul pieței muncii. Lucrați la nivel de diviziune CAEN, cu 2 cifre, nu de clasă, ca să atenuați ruptura Rev.2/Rev.3. Nu publicați scoruri compozite până nu sunt validate.

### 8.3 Roadmap pe 12 luni (decembrie 2026 – noiembrie 2027, recomandare)

| Perioadă | Livrabile | Poartă de validare |
|---|---|---|
| **Luna 0–2** (dec. 2026 – ian. 2027) | Pipeline MF 2021–2025 + ONRC nov. 2026 + populația INS; corespondența CAEN; pagina de metodologie; QA pe 50 de firme verificate manual | Totalurile pe Galați reconciliate cu sursa oficială; zero cifre fără sursă |
| **Luna 2–4** (feb. – mar. 2027) | MVP public: dashboard Galați, top firme, densitate/LQ, comparație cu 2–4 orașe, lista „sub-reprezentate” | 15–20 de teste de utilizabilitate cu studenți FEEA, antreprenori din SAS-UDJG și 3–5 consultanți |
| **Luna 4–6** (apr. – mai 2027) | Modulul forță de muncă (județ), evoluție pe 3–5 ani deflatată, 3 rapoarte sectoriale pilot gratuite | Primele scrisori de intenție sau memorandumuri cu CJ / CCI / ADR; feedback de la consultanți despre utilitatea anexelor |
| **Luna 6–9** (iun. – aug. 2027) | Rapoarte sectoriale cu plată (test de preț), pagina firmei, hartă pe sediul social | Primele rapoarte vândute; decizia „continuăm sau pivotăm” pe modelul 2 |
| **Luna 9–12** (sep. – nov. 2027) | Includerea bilanțurilor 2026 (dacă sunt publicate), extinderea la alte orașe, prototip „Observator” pentru un partener instituțional, test Pro/export | Pilot instituțional semnat sau respins argumentat; decizia privind modelul 3 |

### 8.4 KPI de validare

Reperele de mai jos vin din SaaS comercial cu achiziție plătită. Pentru un produs local, folosit rar, retenția săptămânală va fi probabil mai mică. Este mai potrivit să urmăriți retenția trimestrială și indicatorii de rezultat. Țintele numerice sunt decizia echipei.

| Dimensiune | KPI | Reper public |
|---|---|---|
| Achiziție | vizitatori unici lunari; utilizatori pe segment | — |
| Activare | % utilizatori noi care rulează cel puțin o analiză CAEN și văd un rezultat „sub-reprezentat” în prima sesiune | activare medie SaaS 30,22% ([Appcues](https://appcues.com/blog/product-metrics-benchmark-report)) |
| Timp până la informație | mediana secundelor până la primul grafic sectorial | niciun reper public găsit; baseline intern |
| Retenție | utilizatori care revin în luna 1; retenție trimestrială | M1 B2B SaaS: medie 46,9%, mediană 45,25% ([Userpilot](https://userpilot.com/saas-product-metrics/)) |
| Satisfacție | NPS în aplicație | mediana SaaS ~30, B2B ~41 ([SurveySparrow](https://surveysparrow.com/blog/saas-nps-benchmarks-2026/)) |
| Încredere în date | erori raportate și corectate; % indicatori cu sursă și dată | țintă internă: 100% cu sursă |
| Monetizare | scrisori de intenție sau pilot instituțional; rapoarte vândute; conversie free → Pro | freemium 3–5% „bun” ([ChartMogul](https://chartmogul.com/reports/saas-conversion-report/)) |
| Impact | cereri de finanțare sau planuri de afaceri care citează GalaBizz; citări academice și în presă | — |

---

## 9. Riscuri: CAEN Rev.3, sediul social și o cifră greșită

**Comparabilitatea CAEN.** CAEN Rev.3 se aplică din 1 ianuarie 2025, prin Ordinul INS 377/2024 ([ONRC, CAEN](https://onrc.ro/index.php/ro/caen)). Inițial, ONRC a comunicat că nu există termen-limită și nici sancțiuni pentru actualizarea codurilor ([economica.net](https://www.economica.net/onrc-anunta-ca-de-1-ianuarie-a-intrat-in-vigoare-o-versiune-noua-privind-codul-caen-si-ca-nu-exista-un-termen-limita-si-sanctiuni-pentru-actualizarea-acestuia-procedura-este-gratuita_803095.html/amp)). StartupCafe raportează însă că HG 284/2025 a fixat termenul de actualizare la 25 septembrie 2026 ([StartupCafe](https://startupcafe.ro/termen-pentru-actualizarea-codurilor-caen-la-rev-3-de-catre-firme-pfa-si-alte-persoane-juridice-stabilit-de-guvern-78962)). Textul HG nu a fost verificat. Indiferent de termen, **datele 2024–2026 amestecă Rev.2 și Rev.3**, iar seriile sectoriale se rup. Remedii: tabelă de corespondență, agregare la nivel de diviziune sau secțiune și marcarea anului de ruptură pe grafice.

**Geografia după sediul social.** Datele ONRC acoperă sediul social. Punctele de lucru nu apar în descrierea setului ([data.gov.ro](https://data.gov.ro/dataset/firme-04-11-2026)). Numărul de salariați din bilanț este cel total al firmei. Un lanț național cu magazine în Galați și sediul în București „nu există” în statistica locală. Riscul afectează exact sectoarele de retail și servicii în care GalaBizz ar găsi „goluri”: **un gol poate fi un artefact al sediului social**. Riscul trebuie spus explicit pe fiecare rezultat.

**Revizuiri și depuneri întârziate.** Existența setului „Situații financiare 2024 actualizat iunie 2026” arată că anii se republică ([data.gov.ro](https://data.gov.ro/dataset/situatii_financiare_2024_actualizat)). Fiecare an trebuie versionat cu data descărcării. Eurostat are un decalaj suplimentar de circa doi ani.

**Inflația.** Comparațiile nominale pe mai mulți ani trebuie deflatate cu IPC sau IAPC.

**Licențiere.** OGL-ROU 1.0 și CC BY 4.0 permit reutilizarea comercială cu atribuire. OGL-ROU interzice însă **sugerarea unui statut oficial** sau a unei relații privilegiate cu instituția, prezentarea înșelătoare și încălcarea protecției datelor ([data.gov.ro, licențe](https://data.gov.ro/pages/licence)). Un „Observator” co-brandat cu CJ trebuie formulat atent. Regulamentul UE 2023/138 (seturi de date cu valoare ridicată), aplicabil din iunie 2024, include în categoria companii informațiile de bază și „company documents and accounts” la nivel de firmă, sub CC BY 4.0 sau echivalent ([EUR-Lex, Reg. 2023/138](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R0138)). Direcția de reglementare favorizează deci GalaBizz, dar implementarea românească (inclusiv un API dedicat) nu a fost verificată. Datele concurenților (ListaFirme, Termene) **nu** sunt surse licențiate pentru GalaBizz și, conform regulii echipei, nu se folosesc ca sursă de cifre. Această notă nu este aviz juridic.

**GDPR.** Seturile ONRC conțin reprezentanți legali și reprezentanți ai întreprinderilor familiale, adică persoane fizice. Denumirile PFA și II conțin de obicei numele persoanei. **Recomandare prudentă:** agregați PFA și II, nu afișați numele reprezentanților sau asociaților și consultați un jurist înainte de lansarea publică.

**Interpretarea.** Puține firme într-un sector nu înseamnă automat oportunitate: cererea poate fi mică, bariera de reglementare mare, logistica scumpă sau forța de muncă absentă. Shift-share nu prezice viitorul. Chiar și Census Business Builder evită scorurile de „gol”. **Recomandare:** formulare de tip „semnal de investigat”, intervale și avertismente vizibile, fără „recomandări de investiții”.

**Riscuri de piață.** ListaFirme poate adăuga normalizarea la populație într-un sprint. Termene poate răspunde la întrebări sectoriale prin Termene Agentic. RisCo Student acoperă deja studenții. Continuitatea după susținerea masterului este riscul cel mai subestimat: un observator neactualizat își pierde credibilitatea în 12 luni.

---

## 10. Concluzie

Produsul merită construit, cu condiția ca echipa să-și schimbe întrebarea de concurență. Bătălia nu e cu ListaFirme pe numărul de firme sau pe „tabelul oportunităților”, pe care îl pierde. GalaBizz poate câștiga pe calitatea răspunsului la o întrebare pe care nimeni din România nu o tratează complet: **un gol sectorial, raportat la populație și la forța de muncă și verificat pe orașe asemănătoare, cu metodă publică**. Precedentele străine (Esri, Lightcast, Census Business Builder) arată că metoda funcționează și că instituțiile o cumpără sau o finanțează. Tot ele arată că pasul de la „semnal” la „scor de oportunitate” trebuie făcut cu grijă sau deloc. Contextul Galațiului, cu un combinat în concordat, un șantier naval în contracție, fonduri de Tranziție Justă și niciun portal municipal de date, face ca nevoia să fie instituțională înainte de a fi individuală.

Poziționarea recomandată este **„Observatorul economic deschis al Galațiului”**: nu o bază de date cu firme, ci locul unde orice cifră despre economia orașului are sursă, comparație și explicație. Mesajul public evită „singura platformă care…” și „ce afacere să deschizi”. Mesajul corect este *„ce sectoare sunt sub-reprezentate în Galați față de orașe similare, de ce, și dacă orașul are oamenii pentru ele”*. Testul decisiv în 12 luni nu este numărul de utilizatori, ci un partener instituțional care acceptă să-și pună numele lângă metodă și un consultant care plătește pentru un raport. Dacă niciunul nu apare, GalaBizz rămâne un proiect academic bun, dar fără produs de piață.
