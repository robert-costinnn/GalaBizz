# Ghid de redactare: GalaBizz Weekly

> Șablonul ediției: `weekly-sablon.html` · Culori și logo: `../identitate-brand.md` · Public: `../public-tinta.md`

## 1. Pe scurt

| | |
|---|---|
| **Ce este** | Newsletter săptămânal despre economia județului Galați: știri, statistici, clasamente și tendințe. |
| **Pentru cine** | În primul rând antreprenori și viitori antreprenori (S1), apoi studenți (S4), investitori (S2) și consultanți (S5). |
| **Responsabil** | Dediu George Cosmin |
| **Când apare** | Vineri, la ora 12:00. E recapitularea săptămânii care se încheie. |
| **Cât durează cititul** | 5 minute, adică 600–900 de cuvinte. |
| **Ton** | Clar, fără jargon, cu cifre explicate. Fiecare cifră e urmată de „ce înseamnă” sau „de ce contează”. |

## 2. Regula de aur

**Nicio cifră fără sursă.** Este aceeași regulă ca în `public-tinta.md`. Fiecare cifră, nume de firmă și știre are o sursă care poate fi verificată. Dacă nu găsim sursa, informația nu intră în ediție.

## 3. Secțiunile, în ordine

| # | Secțiune | Ce conține | Lungime | De unde luăm datele |
|---|---|---|---|---|
| 1 | **Titlu + deschidere** | Titlul ediției (cele 2–3 subiecte principale) și 2–3 propoziții despre ce s-a întâmplat în săptămâna care se încheie. Urmează cuprinsul. | 50 de cuvinte | Rezumatul ediției |
| 2 | **Cifrele săptămânii** | 4 indicatori pentru tot județul, cu variația față de anul trecut. | 4 casete | Platforma GalaBizz (ANAF, ONRC) |
| 3 | **Știri pe scurt** | 5 știri: 2 din Galați, 2 naționale, 1 despre fonduri sau UE. Fiecare are titlu, o propoziție „ce înseamnă pentru firme” și link la sursă. | 5 × 30 de cuvinte | Presă locală, Monitorul Oficial, BNR, ADR Sud-Est, SEAP |
| 4 | **Clasamentul săptămânii** | Top 10. Criteriul se schimbă de la o săptămână la alta, după rotația de mai jos. | Tabel | Platforma GalaBizz |
| 5 | **Domeniul săptămânii** | Un domeniu CAEN, cu grafic pe 5 ani și o concluzie. | 1 grafic + 2 propoziții | Platforma GalaBizz |
| 6 | **Tendința săptămânii** | Un fenomen explicat: ce se întâmplă, cifra care arată asta și „de ce contează”. | 80–120 de cuvinte | Platforma GalaBizz + context din presă |
| 7 | **Firma săptămânii** | Profil scurt cu 4 indicatori și motivul pentru care am ales-o. | 60 de cuvinte | Platforma GalaBizz, listafirme / ANAF |
| 8 | **Calendarul antreprenorului** | 2–4 termene din următoarele 2 săptămâni: fiscale, licitații, apeluri de finanțare. | Tabel | anaf.ro (calendar fiscal), SEAP, ADR Sud-Est |
| 9 | **Știai că?** | O singură statistică surprinzătoare, explicată într-o propoziție. | 25 de cuvinte | Platforma GalaBizz, INS |
| 10 | **Feedback** | 3 butoane (util / așa și așa / nu) și invitația de a răspunde la email. | fix | — |

### Rotația clasamentelor (secțiunea 4)

| Săptămâna din lună | Criteriu |
|---|---|
| 1 | Profit net |
| 2 | Cifra de afaceri |
| 3 | Cea mai mare creștere a profitului (%) |
| 4 | Număr de angajați |
| 5 (dacă există) | Rata profitului (marja) |

### Rotația domeniilor (secțiunea 5)

Câte un domeniu pe săptămână, prin rotație, apoi de la capăt: transport și logistică → construcții → comerț cu amănuntul → IT → industrie metalurgică → agricultură → HoReCa → sănătate → servicii profesionale → energie.

