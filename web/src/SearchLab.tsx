import { type FormEvent, useEffect, useRef, useState } from 'react';
import { type Hit, labels, type Method, type Methods, search, type SearchResponse } from './api';
import Icon from './Icon';

const examples = [
  { label: 'हिन्दी', query: 'Tara: मेरा रिफंड कब आएगा?' },
  { label: 'Romanised', query: 'Tara: mera refund kab aayega?' },
  { label: 'Hinglish', query: 'Tara: approved refund kitne working days mein aayega?' },
  { label: 'Spelling noise', query: 'Tara: refund kb milega?' },
  { label: 'A harder question', query: 'Neer: dispatch ke baad shipping address change hoga?' },
];
const startingQuestions = [
  { topic: 'Returns & refunds', title: 'When will my refund arrive?', query: examples[1].query, sample: 'mera refund kab aayega?' },
  { topic: 'Account access', title: 'Find the way back in.', query: 'Tara: password bhool gaya reset link kaise milega?', sample: 'password reset kaise karu?' },
  { topic: 'Delivery updates', title: 'Plans changed. What now?', query: examples[4].query, sample: 'dispatch ke baad address change?' },
];

function ResultList({ result, selected, onSelect }: {
  result: SearchResponse; selected: string; onSelect: (hit: Hit) => void;
}) {
  return <div className="result-list" data-testid="result-list">{result.hits.map(hit =>
    <button key={hit.id} onClick={() => onSelect(hit)}
      className={`result-row ${selected === hit.id ? 'selected' : ''}`} aria-pressed={selected === hit.id}>
      <span className="rank">{String(hit.rank).padStart(2, '0')}</span>
      <span className="result-text"><span className="domain">{hit.domain}</span>
        <strong>{hit.title}</strong><span className="excerpt">{hit.body}</span></span>
      <span className="row-arrow"><Icon name="arrow" size={17} /></span>
    </button>)}</div>;
}

