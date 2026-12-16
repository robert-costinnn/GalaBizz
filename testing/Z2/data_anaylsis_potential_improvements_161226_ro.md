RAPORT DE ÎMBUNĂTĂȚIRE A APLICAȚIEI — GalaBizz Frontend
========================================================

Scop: ce merită schimbat în aplicație, în ce ordine și de ce.
Public: echipa frontend + coordonatorul de proiect.
Stare: aplicația e funcțională pe date demo; problemele de mai jos sunt de
credibilitate, claritate și consistență, nu de funcționare de bază.


1. REZUMAT EXECUTIV
-------------------

Aplicația face deja ce trebuie: navigare clară, filtre, clasamente, comparații,
stări goale și de eroare, formatare românească corectă. Problemele rămase cad în
trei categorii:

  A. Credibilitate — datele demo contrazic subiectul aplicației
     (nu există nicio firmă din Galați) și scăderile din 2023 par o criză,
     deși sunt doar raportări lipsă.
  B. Pierdere de context — anul selectat dispare la navigare; utilizatorul
     crede că se uită la un an, de fapt vede altul.
  C. Finisaj — zgomot vizual, lipsă de indicii, accesibilitate incompletă.

Recomandare: 3 intervenții rapide (P1) înainte de orice prezentare, restul
planificat pe două iterații.


2. PRIORITĂȚI
-------------

P1 = înainte de demo/prezentare (credibilitate sau context pierdut)
P2 = următoarea iterație (claritate, efort mediu)
P3 = când există timp (finisaj, accesibilitate avansată)


3. PROBLEME P1 — DE REZOLVAT ÎNAINTE DE DEMO
-------------------------------------------

P1.1 · Nicio firmă din Galați în datele demo
  Ce vede utilizatorul: la Filtrul „Localitate = Galați” tabelul e gol, deși
  aplicația se numește GalaBizz și promite analiza Galeților.
  De ce contează: primul lucru pe care îl încearcă oricine e exact localitatea
  din titlu; un tabel gol subminează tot raportul.
  Recomandare: în datele demo, repartizează firmele astfel încât Galați să aibă
  cea mai mare pondere (ex. 10 din 24), apoi celelalte localități. Opțional,
  listează în filtrul de localitate doar orașele care au firme.
  Criteriu de acceptare: Galați întoarce firme; niciun oraș din filtrul de
  localitate nu produce listă goală la anul implicit.
  Efort: mic (o linie de generare a datelor demo).

P1.2 · Anul selectat se pierde la schimbarea paginii
  Ce vede utilizatorul: alege 2023 în Top firme, apasă „Domenii de activitate”
  și ajunge pe 2025, fără niciun indiciu că anul s-a schimbat.
  De ce contează: utilizatorul trage concluzii despre 2023 din datele lui 2025;
  într-un raport academic asta e o eroare de interpretare, nu un detaliu.
  Recomandare: păstrează anul la orice navigare (linkurile din meniu și din
  panouri să includă anul curent). Alternativ, ține anul într-un singur loc
  (stare globală sau parametru de rută) și afișează-l vizibil în titlul paginii.
  Criteriu de acceptare: schimbi anul o dată și rămâne același pe toate
  ecranele, inclusiv după refresh și după linkurile din dashboard.
  Efort: mic-mediu (atinge toate linkurile interne).

P1.3 · Scăderea din 2023 arată ca o criză, dar e lipsă de date
  Ce vede utilizatorul: cifra de afaceri totală scade de la ~349 mil. la ~244 mil.
  între 2025 și 2023, fără nicio explicație.
  De ce contează: e cea mai vizibilă cifră din dashboard; o scădere de 30% fără
  context devine o concluzie economică falsă în prezentare.
  Recomandare: afișează acoperirea pe an (ex. „21 din 24 firme au depus bilanț ·
  87,5%”) lângă selectorul de an sau sub cardurile din dashboard, plus un
  indicator scurt pe graficele anuale.
  Criteriu de acceptare: pentru fiecare an, dashboardul arată procentul de
  acoperire; anul cu date lipsă e evident marcat.
  Efort: mic (datele există deja în backend).


