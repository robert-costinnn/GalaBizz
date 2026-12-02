# GalaBizz Frontend

Interfață React și TypeScript pentru analiza firmelor din Galați. Modul demonstrativ include 24 de firme fictive și raportări pentru 2022–2025. Unele raportări lipsesc, iar unele firme au pierderi.

## Pornire locală

Cu Node.js 20.19+ sau 22.12+ și pnpm 11, din acest director:

```bash
pnpm install --frozen-lockfile
pnpm dev
```

Deschide adresa afișată de Vite. Răspunsurile HTTP sunt simulate în browser de Mock Service Worker. Pentru modul demonstrativ, folosește localhost sau HTTPS. Un apel prin curl la serverul Vite nu trece prin service worker.

```bash
pnpm build
pnpm preview
```

## Contract REST

Toate rutele de mai jos folosesc prefixul implicit `/api`. Tipurile de răspuns și serviciile Axios sunt în `src/api.ts`. Handler-ele demonstrative sunt în `src/mocks.ts`.

| Metodă și rută | Parametri | Răspuns |
| --- | --- | --- |
| GET `/options` | — | Ani disponibili, localități și domenii |
| GET `/statistics` | `year` | Indicatori, istoric, domenii și două topuri |
| GET `/companies` | `year`, `search`, `caen`, `city`, `minProfit`, `maxProfit`, `minRevenue`, `maxRevenue`, `sort`, `page`, `pageSize` | `{ items, total }`, cu totalul după filtrare înainte de paginare |
| GET `/companies/:id` | ID stabil | Profil și raportări anuale, sau HTTP 404 |
| GET `/companies/top` | `year`, `metric` | Rânduri ordonate descrescător după indicator |
| GET `/domains` | `year` | Agregate pe cod CAEN și istoric |
| GET `/companies/compare` | `ids` separate prin virgulă | Profilurile și raportările în ordinea selecției |

Paginile pornesc de la 1. Sortarea folosește formatul `profit:desc`, cu câmpurile `name`, `profit`, `revenue` și `employees`. Clasamentele acceptă suplimentar `margin` și `growth`. Creșterea profitului compară anul selectat cu anul calendaristic precedent și folosește valoarea absolută a profitului precedent ca numitor. Dacă raportarea precedentă lipsește ori are profit zero, firma nu apare în clasamentul de creștere. Sumele sunt exprimate în RON, iar lista conține firmele care au raportat în anul cerut.

## Conectare la backend

Copiază `.env.example` în `.env.local` și setează `VITE_USE_MOCKS=false` și `VITE_API_URL` la adresa de bază a API-ului. Repornește Vite sau reconstruiește aplicația. Dacă backendul implementează contractul de mai sus, componentele și apelurile Axios pot fi păstrate. Pentru hosting static, configurează rutarea SPA către `index.html`.
