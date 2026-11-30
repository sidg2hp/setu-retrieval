import { type FormEvent, useEffect, useState } from 'react';
import { type Hit, labels, type Method, type Methods, search, type SearchResponse } from './api';

const examples = [
  { label: 'हिन्दी', query: 'Tara: मेरा रिफंड कब आएगा?' },
  { label: 'Romanised', query: 'Tara: mera refund kab aayega?' },
  { label: 'Hinglish', query: 'Tara: approved refund kitne working days mein aayega?' },
  { label: 'Spelling noise', query: 'Tara: refund kb milega?' },
  { label: 'A harder question', query: 'Neer: dispatch ke baad shipping address change hoga?' },
];

function ResultList({ result, selected, onSelect }: { result: SearchResponse; selected: string;
  onSelect: (hit: Hit) => void }) {
  return <div className="result-list" data-testid="result-list">{result.hits.map(hit =>
    <button key={hit.id} onClick={() => onSelect(hit)} className={`result-row ${selected === hit.id ? 'selected' : ''}`}
      aria-pressed={selected === hit.id}>
      <span className="rank">{String(hit.rank).padStart(2, '0')}</span>
      <span className="result-text"><span className="domain">{hit.domain}</span><strong>{hit.title}</strong>
        <span className="excerpt">{hit.body}</span></span><span className="row-arrow" aria-hidden="true">↗</span>
    </button>)}</div>;
}

export default function SearchLab({ methods }: { methods: Methods | null }) {
  const [query, setQuery] = useState('');
  const [method, setMethod] = useState<Method>('nandi');
  const [compare, setCompare] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [comparison, setComparison] = useState<SearchResponse | null>(null);
  const [selected, setSelected] = useState<Hit | null>(null);
  useEffect(() => {
    if (methods && !methods.available.includes(method) && methods.available[0]) {
      setMethod(methods.available.includes('nandi') ? 'nandi' : methods.available[0]);
    }
  }, [methods, method]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!query.trim() || pending) return;
    setPending(true); setError(''); setResult(null); setComparison(null); setSelected(null);
    try {
      const value = await search(query, method);
      setResult(value); setSelected(value.hits[0] ?? null);
      if (compare && method !== 'bm25') {
        // Backend has one inference slot; comparisons intentionally run sequentially.
        const baseline = await search(query, 'bm25', value.corpus_version);
        if (baseline.corpus_version !== value.corpus_version) throw new Error('Comparison corpus mismatch. Retry after index activation.');
        setComparison(baseline);
      }
    } catch (failure) { setError(failure instanceof Error ? failure.message : 'Search failed. Try again.'); }
    finally { setPending(false); }
  }

  return <>
    <section className="lab-intro"><div><div className="intro-label"><span className="short-line" /> Search across scripts</div>
      <h1>Your words.<br />The right passage.</h1>
      <p>Hindi, English, or a little of both.<br className="desktop-break" /> Find the source, however you write it.</p></div>
      <div className="script-art" aria-hidden="true"><span className="script-native">क</span><span className="art-link">↔</span><span className="script-latin">ka</span>
        <span className="art-caption">Different scripts. Connected meaning.</span></div>
    </section>
    <section className="search-card" aria-label="Search workbench">
      <form onSubmit={submit}>
        <label className="field-label" htmlFor="query">What are you looking for?</label>
        <div className="query-row"><span className="search-symbol" aria-hidden="true">⌕</span>
          <input id="query" aria-label="Search query" value={query} maxLength={1000}
            onChange={event => setQuery(event.target.value)} placeholder="Tara: mera refund kab aayega?" autoComplete="off" />
          <button className="primary-button" type="submit" disabled={pending || !methods || !methods.available.length}>
            {pending ? 'Searching…' : 'Search passages'}<span aria-hidden="true">↗</span></button></div>
        <div className="search-options"><label>Retrieval method <select aria-label="Retrieval method" value={method}
          onChange={event => setMethod(event.target.value as Method)} disabled={pending}>
          {(['nandi', 'e5', 'hybrid', 'normalized', 'bm25'] as Method[]).map(value => <option key={value}
            value={value} disabled={!methods?.available.includes(value)}>{labels[value]}{methods && !methods.available.includes(value) ? ' (unavailable)' : ''}</option>)}
        </select></label><label className="checkbox-label"><input type="checkbox" checked={compare} disabled={pending || method === 'bm25'}
          onChange={event => setCompare(event.target.checked)} />Compare with BM25</label></div>
      </form>
      <div className="examples"><span>Try a different script</span>{examples.map(example => <button key={example.label}
        type="button" disabled={pending} onClick={() => setQuery(example.query)}>{example.label}</button>)}</div>
    </section>
    {error ? <div className="alert" role="alert">{error} Check service readiness, then retry.</div> : null}
    {pending ? <p className="search-status" role="status">Reading your query and ranking source passages. A model switch can take longer.</p> : null}
    {result ? <section className="results-section" aria-live="polite">
      <div className="section-heading"><div><h2>Source passages</h2><p>{result.hits.length} results · {labels[result.method]} · {result.elapsed_ms.toFixed(0)} ms end to end</p></div>
        <span className="outline-tag">Live query</span></div>
      {result.hits.length ? <div className="results-grid"><ResultList result={result} selected={selected?.id ?? ''} onSelect={setSelected} />
        <article className="source-panel" data-testid="source-panel"><span className="domain">Selected source</span>
          <h3>{selected?.title}</h3><p className="source-body">{selected?.body}</p><div className="source-note">{selected?.source_label}</div>
          <dl className="source-metadata"><div><dt>Model</dt><dd>{result.model_version}</dd></div>
            <div><dt>Corpus</dt><dd>{result.corpus_version.slice(0, 16)}</dd></div>
            <div><dt>Request</dt><dd>{result.request_id.slice(0, 12)}</dd></div></dl>
          <p className="muted small">Rank reflects retrieval similarity. It is not a confidence probability.</p>
        </article></div> : <p>No passages were returned. Try a specific policy question.</p>}
      {comparison ? <div className="comparison"><h3>BM25 comparison</h3><p className="muted">Lexical matching on the same corpus. Compare result order, not raw scores.</p>
        <ol>{comparison.hits.map(hit => <li key={hit.id}>{hit.title}</li>)}</ol></div> : null}
    </section> : <section className="empty-workbench"><div className="empty-icon" aria-hidden="true">⌕</div>
      <h2>Start with a question.</h2><p>Search 160 fictional support policies. Every result opens its original passage.</p>
      <div className="capability-strip"><span>Native Hindi</span><span>Romanised Hindi</span><span>Code mixing</span><span>Spelling variation</span></div>
    </section>}
    <div className="research-note"><span className="note-icon" aria-hidden="true">i</span><p><strong>A working system, with visible limits.</strong> The demo corpus is synthetic and human review is pending. Open Evaluation for measured results and the external Hindi study.</p></div>
  </>;
}
