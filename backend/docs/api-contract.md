# Contract API v1 — exemple (pentru frontend + teste)

Prefix: `/api/v1`. `VITE_API_URL=https://<host>/api/v1`.
Toate valorile financiare pot fi `null`. `id` = CUI.

## `GET /companies`

```
/api/v1/companies?judet=Galați&min_profit=0&an=2025&sort=-net_profit&page=1&page_size=25
```

```json
{
  "items": [
    {
      "id": 1590082,
      "name": "OMV PETROM S.A.",
      "cui": "1590082",
      "address": null,
      "city": "Galați",
      "county": "Galați",
      "caenCode": "0610",
      "caenDivision": "06",
      "domain": "Industria extractiva",
      "revenue": 1000000,
      "netProfit": 120000,
      "netMargin": 0.12,
      "employees": 50,
      "profitPerEmployee": 2400,
      "year": 2025,
      "status": "activa"
    }
  ],
  "meta": { "page": 1, "pageSize": 25, "totalItems": 1, "totalPages": 1 }
}
```

Reguli: `sort` doar pe `net_profit | revenue | net_margin | employees | name`;
valoare în afara whitelist-ului → `400`.

## `GET /companies/{cui}`

Același obiect `Company`, plus `history: [{year, revenue, netProfit, netMargin}]`.

## `GET /companies/top?by=profit&limit=10&an=2025&judet=Galați`

```json
[
  { "rank": 1, "company": { "id": 1590082, "name": "OMV PETROM S.A.", "netProfit": 120000 } }
]
```

## `GET /domains?an=2025&judet=Galați`

```json
[
  {
    "code": "06",
    "name": "Industria extractiva",
    "companiesCount": 12,
    "totalRevenue": 18200000,
    "totalProfit": 2100000,
    "medianMargin": 0.11
  }
]
```

## `GET /statistics?an=2025`

```json
{
  "totalCompanies": 4213,
  "totalRevenue": 9123456789,
  "totalProfit": 812345678,
  "profitableCompanies": 2731,
  "totalDomains": 21,
  "year": 2025
}
```

## `GET /statistics/profit?grupare=domeniu&an=2025`

```json
[
  { "label": "Comert cu ridicata si cu amanuntul", "value": 210000000, "companiesCount": 1240 }
]
```

## `GET /opportunities?localitate=Galați&an=2025`

```json
[
  {
    "caenDivision": "62",
    "domain": "Informatii si comunicatii",
    "companiesPer1000": 0.8,
    "benchmark": 2.1,
    "gap": 1.3,
    "opportunityScore": 0.72,
    "confidence": "medie",
    "companiesCount": 42
  }
]
```

> Câmpul `confidence` + `companiesCount` sunt obligatorii: nu publicăm o concluzie
> de „oportunitate" fără volumul pe care se bazează (vezi `docs/DIRECTIE.md`, D3).

## Erori

```json
{ "detail": "Parametrul 'sort' trebuie sa fie unul dintre: net_profit, revenue, net_margin" }
```

## Mock pentru frontend

Până când API-ul e gata, frontend poate porni de la
`data/output/firme_<an>.json` (generat de ETL) și poate face mapping
`cifra_afaceri → revenue`, `profit_net → netProfit`, `domeniu → domain`.