4. PROBLEME P2 — CLARITATE ȘI CONSISTENȚĂ
-----------------------------------------

P2.1 · Încărcarea înlocuiește conținutul
  La fiecare filtru sau schimbare de an, tot conținutul dispare înlocuit de
  „Se încarcă datele…”, deci pagina „sare”.
  Recomandare: păstrează datele anterioare estompate până sosesc cele noi
  (stale-while-revalidate) sau folosește schelete de dimensiunea conținutului.
  Criteriu: la schimbarea unui filtru, tabelul nu-și schimbă înălțimea.

P2.2 · Căutarea trimite o cerere la fiecare tastă
  Fiecare literă tastată declanșează o cerere; pe backend real înseamnă trafic
  inutil și rezultate care se succed vizual.
  Recomandare: debounce 250–300 ms pe câmpul de căutare (păstrează restul
  filtrelor imediate).
  Criteriu: scrii „Pixelost” și pleacă o singură cerere.

P2.3 · Coloana „An” din tabelul de firme e de prisos
  Toate rândurile au același an (cel selectat global), deci coloana repetă o
  informație deja vizibilă în topbar.
  Recomandare: scoate coloana; dacă vreodată lista amestecă ani, mută anul
  lângă cifre (ex. „Cifră de afaceri · 2025”).
  Criteriu: tabelul are cu o coloană mai puțin și rămâne lizibil pe 1280 px.

P2.4 · Limita de 5 firme la comparații e invizibilă
  Căsuțele se dezactivează fără explicație; utilizatorul crede că aplicația
  s-a blocat.
  Recomandare: text explicit lângă contor („Maxim 5 firme simultan”) și un
  mesaj scurt când se atinge limita.
  Criteriu: la a 5-a selecție apare explicația, nu doar căsuțe gri.

P2.5 · Inconsistență între panourile din dashboard
  „Top 5 după profit” are link către clasamente, „Top 5 domenii după profit”
  nu are link către domenii; „Top 5 după cifra de afaceri” nu are niciun link.
  Recomandare: fiecare panou de top primește același tip de acțiune „Vezi tot”.
  Criteriu: toate cele 3 panouri au link consecvent, în același loc.

P2.6 · Pragurile financiare nu au formatare sau ajutor
  Câmpurile „Profit minim (RON)” acceptă orice număr, fără separator de mii
  și fără exemple.
  Recomandare: placeholder cu exemplu („ex. 1.000.000”), afișare formatată la
  ieșire, validare pentru valori negative absurde.
  Criteriu: utilizatorul înțelege unitatea și ordinul de mărime fără să tasteze.

P2.7 · Stările goale sunt informative, dar fără ieșire
  „Nu există firme pentru filtrele selectate.” nu oferă nicio acțiune.
  Recomandare: adaugă „Resetează filtrele” direct în mesaj; la comparații,
  „Alege firma din listă”.
  Criteriu: din orice stare goală se poate reveni într-un singur clic.


5. PROBLEME P3 — FINISAJ ȘI ACCESIBILITATE
------------------------------------------

P3.1 · Comutatorul de temă are etichetă fixă
  În modul întunecat, butonul se anunță tot „Temă întunecată”, deși ar activa
  tema luminoasă. Cititoarele de ecran primesc o instrucțiune greșită.
  Recomandare: eticheta = acțiunea disponibilă („Activează tema luminoasă”).
  Criteriu: eticheta se schimbă odată cu tema.

P3.2 · Graficele nu au alternativă textuală
  Graficele au nume accesibil, dar valoarea fiecărui an nu e disponibilă
  fără mouse.
  Recomandare: un tabel ascuns vizual (sau buton „Vezi datele”) cu anii și
  valorile, pentru cititoare de ecran și pentru tipărire.
  Criteriu: fiecare grafic are echivalent tabelar.

P3.3 · Lipsește trasabilitatea sursei în interfață
  Nu se vede de unde vin cifrele și la ce dată sunt actualizate. Manualul QA
  cere ca orice valoare să poată fi urmărită până la sursa primară.
  Recomandare: în „Despre platformă” și în subsolul paginii, afișează sursa
  (MF/ANAF, INS, ONRC) și data livrabilului de date.
  Criteriu: orice ecran permite identificarea sursei și a versiunii de date.