export default function SearchLab({ methods }: { methods: Methods | null }) {
  const [query, setQuery] = useState('');
  const [method, setMethod] = useState<Method>('nandi');
  const [compare, setCompare] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [resultQuery, setResultQuery] = useState('');
  const [comparison, setComparison] = useState<SearchResponse | null>(null);
  const [selected, setSelected] = useState<Hit | null>(null);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (methods && !methods.available.includes(method) && methods.available[0]) {
      setMethod(methods.available.includes('nandi') ? 'nandi' : methods.available[0]);
    }
  }, [methods, method]);

  function useExample(text: string) {
    setQuery(text);
    input.current?.focus();
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!query.trim() || pending) return;
    setPending(true); setError(''); setResult(null); setComparison(null); setSelected(null);
    try {
      const value = await search(query, method);
      setResult(value); setResultQuery(query); setSelected(value.hits[0] ?? null);
      if (compare && method !== 'bm25') {
        const baseline = await search(query, 'bm25', value.corpus_version);
        if (baseline.corpus_version !== value.corpus_version) {
          throw new Error('Comparison corpus mismatch. Retry after index activation.');
        }
        setComparison(baseline);
      }
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Search failed. Try again.');
    } finally { setPending(false); }
  }

  return <>
    <section className="lab-intro">
      <div className="intro-copy"><div className="intro-label"><span className="short-line" /> Search across scripts</div>
        <h1>Your words.<br />The right passage.</h1>
        <p>Hindi, English, or a little of both.<br className="desktop-break" /> Find the source, however you write it.</p>
      </div>
      <div className="script-art" aria-hidden="true">
        <span className="art-top-note">One meaning, many forms</span>
        <span className="script-native" lang="hi">हिन्दी</span>
        <span className="art-link"><Icon name="arrow" size={29} /></span>
        <span className="script-latin">hindi</span>
        <span className="art-caption">A bridge across writing systems.</span>
      </div>
    </section>

    <section className="search-card" aria-label="Search workbench" aria-busy={pending}>
      <div className="search-card-top"><span><Icon name="search" size={17} /> Passage search</span>
        <span className="collection-label"><Icon name="document" size={14} /> Demo collection</span></div>
      <form onSubmit={submit}>
        <label className="field-label" htmlFor="query">What are you looking for?</label>
        <div className="query-row"><span className="search-symbol"><Icon name="search" size={24} /></span>
          <input ref={input} id="query" aria-label="Search query" value={query} maxLength={1000}
            onChange={event => setQuery(event.target.value)} placeholder="Tara: mera refund kab aayega?"
            autoComplete="off" disabled={pending} />
          {query ? <button className="clear-query" type="button" aria-label="Clear query" disabled={pending}
            onClick={() => useExample('')}><Icon name="close" size={18} /></button> : null}
          <button className="primary-button" type="submit"
            disabled={pending || !methods?.available.length || !query.trim()}>
            {pending ? <><span className="spinner" />Searching…</> : <>Search passages<Icon name="arrow" size={18} /></>}
          </button>
        </div>
        <div className="search-options">
          <label className="method-control">Retrieval method <select aria-label="Retrieval method" value={method}
            onChange={event => setMethod(event.target.value as Method)} disabled={pending}>
            {(['nandi', 'e5', 'hybrid', 'normalized', 'bm25'] as Method[]).map(value => <option key={value}
              value={value} disabled={!methods?.available.includes(value)}>
              {value === 'nandi' && methods?.active_indexes.nandi ? `Nandi · ${methods.active_indexes.nandi.dimension} dimensions` : labels[value]}
              {methods && !methods.available.includes(value) ? ' (unavailable)' : ''}
            </option>)}
          </select></label>
          <label className="checkbox-label"><input type="checkbox" checked={compare} disabled={pending || method === 'bm25'}
            onChange={event => setCompare(event.target.checked)} />Compare with BM25</label>
        </div>
      </form>
      <div className="examples"><span>Try a different script</span><div className="example-buttons">
        {examples.map(example => <button key={example.label} type="button" disabled={pending}
          aria-pressed={query === example.query} onClick={() => useExample(example.query)}>
          {example.label}<Icon name="arrow" size={12} />
        </button>)}
      </div></div>
    </section>

    {error ? <div className="alert" role="alert"><strong>Search needs your attention.</strong>
      <span>{error} Check service readiness, then retry.</span></div> : null}
    {pending ? <div className="search-status" role="status"><span className="spinner" />
      <div><strong>Finding the right passages</strong><span>Reading your query and ranking sources. A model switch can take longer.</span></div>
    </div> : null}

    {result ? <section className="results-section" aria-live="polite">
      <div className="section-heading"><div><h2>Source passages</h2>
        <p className="submitted-query">Results for <q>{resultQuery}</q></p></div>
        <div className="result-tags"><span className="outline-tag">{labels[result.method]}</span>
          <span className="time-pill"><Icon name="check" size={14} />{result.elapsed_ms.toFixed(0)} ms</span></div>
      </div>
      {result.hits.length ? <div className="results-grid">
        <div className="ranked-sources"><div className="list-caption"><span>{result.hits.length} ranked passages</span><span>Select to inspect</span></div>
          <ResultList result={result} selected={selected?.id ?? ''} onSelect={setSelected} /></div>
        <article className="source-panel" data-testid="source-panel">
          <div className="source-panel-heading"><span className="domain"><Icon name="document" size={15} /> Source passage</span>
            <span className="source-rank">Rank {selected?.rank}</span></div>
          <h3>{selected?.title}</h3><p className="source-body">{selected?.body}</p>
          <div className="source-note">{selected?.source_label}</div>
          <details className="source-details"><summary>Run details<Icon name="chevron" size={16} /></summary>
            <dl className="source-metadata"><div><dt>Model</dt><dd>{result.model_version}</dd></div>
              <div><dt>Corpus</dt><dd>{result.corpus_version.slice(0, 16)}</dd></div>
              <div><dt>Request</dt><dd>{result.request_id.slice(0, 12)}</dd></div></dl>
            <p className="muted small">Ranks reflect retrieval similarity, not confidence probabilities. The displayed time includes the API search path.</p>
          </details>
        </article>
      </div> : <p className="empty-message">No passages were returned. Try a specific policy question.</p>}
      {comparison ? <div className="comparison"><div className="comparison-heading"><Icon name="chart" size={20} />
        <div><h3>BM25 comparison</h3><p>Same query. Same corpus. Compare the result order, rather than raw scores.</p></div></div>
        <div className="comparison-grid">{[result, comparison].map(value => <div className="comparison-column" key={value.method}>
          <h4>{labels[value.method]}</h4><ol>{value.hits.map(hit => <li key={hit.id}><span>{hit.rank}</span>{hit.title}</li>)}</ol>
        </div>)}</div>
      </div> : null}
    </section> : !pending ? <section className="empty-workbench">
      <div className="empty-heading"><h2>A few good places to start.</h2><p>Explore 160 fictional support policies, in your own words.</p></div>
      <div className="starting-questions">{startingQuestions.map(question => <button key={question.topic}
        onClick={() => useExample(question.query)} className="starting-question">
        <span className="domain">{question.topic}</span><strong>{question.title}</strong>
        <span className="question-sample">{question.sample}<Icon name="arrow" size={16} /></span>
      </button>)}</div>
    </section> : null}

    <div className="research-note"><span className="note-icon" aria-hidden="true">i</span>
      <p><strong>Useful sources. Visible limits.</strong> This demo uses fictional, agent-authored policies; human review is pending.
        Open Evaluation for measured results and the external Hindi study.</p></div>
  </>;
}
