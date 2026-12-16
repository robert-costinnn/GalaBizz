# Simulare de trimitere: GalaBizz Weekly nr. 1

> ⚠️ **Trimitere simulată.** Nu a plecat niciun email. Platforma de trimitere nu e aleasă încă (Brevo / Mailchimp / Substack), iar cifrele din ediție sunt de exemplu, marcate cu galben în `weekly-sablon.html`.

## Fișa de trimitere

Format asemănător cu fișa de postare din `README-marketing.md`, secțiunea 9.

```yaml
editie: 1
data_trimitere: 2026-12-18 12:00
platforma: simulare            # de ales: Brevo · Mailchimp · Substack
expeditor: "GalaBizz <newsletter@galabizz.ro>"   # adresă de exemplu
subiect: "Port aglomerat, IT în creștere și un nou termen fiscal"
preheader: "Economia Galațiului, în fiecare vineri la prânz"
continut: newsletter/weekly-sablon.html
lista: abonati-test            # fără abonați reali
cifre_folosite: exemplu        # de înlocuit cu date ANAF / data-analysis
sursa_cifre: "—"
responsabil: Dediu George Cosmin
status: draft                  # draft · verificat · aprobat · trimis
```

## Ce s-ar fi întâmplat la o trimitere reală

| Pas | Ce face | Rezultat în simulare |
|---|---|---|
| 1 | Joi: ediția e completată în șablon cu datele săptămânii | ✅ șablonul există, cifrele sunt de exemplu |
| 2 | Joi seara: verificare (surse, linkuri, niciun text galben rămas) | ⬜ nefăcută: cifrele sunt de exemplu |
| 3 | Vineri dimineață: email de test către echipă | ⬜ simulat |
| 4 | Vineri, 12:00: trimiterea către lista de abonați | ⬜ simulat, 0 emailuri trimise |
| 5 | Luni: raport cu rata de deschidere și click-uri | ⬜ nemăsurat |

## Indicatori de urmărit după trimiterile reale

Se adaugă la KPI-urile din `README-marketing.md` (secțiunea 7). Un indicator nemăsurat se notează „nemăsurat”, nu zero.

| Indicator | Formulă | Condiție |
|---|---|---|
| `rata_deschidere` | `emailuri_deschise / emailuri_livrate` | `emailuri_livrate > 0` |
| `rata_click` | `click_uri_unice / emailuri_livrate` | `emailuri_livrate > 0` |
| `rata_dezabonare` | `dezabonari / emailuri_livrate` | `emailuri_livrate > 0` |
| `crestere_abonati` | `(abonati_final − abonati_initial) / abonati_initial` | `abonati_initial > 0` |

| Indicator | Valoare ediția 1 |
|---|---|
| Emailuri livrate | nemăsurat (simulare) |
| Rata de deschidere | nemăsurat |
| Rata de click | nemăsurat |
| Dezabonări | nemăsurat |
