import { lazy, Suspense, useEffect, useState } from 'react';
import { type Methods, request } from './api';
import SearchLab from './SearchLab';

const Evaluation = lazy(() => import('./Evaluation'));
const Methodology = lazy(() => import('./Methodology'));
type View = 'Search Lab' | 'Evaluation' | 'Methodology';

export function Bridge({ small = false }: { small?: boolean }) {
  return <svg width={small ? 24 : 38} height={small ? 24 : 38} viewBox="0 0 40 40" fill="none" aria-hidden="true">
    <path d="M6 28V13h7v15M27 28V13h7v15M13 21c4-9 10-9 14 0M4 29h32" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" />
  </svg>;
}

export default function App() {
  const [view, setView] = useState<View>('Search Lab');
  const [methods, setMethods] = useState<Methods | null>(null);
  const [failure, setFailure] = useState('');
  useEffect(() => {
    let active = true;
    request<Methods>('/api/v1/methods').then(value => { if (active) setMethods(value); })
      .catch(error => { if (active) setFailure(String(error.message)); });
    return () => { active = false; };
  }, []);
  return <div className="app-shell">
    <a className="skip-link" href="#main">Skip to content</a>
    <aside className="sidebar">
      <button className="brand" onClick={() => setView('Search Lab')} aria-label="Setu home">
        <span className="brand-icon"><Bridge /></span><span>setu<span className="brand-hindi" lang="hi">सेतु</span></span>
      </button>
      <p className="sidebar-caption">A bridge between<br />words and meaning.</p>
      <nav aria-label="Main navigation">
        {(['Search Lab', 'Evaluation', 'Methodology'] as View[]).map((name, i) =>
          <button key={name} className={`nav-item ${view === name ? 'active' : ''}`}
            aria-current={view === name ? 'page' : undefined} onClick={() => setView(name)}>
            <span aria-hidden="true">{['⌕', '▥', '≡'][i]}</span>{name}
            {view === name ? <span className="nav-dot" /> : null}
          </button>)}
      </nav>
      <div className="sidebar-foot"><span className="status-dot" />
        {methods ? (methods.processing_mode === 'local' ? 'Local processing' : 'Hosted processing') : 'Connecting to service'}
        <p>Open models. Visible evidence.<br />Built for Hindi & English.</p>
      </div>
    </aside>
    <div className="workspace">
      <header className="topbar"><span>Research workbench <span className="slash">/</span> {view}</span>
        <span className="version-label">Setu v0.1 <span className="tiny-dot" /></span>
      </header>
      <main id="main" tabIndex={-1}>
        {failure ? <div role="alert" className="alert">{failure} Start the local API and reload this page.</div> : null}
        <Suspense fallback={<p className="muted" role="status">Opening workbench…</p>}>
          {view === 'Search Lab' ? <SearchLab methods={methods} /> :
            view === 'Evaluation' ? <Evaluation /> : <Methodology />}
        </Suspense>
      </main>
      <footer className="workspace-footer"><span>Same meaning. Different scripts.</span>
        <span>Experimental research software <span aria-hidden="true">↗</span></span></footer>
    </div>
  </div>;
}