## 4. Fluxul săptămânal

Coordonează: **Dediu George Cosmin**. Coloana „Cine” se completează pe măsură ce intră și alți membri.

| Zi | Ce se face | Cine |
|---|---|---|
| **Luni** | Se aleg subiectele: tendința, firma și domeniul. | Cosmin |
| **Marți** | Se extrag datele din bilanțurile ANAF (vezi secțiunea 5). | Cosmin |
| **Miercuri** | Se colectează știrile săptămânii și termenele din calendar. | Cosmin |
| **Joi** | Se scrie ediția în șablon. Seara se face verificarea: fiecare cifră are sursă, linkurile merg, nu au rămas texte marcate cu galben. | Cosmin + un coleg pentru verificare |
| **Vineri** | Dimineața: știrile de ultimă oră și emailul de test. **La 12:00: trimiterea.** | Cosmin |

## 5. De unde luăm datele reale acum

Platforma GalaBizz nu are încă datele importate, așa că pentru primele ediții le extragem manual din aceleași surse publice pe care le va folosi și backend-ul.

| Ce ne trebuie | Sursa | Cum |
|---|---|---|
| Cifra de afaceri, profitul, angajații pe firme (toată țara, pe ani) | **data.gov.ro**, setul de date al Ministerului Finanțelor cu situațiile financiare anuale | Descarci fișierul pe anul dorit, păstrezi doar firmele din județul Galați (după adresă sau după lista ONRC) și sortezi în Excel. |
| Datele unei firme anume (CUI, bilanț, stare) | **anaf.ro**, căutare după CUI | Pentru firma săptămânii și pentru verificarea topurilor. |
| Firme înființate sau radiate | **ONRC**, statistici lunare | Pentru indicatorul „firme noi”. |
| Context național (inflație, salarii) | **INS**, tempo-online | Pentru comparații și pentru „Știai că?”. |

**Atenție:** bilanțurile anuale apar cu întârziere (cele pe 2025 sunt complete abia în a doua parte a lui 2026), deci clasamentele sunt pe ultimul an complet. Asta se scrie mereu în tabel („Top 10 după profit net, 2025”). Fișierele descărcate și calculele le păstrăm în `newsletter/date/`, câte un subfolder pentru fiecare ediție, ca orice cifră să poată fi verificată.

## 6. Lista de verificare înainte de trimitere

- [ ] Nu a rămas niciun text marcat cu galben (`class="x"`) în ediție.
- [ ] Fiecare cifră are sursa notată în documentul de lucru.
- [ ] Toate linkurile din știri se deschid.
- [ ] Data și numărul ediției sunt corecte.
- [ ] Termenele din calendar sunt verificate pe anaf.ro.
- [ ] Emailul de test arată bine pe telefon și în Gmail / Outlook.
- [ ] Subiectul emailului are sub 60 de caractere.

## 7. Subiectul emailului

Formula: **cele 2–3 subiecte ale ediției**, fără majuscule peste tot și fără semne de exclamare.

Exemple:
- „Port aglomerat, IT în creștere și un nou termen fiscal”
- „Top 10 firme din Galați după profit + ce lipsește din oraș”
- „Construcțiile cresc, profitul nu. Ce arată datele”

## 8. De decis

- [ ] **Platforma de trimitere: încă nedecisă.** Variante gratuite: Brevo (300 de emailuri pe zi), Mailchimp (500 de abonați), Substack (cu arhivă publică). Șablonul HTML trebuie adaptat pentru platforma aleasă.
- [ ] Formularul de abonare: pe site, în aplicație, în link-ul din bio de pe Instagram.
- [x] Ziua și ora: vineri, 12:00.
- [x] Responsabil: Dediu George Cosmin.
- [x] Datele: reale, extrase manual din bilanțurile ANAF, până când platforma le importă.
- [ ] Respectarea GDPR: consimțământ la abonare, link de dezabonare în fiecare email, politica de confidențialitate.
