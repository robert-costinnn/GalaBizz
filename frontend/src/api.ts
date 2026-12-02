import axios from 'axios';

export const useMocks = import.meta.env.VITE_USE_MOCKS !== 'false';
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api', timeout: 10000 });

export interface Report {
  year: number;
  revenue: number;
  profit: number;
  employees: number;
}
export interface Company {
  id: number;
  name: string;
  cui: string;
  city: string;
  address: string;
  caen: string;
  sector: string;
}
export type CompanyRow = Company & Report;
export type CompanyDetail = Company & { reports: Report[] };
export type Metric = 'profit' | 'revenue' | 'employees' | 'margin' | 'growth';
export type Ranking = CompanyRow & { value: number };
export interface Sector {
  caen: string;
  name: string;
  count: number;
  profit: number;
  revenue: number;
  averageProfit: number;
  history: { year: number; profit: number; revenue: number }[];
}
export interface Statistics {
  companies: number;
  sectors: number;
  profitable: number;
  profit: number;
  revenue: number;
  history: { year: number; profit: number; revenue: number }[];
  domains: Sector[];
  topProfit: Ranking[];
  topRevenue: Ranking[];
}
export interface CompanyQuery {
  year: number;
  search: string;
  caen: string;
  city: string;
  minProfit: string;
  maxProfit: string;
  minRevenue: string;
  maxRevenue: string;
  sort: string;
  page: number;
  pageSize: number;
}
async function get<T>(path: string, signal: AbortSignal, params?: object) {
  return (await api.get<T>(path, { signal, params })).data;
}
export const services = {
  options: (signal: AbortSignal) =>
    get<{ years: number[]; cities: string[]; domains: { caen: string; name: string }[] }>('/options', signal),
  statistics: (year: number, signal: AbortSignal) => get<Statistics>('/statistics', signal, { year }),
  companies: (query: CompanyQuery, signal: AbortSignal) =>
    get<{ items: CompanyRow[]; total: number }>('/companies', signal, query),
  company: (id: string, signal: AbortSignal) => get<CompanyDetail>('/companies/' + encodeURIComponent(id), signal),
  rankings: (year: number, metric: Metric, signal: AbortSignal) =>
    get<Ranking[]>('/companies/top', signal, { year, metric }),
  domains: (year: number, signal: AbortSignal) => get<Sector[]>('/domains', signal, { year }),
  compare: (ids: string[], signal: AbortSignal) =>
    get<CompanyDetail[]>('/companies/compare', signal, { ids: ids.join(',') }),
};
