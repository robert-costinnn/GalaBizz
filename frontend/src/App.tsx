import { useEffect, useId, useState, type ReactNode } from 'react';
import { Link, NavLink, Route, Routes, useParams, useSearchParams } from 'react-router-dom';
import { Activity, Building2, ChartNoAxesCombined, CircleHelp, GitCompareArrows, LayoutDashboard, Layers3, Menu, Moon, Search, Sun, Trophy, TrendingUp, Wallet, X } from 'lucide-react';
import { Area, Bar, CartesianGrid, ComposedChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import axios from 'axios';
import { services, useMocks, type CompanyQuery, type CompanyRow, type Metric } from './api';

const integer = new Intl.NumberFormat('ro-RO');
const money = new Intl.NumberFormat('ro-RO', { style: 'currency', currency: 'RON', maximumFractionDigits: 0 });
const compact = new Intl.NumberFormat('ro-RO', { notation: 'compact', maximumFractionDigits: 1 });
const percent = new Intl.NumberFormat('ro-RO', { maximumFractionDigits: 1 });
const formatMoney = (value: number) => money.format(value);
const formatInt = (value: number) => integer.format(value);
const formatPct = (value: number) => percent.format(value) + '%';

const metricLabels: Record<Metric, string> = {
  profit: 'Profit net', revenue: 'Cifră de afaceri', employees: 'Angajați', margin: 'Rata profitului', growth: 'Creșterea profitului',
};
const nav = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/companies', label: 'Firme', icon: Building2 },
  { to: '/rankings', label: 'Top firme', icon: Trophy },
  { to: '/domains', label: 'Domenii de activitate', icon: Layers3 },
  { to: '/comparison', label: 'Comparații', icon: GitCompareArrows },
  { to: '/about', label: 'Despre platformă', icon: CircleHelp },
];

function useRequest<T>(key: string, load: (signal: AbortSignal) => Promise<T>) {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<{ key: string; data?: T; error?: string }>();
  const requestKey = key + '/' + attempt;
  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal).then(data => {
      if (!controller.signal.aborted) setState({ key: requestKey, data });
    }).catch(error => {
      if (!controller.signal.aborted) {
        const message = axios.isAxiosError(error) && error.response?.status === 404
          ? 'Înregistrarea căutată nu există.'
          : 'Datele nu au putut fi încărcate.';
        setState({ key: requestKey, error: message });
      }
    });
    return () => controller.abort();
    // The request key includes all parameters that affect the response.
  }, [requestKey]);
  return { ...(state?.key === requestKey ? state : {}), retry: () => setAttempt(value => value + 1) };
}

function Result<T>({ result, children }: {
  result: { data?: T; error?: string; retry: () => void };
  children: (data: T) => ReactNode;
}) {
  if (result.error) return <div className="notice" role="alert">{result.error} <button onClick={result.retry}>Reîncearcă</button></div>;
  if (result.data === undefined) return <div className="notice" role="status">Se încarcă datele…</div>;
  return children(result.data);
}

function Heading({ title, description, eyebrow }: { title: string; description: string; eyebrow?: string }) {
  return <div className="heading">
    {eyebrow && <div className="eyebrow">{eyebrow}</div>}
    <h1>{title}</h1><p>{description}</p>
  </div>;
}