P3.4 · Mobil: tabelele cer derulare orizontală
  Pe 390 px, tabelele late sunt greu de citit.
  Recomandare: varianta card pe mobil (nume + 3 indicatori) sau ascunderea
  coloanelor secundare, cu un comutator „Detalii”.
  Criteriu: pe 390 px, informația principală e vizibilă fără scroll orizontal.

P3.5 · Pagina 404 oferă o singură ieșire
  „Pagina nu există” trimite doar la Dashboard.
  Recomandare: adaugă link către lista de firme și către pagina anterioară.
  Criteriu: 404 cu 2–3 căi de continuare.


6. TABEL DE PRIORITIZARE
------------------------

| #    | Problemă                                   | Impact                | Efort | Prioritate |
|------|--------------------------------------------|-----------------------|-------|------------|
| P1.1 | Fără firme în Galați                        | credibilitate demo   | mic   | P1         |
| P1.2 | Anul se pierde la navigare                   | concluzii greșite     | mediu | P1         |
| P1.3 | Scădere 2023 fără explicarea acoperirii      | interpretare falsă    | mic   | P1         |
| P2.1 | Încărcarea înlocuiește conținutul            | percepție de instabilitate | mediu | P2    |
| P2.2 | Cerere la fiecare tastă                      | performanță, backend | mic   | P2         |
| P2.3 | Coloana „An” redundantă                      | lizibilitate          | mic   | P2         |
| P2.4 | Limita de 5 firme nevăzută                   | confuzie              | mic   | P2         |
| P2.5 | Linkuri inconsistente în dashboard           | orientare             | mic   | P2         |
| P2.6 | Praguri fără formatare/ajutor                | erori de introducere  | mic   | P2         |
| P2.7 | Stări goale fără ieșire                      | efort de recuperare   | mic   | P2         |
| P3.1 | Eticheta temei                                | accesibilitate        | mic   | P3         |
| P3.2 | Grafice fără alternativă textuală            | accesibilitate        | mediu | P3         |
| P3.3 | Sursa datelor nu se vede                    | trasabilitate QA      | mic   | P3         |
| P3.4 | Mobil: tabele late                           | utilizare pe telefon  | mare  | P3         |
| P3.5 | 404 cu o singură ieșire                      | orientare             | mic   | P3         |


7. PLAN PROPUS
--------------

Iterația 1 (înainte de prezentare): P1.1, P1.2, P1.3 — se rezolvă în câteva ore
și elimină riscul de a prezenta concluzii false.

Iterația 2 (o săptămână): P2.1–P2.7 — claritate și performanță percepută;
nu schimbă structura aplicației, doar felul în care se simte.

Iterația 3 (când se stabilizează datele reale): P3.1–P3.5, cu accent pe
transferul de la date demo la livrabilul real și pe accesibilitate.

În paralel, pe partea de date: asigurarea acoperirii (procent de firme cu bilanț
pe fiecare an) ca informație afișată, conform cerinței de trasabilitate.


8. CE FUNCȚIONEAZĂ BINE (DE PĂSTRAT)
------------------------------------

- Structura de navigare: 6 secțiuni clare, pagina activă evidentă.
- Formatarea românească a sumelor și procentelor, cu separator de mii.
- Tratarea corectă a raportărilor lipsă: „—” / mesaj explicit, niciodată 0.
- Stările de eroare cu „Reîncearcă” și 404 tradus în limbaj de business.
- Linkurile adânci care păstrează filtrele (`?caen=`, `?firm=`, `?year=`).
- Tema persistentă și meniul mobil funcțional.
- Graficele au deja nume accesibil și legendă.

Acestea sunt argumentele pentru care aplicația poate fi prezentată; problemele
de mai sus sunt corecturi, nu rescrieri.


9. VERIFICARE DUPĂ FIX
----------------------

Fiecare problemă de mai sus are un test dedicat în suita existentă, marcat
în acest moment ca „de rezolvat”. După fix, testul respectiv trece fără
modificări de cod în suită, ceea ce confirmă că problema a dispărut cu adevărat.
Celelalte puncte se adaugă ca teste noi, pe măsură ce se implementează.
