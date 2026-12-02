import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { type Methods, request } from './api';
import Icon from './Icon';
import SearchLab from './SearchLab';

const Evaluation = lazy(() => import('./Evaluation'));
const Methodology = lazy(() => import('./Methodology'));
const FailureExplorer = lazy(() => import('./FailureExplorer'));
type View = 'Search Lab' | 'Evaluation' | 'Failure Explorer' | 'Methodology';
const navigation = [
  { name: 'Search Lab' as const, icon: 'search' as const, detail: 'Find a source passage' },
  { name: 'Evaluation' as const, icon: 'chart' as const, detail: 'Explore the evidence' },
  { name: 'Failure Explorer' as const, icon: 'document' as const, detail: 'Inspect the outcomes' },
  { name: 'Methodology' as const, icon: 'book' as const, detail: 'Understand the study' },
];

export function Bridge() {
  return <svg width="35" height="35" viewBox="0 0 40 40" fill="none" aria-hidden="true">
    <path d="M6 28V13h7v15M27 28V13h7v15M13 21c4-9 10-9 14 0M4 29h32"
      stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" />
  </svg>;
}

export default function App() {
  const [view, setView] = useState<View>('Search Lab');
  const [methods, setMethods] = useState<Methods | null>(null);
  const [failure, setFailure] = useState('');
  const main = useRef<HTMLElement>(null);

  useEffect(() => {
    let active = true;
    request<Methods>('/api/v1/methods').then(value => { if (active) setMethods(value); })
      .catch(error => { if (active) setFailure(String(error.message)); });
    return () => { active = false; };
  }, []);

  function navigate(next: View) {
    setView(next);
    window.scrollTo({ top: 0, behavior: 'instant' });
    main.current?.focus({ preventScroll: true });
  }

  const ready = Boolean(methods?.available.length);
  const status = ready ? 'ready' : failure || methods ? 'offline' : 'pending';
  const processing = methods?.processing_mode === 'local' ? 'Local processing' : 'Hosted processing';

  return <div className="app-shell">
    <a className="skip-link" href="#main">Skip to content</a>
    <aside className="sidebar">
      <button className="brand" onClick={() => navigate('Search Lab')} aria-label="Setu home">
        <span className="brand-icon"><Bridge /></span>
        <span className="brand-word">setu<span className="brand-hindi" lang="hi">सेतु</span></span>
      </button>
      <p className="sidebar-caption">A bridge between<br />words and meaning.</p>
      <nav aria-label="Main navigation">
        {navigation.map(item => <button key={item.name}
          className={`nav-item ${view === item.name ? 'active' : ''}`}
          aria-label={item.name} aria-current={view === item.name ? 'page' : undefined} onClick={() => navigate(item.name)}>
          <Icon name={item.icon} size={21} /><span className="nav-copy"><strong>{item.name}</strong>
            <span>{item.detail}</span></span><span className="nav-dot" />
        </button>)}
      </nav>
      <div className="sidebar-foot">
        <div className="runtime-status"><span className={`status-dot ${status}`} />
          {ready ? processing : failure ? 'Service unavailable' : methods ? 'Search index unavailable' : 'Connecting to service'}</div>
        <p>Open models.<br />Inspectable evidence.</p>
        <span className="sidebar-languages">हिन्दी <span aria-hidden="true">/</span> English</span>
      </div>
    </aside>

    <div className="workspace">
      <header className="topbar"><div className="breadcrumb"><span>Research workbench</span>
        <span className="slash" aria-hidden="true">/</span><strong>{view}</strong></div>
        <a className="source-link" aria-label="View source on GitHub" href="https://github.com/sidg2hp/setu-retrieval" target="_blank" rel="noreferrer">
          <Icon name="code" size={17} /><span>View source</span><span aria-hidden="true">↗</span></a>
      </header>

      <main id="main" ref={main} tabIndex={-1}>
        {methods?.processing_mode === 'hosted_lexical' ? <div className="hosting-scope" role="note"><strong>Free research demo · live BM25 search</strong><p>Search the 160 fictional Hindi/English passages with the lexical baseline. Dense model inference and PostgreSQL are not running here; unavailable methods are disabled. Evaluation and Failure Explorer display the original recorded experiments.</p></div> : null}
        {failure ? <div role="alert" className="alert">{failure} Start the local API and reload this page.</div> : null}
        {methods && !ready ? <div role="alert" className="alert"><strong>No search index is active.</strong>
          <span>Seed the collection or activate an index on the service, then reload this page to enable search.</span></div> : null}
        <div hidden={view !== 'Search Lab'}><SearchLab methods={methods} /></div>
        <Suspense fallback={<p className="view-loading" role="status">Opening workbench…</p>}>
          {view === 'Evaluation' ? <Evaluation /> : view === 'Methodology' ? <Methodology /> : view === 'Failure Explorer' ? <FailureExplorer /> : null}
        </Suspense>
      </main>
      <footer className="workspace-footer"><span>Same meaning. Different scripts.</span>
        <span>Research software <span className="footer-separator" aria-hidden="true">/</span> Built for Hindi & English</span></footer>
    </div>
  </div>;
}