function Panel({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return <section className="panel"><div className="panel-heading"><h2>{title}</h2>{action}</div>{children}</section>;
}

type Series = { key: string; name: string };
const colors = ['var(--series-primary)', 'var(--series-secondary)', '#bd763b', '#a3619e', '#e06086'];
function Chart({ data, series, currency = true, columns = false }: {
  data: { year: number }[];
  series: Series[];
  currency?: boolean;
  columns?: boolean;
}) {
  const gradient = useId();
  return <div className="chart" role="group" aria-label={series.map(item => item.name).join(', ') + ' în funcție de an'}>
    <ResponsiveContainer width="100%" height="100%">
      <ComposedChart data={data} margin={{ left: 0, right: 16, top: 14, bottom: 4 }} barCategoryGap="28%">
        <defs>{series.map((item, index) => <linearGradient key={item.key} id={gradient + index} x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor={colors[index % colors.length]} stopOpacity={0.36} />
          <stop offset="100%" stopColor={colors[index % colors.length]} stopOpacity={0.025} />
        </linearGradient>)}</defs>
        <CartesianGrid vertical={false} stroke="var(--edge)" strokeDasharray="4 5" />
        <XAxis dataKey="year" tickMargin={10} tickLine={false} axisLine={false} />
        <YAxis width={63} tickFormatter={value => compact.format(value)} tickLine={false} axisLine={false} />
        <Tooltip cursor={columns ? { fill: "var(--surface)", opacity: .65 } : { stroke: "var(--muted)", strokeDasharray: "4 5" }} contentStyle={{ background: "var(--panel)", borderColor: "var(--edge)", borderRadius: 10 }} labelStyle={{ color: "var(--muted)" }} formatter={value => value == null ? 'Indisponibil' : currency ? formatMoney(Number(value)) : formatInt(Number(value))} />
        {series.map((item, index) => columns
          ? <Bar key={item.key} name={item.name} dataKey={item.key} fill={colors[index % colors.length]}
              radius={[5, 5, 0, 0]} maxBarSize={40} />
          : <Area key={item.key} name={item.name} dataKey={item.key} type="monotone"
              stroke={colors[index % colors.length]} fill={`url(#${gradient + index})`} strokeWidth={2.5}
              dot={data.length === 1} activeDot={{ r: 5, stroke: 'var(--panel)', strokeWidth: 2 }} />)}
      </ComposedChart>
    </ResponsiveContainer>
    <div className="legend">{series.map((item, index) => <span key={item.key}>
      <i style={{ background: colors[index % colors.length] }} />{item.name}
    </span>)}</div>
  </div>;
}

function CompanyTable({ items }: { items: CompanyRow[] }) {
  if (!items.length) return <p className="notice">Nu există firme pentru filtrele selectate.</p>;
  return <div className="scroll"><table>
    <thead><tr><th>Firmă / CUI</th><th>Domeniu CAEN</th><th>Localitate</th><th>Cifră de afaceri</th><th>Profit net</th><th>Angajați</th><th>An</th></tr></thead>
    <tbody>{items.map(item => <tr key={item.id}>
      <td><Link to={'/companies/' + item.id}>{item.name}</Link><small>{item.cui}</small></td>
      <td>{item.sector}<small>{item.caen}</small></td><td>{item.city}</td>
      <td>{formatMoney(item.revenue)}</td><td className={item.profit < 0 ? 'negative' : 'positive'}>{formatMoney(item.profit)}</td>
      <td>{formatInt(item.employees)}</td><td>{item.year}</td>
    </tr>)}</tbody>
  </table></div>;
}

function Dashboard({ year }: { year: number }) {
  const [period, setPeriod] = useState<'all' | 'recent'>('all');
  const [metric, setMetric] = useState<'profit' | 'revenue'>('revenue');
  const result = useRequest('dashboard/' + year, signal => services.statistics(year, signal));
  return <>
    <Heading eyebrow="MEDIUL DE AFACERI LOCAL" title="Privire de ansamblu" description={'Indicatori financiari pentru firmele din municipiul și județul Galați · ' + year} />
    <Result result={result}>{data => <>
      <div className="stats">
        {[
          { label: 'Firme analizate', value: formatInt(data.companies), icon: Building2 },
          { label: 'Cifră de afaceri', value: formatMoney(data.revenue), icon: Wallet },
          { label: 'Profit net cumulat', value: formatMoney(data.profit), icon: TrendingUp },
          { label: 'Firme profitabile', value: formatInt(data.profitable), icon: Activity },
          { label: 'Domenii analizate', value: formatInt(data.sectors), icon: Layers3 },
        ].map(({ label, value, icon: Icon }) => <article className="stat" key={label}>
          <div className="stat-icon"><Icon size={19} /></div><p>{label}</p><strong>{value}</strong>
        </article>)}
      </div>
      <div className="dashboard-grid">
        <Panel title="Evoluția financiară" action={<div className="chart-period" role="group" aria-label="Perioada graficului">
          <button type="button" aria-pressed={period === 'recent'} onClick={() => setPeriod('recent')}>Ultimii 2 ani</button>
          <button type="button" aria-pressed={period === 'all'} onClick={() => setPeriod('all')}>Toți anii</button>
        </div>}>
          <div className="chart-summary"><label>Indicator
            <select value={metric} onChange={event => setMetric(event.target.value as typeof metric)}>
              <option value="revenue">Cifră de afaceri</option><option value="profit">Profit net</option>
            </select>
          </label><strong>{formatMoney(data[metric])}</strong></div>
          <Chart data={period === 'all' ? data.history : data.history.slice(-2)} series={[{ key: metric, name: metricLabels[metric] }]} />
        </Panel>
        <Panel title="Performanță anuală">
          <Chart data={data.history} columns series={[{ key: 'revenue', name: 'Cifră de afaceri' }, { key: 'profit', name: 'Profit net' }]} />
        </Panel>
      </div>
      <Panel title="Firme pe domenii" action={<Link to="/domains">Vezi domeniile</Link>}>
        <div className="bars sector-bars">{data.domains.map(domain => <div key={domain.caen} className="bar-row">
          <div><span>{domain.name}</span><strong>{domain.count}</strong></div>
          <progress value={domain.count} max={Math.max(1, ...data.domains.map(item => item.count))} aria-label={domain.name} />
        </div>)}</div>
      </Panel>
      <div className="two-grid">
        <Panel title="Top 5 după profit net" action={<Link to="/rankings">Vezi clasamentele</Link>}><RankingList items={data.topProfit} /></Panel>
        <Panel title="Top 5 după cifra de afaceri"><RankingList items={data.topRevenue} /></Panel>
        <Panel title="Top 5 domenii după profit"><div className="rank-list">{data.domains.slice(0, 5).map(domain =>
          <div key={domain.caen}><span>{domain.name}</span><strong>{formatMoney(domain.profit)}</strong></div>)}</div></Panel>
      </div>
    </>}</Result>
  </>;
}

function RankingList({ items }: { items: { id: number; name: string; value: number }[] }) {
  return <ol className="rank-list">{items.map((item, index) => <li key={item.id}>
    <span className="position">{index + 1}</span><Link to={'/companies/' + item.id}>{item.name}</Link><strong>{formatMoney(item.value)}</strong>
  </li>)}</ol>;
}

type Options = Awaited<ReturnType<typeof services.options>>;
const filterNames = ['search', 'caen', 'city', 'minProfit', 'maxProfit', 'minRevenue', 'maxRevenue', 'sort'] as const;

function Companies({ year, options }: { year: number; options: Options }) {
  const [params, setParams] = useSearchParams();
  const page = Math.max(1, Math.floor(Number(params.get('page')) || 1));
  const query: CompanyQuery = {
    year, page, pageSize: 8, search: params.get('search') || '', caen: params.get('caen') || '',
    city: params.get('city') || '', minProfit: params.get('minProfit') || '', maxProfit: params.get('maxProfit') || '',
    minRevenue: params.get('minRevenue') || '', maxRevenue: params.get('maxRevenue') || '', sort: params.get('sort') || 'profit:desc',
  };
  const result = useRequest(JSON.stringify(query), signal => services.companies(query, signal));
  function update(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    if (key !== 'page') next.delete('page');
    setParams(next, { replace: key !== 'page' });
  }
  return <>
    <Heading title="Firme" description={'Explorează firmele după localitate, activitate și indicatori financiari · ' + year} />
    <Panel title="Caută și filtrează" action={<button onClick={() => {
      const next = new URLSearchParams(params);
      filterNames.forEach(key => next.delete(key));
      next.delete('page');
      setParams(next);
    }}>Resetează</button>}>
      <div className="filters">
        <label>Caută firmă<input type="search" value={query.search} placeholder="Denumire sau CUI" onChange={event => update('search', event.target.value)} /></label>
        <label>Domeniu CAEN<select value={query.caen} onChange={event => update('caen', event.target.value)}>
          <option value="">Toate domeniile</option>{options.domains.map(item => <option key={item.caen} value={item.caen}>{item.caen} · {item.name}</option>)}
        </select></label>
        <label>Localitate<select value={query.city} onChange={event => update('city', event.target.value)}>
          <option value="">Toate localitățile</option>{options.cities.map(city => <option key={city}>{city}</option>)}
        </select></label>
        <label>Sortare<select value={query.sort} onChange={event => update('sort', event.target.value)}>
          {Object.entries({ name: 'Denumire', profit: 'Profit net', revenue: 'Cifră de afaceri', employees: 'Angajați' }).flatMap(([key, label]) =>
            ['desc', 'asc'].map(direction => <option key={key + direction} value={key + ':' + direction}>{label} · {key === 'name' ? (direction === 'asc' ? 'A–Z' : 'Z–A') : (direction === 'asc' ? 'crescător' : 'descrescător')}</option>))}
        </select></label>
        {([['minProfit', 'Profit minim (RON)'], ['maxProfit', 'Profit maxim (RON)'],
          ['minRevenue', 'Cifră de afaceri minimă (RON)'], ['maxRevenue', 'Cifră de afaceri maximă (RON)']] as const).map(([key, label]) =>
          <label key={key}>{label}<input type="number" value={query[key]} placeholder="Orice valoare" onChange={event => update(key, event.target.value)} /></label>)}
      </div>
    </Panel>
    <Result result={result}>{data => {
      const pages = Math.max(1, Math.ceil(data.total / query.pageSize));
      return <Panel title="Rezultate" action={<span className="muted">{data.total === 1 ? '1 firmă' : data.total + ' firme'}</span>}>
        <CompanyTable items={data.items} />
        {(pages > 1 || page > 1) && <div className="pagination">
          <button disabled={page === 1} onClick={() => update('page', String(Math.min(page - 1, pages)))}>Înapoi</button>
          <span>Pagina {page} din {pages}</span>
          <button disabled={page >= pages} onClick={() => update('page', String(page + 1))}>Înainte</button>
        </div>}
      </Panel>;
    }}</Result>
  </>;
}

function CompanyDetails({ year }: { year: number }) {
  const { id = '' } = useParams();
  const result = useRequest(id, signal => services.company(id, signal));
  return <><Link className="back" to="/companies">Toate firmele</Link>
    <Result result={result}>{company => {
      const selected = company.reports.find(report => report.year === year);
      const history = [...company.reports].sort((a, b) => a.year - b.year);
      const chartData = Array.from({ length: history.length ? history.at(-1)!.year - history[0].year + 1 : 0 }, (_, index) => {
        const year = history[0].year + index;
        return history.find(report => report.year === year) || { year, profit: null, revenue: null, employees: null };
      });
      return <>
        <Heading title={company.name} description={company.city + ' · ' + company.sector} />
        <div className="two-grid">
          <Panel title="Informații generale"><dl><dt>CUI</dt><dd>{company.cui}</dd><dt>Sediu</dt><dd>{company.address}</dd><dt>CAEN</dt><dd>{company.caen} · {company.sector}</dd></dl></Panel>
          <Panel title={'Indicatori · ' + year}>{selected ? <dl>
            <dt>Cifră de afaceri</dt><dd>{formatMoney(selected.revenue)}</dd><dt>Profit net</dt><dd>{formatMoney(selected.profit)}</dd>
            <dt>Angajați</dt><dd>{formatInt(selected.employees)}</dd><dt>Rata profitului</dt>
            <dd>{selected.revenue ? formatPct(selected.profit / selected.revenue * 100) : 'Indisponibil'}</dd>
          </dl> : <p className="notice">Nu există raportare pentru {year}.</p>}</Panel>
        </div>
        <div className="two-grid">
          <Panel title="Cifră de afaceri și profit"><Chart data={chartData} series={[{ key: 'revenue', name: 'Cifră de afaceri' }, { key: 'profit', name: 'Profit net' }]} /></Panel>
          <Panel title="Evoluția numărului de angajați"><Chart data={chartData} currency={false} series={[{ key: 'employees', name: 'Angajați' }]} /></Panel>
        </div>
        <Panel title="Istoric financiar"><div className="scroll"><table><thead><tr><th>An</th><th>Cifră de afaceri</th><th>Profit net</th><th>Angajați</th><th>Rata profitului</th></tr></thead>
          <tbody>{[...history].reverse().map(report => <tr key={report.year}><td>{report.year}</td><td>{formatMoney(report.revenue)}</td><td>{formatMoney(report.profit)}</td>
            <td>{formatInt(report.employees)}</td><td>{report.revenue ? formatPct(report.profit / report.revenue * 100) : '—'}</td></tr>)}</tbody></table></div></Panel>
      </>;
    }}</Result>
  </>;
}

function Rankings({ year }: { year: number }) {
  const [metric, setMetric] = useState<Metric>('profit');
  const result = useRequest(year + '/' + metric, signal => services.rankings(year, metric, signal));
  const format = metric === 'employees' ? formatInt : metric === 'margin' || metric === 'growth' ? formatPct : formatMoney;
  return <>
    <Heading title="Top firme" description={'Clasamentele firmelor din Galați · ' + year} />
    <Panel title="Clasament" action={<label className="inline-label">Indicator<select value={metric} onChange={event => setMetric(event.target.value as Metric)}>
      {Object.entries(metricLabels).map(([key, text]) => <option key={key} value={key}>{text}</option>)}
    </select></label>}>
      <Result result={result}>{items => items.length ? <div className="scroll"><table>
        <thead><tr><th>Loc</th><th>Firmă</th><th>Localitate</th><th>Domeniu</th><th>{metricLabels[metric]}</th></tr></thead>
        <tbody>{items.map((item, index) => <tr key={item.id}><td>{index + 1}</td><td><Link to={'/companies/' + item.id}>{item.name}</Link></td>
          <td>{item.city}</td><td>{item.sector}</td><td>{format(item.value)}</td></tr>)}</tbody>
      </table></div> : <p className="notice">Nu există suficiente raportări pentru acest clasament.</p>}</Result>
    </Panel>
  </>;
}

function Domains({ year }: { year: number }) {
  const [code, setCode] = useState('');
  const [order, setOrder] = useState<'profit' | 'revenue'>('profit');
  const result = useRequest(String(year), signal => services.domains(year, signal));
  return <>
    <Heading title="Domenii de activitate" description={'Compară sectoarele economice după codul CAEN · ' + year} />
    <Result result={result}>{items => {
      const selected = items.find(item => item.caen === code) ?? items[0];
      if (!selected) return <p className="notice">Nu există domenii pentru anul selectat.</p>;
      return <>
        <Panel title="Rezultate pe domenii" action={<label className="inline-label">Sortează după<select value={order} onChange={event => setOrder(event.target.value as typeof order)}>
          <option value="profit">Profit net</option><option value="revenue">Cifră de afaceri</option>
        </select></label>}>
          <div className="scroll"><table><thead><tr><th>CAEN</th><th>Domeniu</th><th>Firme</th><th>Profit total</th><th>Cifră de afaceri</th><th>Profit mediu</th></tr></thead>
            <tbody>{[...items].sort((a, b) => b[order] - a[order]).map(item => <tr key={item.caen}><td>{item.caen}</td>
              <td><Link to={'/companies?caen=' + item.caen}>{item.name}</Link></td><td>{item.count}</td>
              <td>{formatMoney(item.profit)}</td><td>{formatMoney(item.revenue)}</td><td>{formatMoney(item.averageProfit)}</td>
            </tr>)}</tbody></table></div>
        </Panel>
        <Panel title="Evoluția domeniului" action={<label className="inline-label">Domeniu<select value={selected.caen} onChange={event => setCode(event.target.value)}>
          {items.map(item => <option key={item.caen} value={item.caen}>{item.name}</option>)}
        </select></label>}><Chart data={selected.history} series={[{ key: 'revenue', name: 'Cifră de afaceri' }, { key: 'profit', name: 'Profit net' }]} /></Panel>
      </>;
    }}</Result>
  </>;
}

function Comparison({ year }: { year: number }) {
  const [picked, setPicked] = useState<string[]>([]);
  const [search, setSearch] = useState('');
  const [metric, setMetric] = useState<'profit' | 'revenue' | 'employees'>('profit');
  const [page, setPage] = useState(1);
  const available = useRequest(year + '/' + search + '/' + page, signal => services.companies({
    year, search, page, pageSize: 10, city: '', caen: '', minProfit: '', maxProfit: '', minRevenue: '', maxRevenue: '', sort: 'name:asc',
  }, signal));
  const result = useRequest(picked.join(','), signal => picked.length > 1 ? services.compare(picked, signal) : Promise.resolve([]));
  return <>
    <Heading title="Comparații" description="Selectează între două și cinci firme și compară indicatorii financiari." />
    <Panel title="Selectează firmele" action={<span className="muted">{picked.length} / 5 selectate</span>}>
      <div className="compare-picker">
        <label>Caută o firmă<input type="search" value={search} onChange={event => { setSearch(event.target.value); setPage(1); }} /></label>
        <Result result={available}>{data => <>
          <div className="choices">{data.items.map(item => <label key={item.id}><input type="checkbox" checked={picked.includes(String(item.id))}
            disabled={picked.length >= 5 && !picked.includes(String(item.id))} onChange={event => {
              const id = String(item.id);
              setPicked(event.target.checked ? [...picked, id] : picked.filter(existing => existing !== id));
            }} />{item.name}</label>)}</div>
          {!data.items.length && <p>Nu există firme pentru această căutare.</p>}
          {data.total > 10 && <div className="pagination"><button disabled={page === 1} onClick={() => setPage(page - 1)}>Înapoi</button>
            <span>Pagina {page} din {Math.ceil(data.total / 10)}</span><button disabled={page * 10 >= data.total} onClick={() => setPage(page + 1)}>Înainte</button></div>}
        </>}</Result>
        {picked.length > 0 && <button onClick={() => setPicked([])}>Golește selecția</button>}
      </div>
    </Panel>
    {picked.length > 1 ? <Result result={result}>{items => {
      if (items.length < 2) return <p className="notice">Sunt necesare cel puțin două firme disponibile.</p>;
      const years = [...new Set(items.flatMap(item => item.reports.map(report => report.year)))].sort((a, b) => a - b);
      const chartData = years.map(year => ({
        year, ...Object.fromEntries(items.map(item => [String(item.id), item.reports.find(report => report.year === year)?.[metric] ?? null])),
      }));
      return <>
        <Panel title={'Comparație financiară · ' + year}><div className="scroll"><table>
          <thead><tr><th>Firmă</th><th>Profit net</th><th>Cifră de afaceri</th><th>Angajați</th><th>Rata profitului</th><th>Selecție</th></tr></thead>
          <tbody>{items.map(item => {
            const report = item.reports.find(report => report.year === year);
            return <tr key={item.id}><td><Link to={'/companies/' + item.id}>{item.name}</Link></td>
              <td>{report ? formatMoney(report.profit) : '—'}</td><td>{report ? formatMoney(report.revenue) : '—'}</td>
              <td>{report ? formatInt(report.employees) : '—'}</td><td>{report?.revenue ? formatPct(report.profit / report.revenue * 100) : '—'}</td>
              <td><button onClick={() => setPicked(picked.filter(id => id !== String(item.id)))} aria-label={'Elimină ' + item.name}>Elimină</button></td></tr>;
          })}</tbody></table></div>
        </Panel>
        <Panel title="Evoluție anuală" action={<label className="inline-label">Indicator<select value={metric} onChange={event => setMetric(event.target.value as typeof metric)}>
          <option value="profit">Profit net</option><option value="revenue">Cifră de afaceri</option><option value="employees">Angajați</option>
        </select></label>}><Chart data={chartData} series={items.map(item => ({ key: String(item.id), name: item.name }))} currency={metric !== 'employees'} /></Panel>
      </>;
    }}</Result> : <p className="notice">Selectează cel puțin două firme pentru a vedea comparația.</p>}
  </>;
}

function Shell({ options }: { options: Options }) {
  const [params, setParams] = useSearchParams();
  const [mobile, setMobile] = useState(false);
  const [dark, setDark] = useState(() => {
    const saved = localStorage.getItem('galabizz-theme');
    return saved ? saved === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  });

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  }, [dark]);
  const requestedYear = Number(params.get('year'));
  const [preferredYear, setPreferredYear] = useState(options.years[0]);
  const year = options.years.includes(requestedYear) ? requestedYear : preferredYear;

  return <div className="shell" data-theme={dark ? "dark" : "light"}>
    {mobile && <button className="scrim" onClick={() => setMobile(false)} aria-label="Închide meniul" />}
    <aside className={mobile ? 'sidebar open' : 'sidebar'}>
      <Link to="/" className="brand" onClick={() => setMobile(false)}><span><ChartNoAxesCombined size={22} /></span>GalaBizz</Link>
      <nav aria-label="Navigare principală">{nav.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end={to === '/'} onClick={() => setMobile(false)}><Icon size={19} />{label}</NavLink>)}</nav>
      <div className="side-footer"><span>Galați, România</span><small>Platformă de analiză financiară</small></div>
    </aside>
    <div className="workspace">
      <header className="topbar">
        <button className="mobile-toggle" onClick={() => setMobile(!mobile)} aria-label={mobile ? 'Închide meniul' : 'Deschide meniul'} aria-expanded={mobile}>{mobile ? <X size={21} /> : <Menu size={21} />}</button>
        <Link className="search-link" aria-label="Caută o firmă" to="/companies"><Search size={18} /><span>Caută o firmă</span></Link>
        {useMocks && <span className="demo">Date demonstrative</span>}
        <button type="button" className="theme-toggle" aria-label="Temă întunecată" aria-pressed={dark}
          title={dark ? 'Activează tema luminoasă' : 'Activează tema întunecată'}
          onClick={() => {
            localStorage.setItem('galabizz-theme', dark ? 'light' : 'dark');
            setDark(!dark);
          }}>{dark ? <Sun size={18} /> : <Moon size={18} />}</button>
        <label className="year"><span>An financiar</span><select aria-label="An financiar" value={year} onChange={event => {
          const value = Number(event.target.value);
          setPreferredYear(value);
          const next = new URLSearchParams(params);
          next.set('year', String(value));
          next.delete('page');
          setParams(next);
        }}>{options.years.map(item => <option key={item}>{item}</option>)}</select></label>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Dashboard year={year} />} />
          <Route path="/companies" element={<Companies year={year} options={options} />} />
          <Route path="/companies/:id" element={<CompanyDetails year={year} />} />
          <Route path="/rankings" element={<Rankings year={year} />} />
          <Route path="/domains" element={<Domains year={year} />} />
          <Route path="/comparison" element={<Comparison key={year} year={year} />} />
          <Route path="/about" element={<><Heading title="Despre GalaBizz" description="Platformă pentru analiza mediului de afaceri din Galați." /><Panel title="Ce poți explora"><p className="about">Consultă indicatorii firmelor, urmărește evoluția financiară și compară rezultatele între companii și domenii.</p>
            {useMocks && <p className="about">Denumirile, codurile de identificare și valorile financiare afișate sunt fictive.</p>}</Panel></>} />
          <Route path="*" element={<><Heading title="Pagina nu există" description="Verifică adresa sau revino la Dashboard." /><Link to="/">Deschide Dashboard</Link></>} />
        </Routes>
      </main>
    </div>
  </div>;
}

export function App() {
  const options = useRequest('options', services.options);
  return <Result result={options}>{data => data.years.length
    ? <Shell options={data} /> : <p className="notice">Nu sunt disponibili ani de raportare.</p>}</Result>;
}
