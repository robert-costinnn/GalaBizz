import { delay, http, HttpResponse } from 'msw';
import { setupWorker } from 'msw/browser';
import type { CompanyDetail, CompanyRow, Metric, Ranking, Sector, Statistics } from './api';

const domains = [
  { caen: '2511', name: 'Construcții metalice', names: ['Feronix', 'NordArc', 'Atelier Vector', 'Moldiva'] },
  { caen: '4941', name: 'Transport rutier', names: ['Dunavelo', 'Traseon', 'Portavia', 'Rondo Cargo'] },
  { caen: '6201', name: 'Servicii IT', names: ['Pixelost', 'Sfera Byte', 'Lumicode', 'Nexorit'] },
  { caen: '1071', name: 'Industrie alimentară', names: ['Cuptorul Verde', 'Ceralis', 'Grânar Urban', 'Aluna Nord'] },
  { caen: '4120', name: 'Construcții civile', names: ['Habitaro', 'Bastion Delta', 'Terra Axial', 'Modul Est'] },
  { caen: '4690', name: 'Comerț cu ridicata', names: ['Mercavio', 'Depozit Atlas', 'Comertia', 'Axa Distribuție'] },
];
const cities = ['Galați', 'Tecuci', 'Târgu Bujor', 'Berești', 'Pechea'];
const years = [2025, 2024, 2023, 2022];
const companies: CompanyDetail[] = domains.flatMap((domain, group) =>
  domain.names.map((name, offset) => {
    const id = group * 4 + offset + 1;
    const city = cities[(id + group) % cities.length];
    const reports = [...years].reverse().filter(year => !(id % 7 === 0 && year === 2023)).map(year => {
      const revenue = Math.round((31 - id) * (410000 + (id % 4) * 95000) * (1 + (year - 2022) * .14));
      const profit = Math.round(revenue * ((id % 5 + 2) * .034 + (year - 2022) * .009) * (id % 11 === 0 ? -.48 : 1));
      return { year, revenue, profit, employees: (31 - id) * (id % 4 + 2) + (year - 2022) * 4 };
    });
    return { id, name: name + ' SRL', cui: 'DEMO-' + String(id).padStart(4, '0'), city,
      address: 'Adresă demonstrativă, ' + city, caen: domain.caen, sector: domain.name, reports };
  }),
);
function rows(year: number): CompanyRow[] {
  return companies.flatMap(({ reports, ...company }) => {
    const report = reports.find(item => item.year === year);
    return report ? [{ ...company, ...report }] : [];
  });
}
function totals(items: CompanyRow[]) {
  return items.reduce((sum, item) => ({ profit: sum.profit + item.profit, revenue: sum.revenue + item.revenue }), { profit: 0, revenue: 0 });
}
function sectors(year: number): Sector[] {
  const items = rows(year);
  return domains.map(({ caen, name }) => {
    const group = items.filter(item => item.caen === caen);
    const total = totals(group);
    return { caen, name, count: group.length, ...total, averageProfit: group.length ? total.profit / group.length : 0,
      history: [...years].reverse().map(year => ({ year, ...totals(rows(year).filter(item => item.caen === caen)) })) };
  }).sort((a, b) => b.profit - a.profit);
}
function rankings(year: number, metric: Metric): Ranking[] {
  const previous = new Map(rows(year - 1).map(item => [item.id, item.profit]));
  return rows(year).flatMap(item => {
    const prior = previous.get(item.id);
    if (metric === 'growth' && (prior === undefined || prior === 0)) return [];
    if (metric === 'margin' && item.revenue === 0) return [];
    const value = metric === 'growth' ? (item.profit - prior!) / Math.abs(prior!) * 100
      : metric === 'margin' ? item.profit / item.revenue * 100 : item[metric];
    return [{ ...item, value }];
  }).sort((a, b) => b.value - a.value);
}
const base = new URL(import.meta.env.VITE_API_URL || '/api', location.origin).href.replace(/\/$/, '');
function endpoint(path: string, get: (query: URLSearchParams, id: string) => unknown) {
  return http.get(base + path, async ({ request, params }) => {
    await delay(240);
    const result = get(new URL(request.url).searchParams, String(params.id ?? ''));
    return result instanceof Response ? result : Response.json(result);
  });
}
const getYear = (query: URLSearchParams) => Number(query.get('year') || years[0]);
const normalize = (value: string) => value.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
export const worker = setupWorker(
  endpoint('/options', () => ({ years, cities, domains: domains.map(({ caen, name }) => ({ caen, name })) })),
  endpoint('/statistics', query => {
    const year = getYear(query);
    const items = rows(year);
    const result: Statistics = { companies: items.length, sectors: new Set(items.map(item => item.caen)).size,
      profitable: items.filter(item => item.profit > 0).length, ...totals(items), domains: sectors(year),
      history: [...years].reverse().filter(item => item <= year).map(year => ({ year, ...totals(rows(year)) })),
      topProfit: rankings(year, 'profit').slice(0, 5), topRevenue: rankings(year, 'revenue').slice(0, 5) };
    return result;
  }),
  endpoint('/domains', query => sectors(getYear(query))),
  endpoint('/companies/top', query => {
    const metric = query.get('metric') || 'profit';
    return ['profit', 'revenue', 'employees', 'margin', 'growth'].includes(metric)
      ? rankings(getYear(query), metric as Metric) : new HttpResponse(null, { status: 400 });
  }),
  endpoint('/companies/compare', query => {
    const ids = (query.get('ids') || '').split(',').map(Number);
    return ids.flatMap(id => companies.find(company => company.id === id) || []);
  }),
  endpoint('/companies/:id', (_query, id) => companies.find(item => item.id === Number(id))
    ?? new HttpResponse(null, { status: 404 })),
  endpoint('/companies', query => {
    const search = normalize(query.get('search')?.trim() || '');
    const caen = query.get('caen');
    const city = query.get('city');
    const within = (value: number, min: string, max: string) =>
      (!query.get(min) || value >= Number(query.get(min))) && (!query.get(max) || value <= Number(query.get(max)));
    const items = rows(getYear(query)).filter(item =>
      normalize(item.name + ' ' + item.cui).includes(search) && (!caen || item.caen === caen) &&
      (!city || item.city === city) && within(item.profit, 'minProfit', 'maxProfit') &&
      within(item.revenue, 'minRevenue', 'maxRevenue'));
    const [field, direction] = (query.get('sort') || 'profit:desc').split(':');
    items.sort((a, b) => {
      const order = field === 'name' ? a.name.localeCompare(b.name, 'ro')
        : field === 'revenue' ? a.revenue - b.revenue : field === 'employees' ? a.employees - b.employees : a.profit - b.profit;
      return direction === 'asc' ? order : -order;
    });
    const page = Math.max(1, Number(query.get('page')) || 1);
    const size = Math.min(100, Math.max(1, Number(query.get('pageSize')) || 10));
    return { items: items.slice((page - 1) * size, page * size), total: items.length };
  }),
);
