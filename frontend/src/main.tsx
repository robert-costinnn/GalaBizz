import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { App } from './App';
import { useMocks } from './api';
import './style.css';

const root = createRoot(document.getElementById('root')!);

async function start() {
  if (useMocks) {
    const { worker } = await import('./mocks');
    await worker.start({ onUnhandledRequest: 'bypass', serviceWorker: { url: import.meta.env.BASE_URL + 'mockServiceWorker.js' } });
  }
  root.render(<BrowserRouter><App /></BrowserRouter>);
}

start().catch(error => {
  console.error(error);
  root.render(<main role="alert">Modul demonstrativ nu a putut porni. Verifică dacă browserul permite service workers și reîncarcă pagina.</main>);
});
