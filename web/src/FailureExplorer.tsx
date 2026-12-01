import { useEffect, useState } from 'react';
import { labels, request, type Interval } from './api';

type Passage = { id: string; title: string; body: string; domain: string };
type Query = { id: string; intent: string; text: string; variant: string; split: string; relevant_ids: string[] };
type Row = { query_id: string; method: string; 'recall@5'?: number; ranking: { id: string; score: number }[] };
type Summary = { 'recall@5': number; queries: number; interval: Interval };
type Study = { selection: { selected: string }; queries: Query[]; documents: Passage[]; rows: Row[];
  development: { summary: Record<string, Summary> }; test: { summary: Record<string, Summary> };
  limitations: string[]; queries_sha256: string };
type Efficiency = { results: { dimension: number; raw_vector_bytes: number; table_bytes: number;
  primary_index_bytes: number; total_relation_bytes: number; sql_p50_ms: number; sql_p95_ms: number; samples: number }[];
  timing_scope: string; storage_scope: string; limitations: string[] };

const pct = (value: number) => `${(value * 100).toFixed(1)}%`;
const methodLabel = (method: string) => ({ 'nandi-repair': 'Nandi · spelling repair',
  'nandi-fusion': 'Nandi · original + repair RRF' }[method] ?? labels[method] ?? method);

export default function FailureExplorer() {
  const [study, setStudy] = useState<Study | null>(null);
  const [efficiency, setEfficiency] = useState<Efficiency | null>(null);
  const [error, setError] = useState('');
  const [efficiencyError, setEfficiencyError] = useState('');
  const [split, setSplit] = useState('test');
  const [method, setMethod] = useState('nandi-128');
  const [outcome, setOutcome] = useState('regressed');
  const [queryId, setQueryId] = useState('');

  useEffect(() => {
    let active = true;
    request<Study>('/api/v1/studies/challenge').then(value => { if (active) setStudy(value); })
      .catch(failure => { if (active) setError(failure.message); });
    request<Efficiency>('/api/v1/studies/efficiency').then(value => { if (active) setEfficiency(value); })
      .catch(failure => { if (active) setEfficiencyError(failure.message); });
    return () => { active = false; };
  }, []);

  const documents = new Map(study?.documents.map(doc => [doc.id, doc]));
  const rows = new Map(study?.rows.map(row => [`${row.query_id}/${row.method}`, row]));
  const getRow = (query: Query, name: string) => rows.get(`${query.id}/${name}`);
  const filtered = study?.queries.filter(query => {
    if (query.split !== split) return false;
    if (split === 'diagnostic' || outcome === 'all') return true;
    const baseline = getRow(query, 'nandi-768')?.['recall@5'];
    const candidate = getRow(query, method)?.['recall@5'];
    if (baseline === undefined || candidate === undefined) return false;
    return outcome === 'regressed' ? candidate < baseline : candidate < 1;
  }) ?? [];
  const selected = filtered.find(q => q.id === queryId) ?? filtered[0];
  const baseline = selected ? getRow(selected, 'nandi-768') : undefined;
  const candidate = selected ? getRow(selected, method) : undefined;
  const summary = split === 'diagnostic' ? null : study?.[split === 'dev' ? 'development' : 'test'].summary;

  function ranking(row: Row | undefined, title: string, testId: string) {
    if (!row || !selected) return null;
    return <section className="inspection-ranking" data-testid={testId}>
      <div className="inspection-ranking-title"><h3>{title}</h3><span className="outline-tag">
        {row['recall@5'] === undefined ? 'Not scored' : `Recall@5 ${pct(row['recall@5'])}`}</span></div>
      <ol>{row.ranking.slice(0, 5).map((hit, index) => {
        const doc = documents.get(hit.id);
        const relevant = selected.relevant_ids.includes(hit.id);
        return <li key={hit.id}><span className="inspection-rank">{index + 1}</span><div>
          <span className={`judgment ${relevant ? 'relevant' : ''}`}>
            {relevant ? '✓ Labelled relevant' : 'Not labelled relevant'}</span>
          <details><summary>{doc?.title ?? hit.id}</summary><p>{doc?.body}</p>
            <span className="muted small">{hit.id} · score {hit.score.toFixed(4)}</span></details>
        </div></li>;
      })}</ol>
    </section>;
  }

  return <section className="document-view explorer">
    <header className="document-intro"><div className="intro-label"><span className="short-line" /> Diagnostic study</div>
      <h1>Understand the misses.</h1><p className="lead">Inspect the query, the expected sources, and what actually ranked.<br />Every outcome stays visible, including the ones that did not improve.</p></header>
    <div className="research-warning"><strong>AI-authored diagnostic; human review pending.</strong>
      <span>80 casual-style questions across 20 known fictional policy intents. Six no-answer cases are separate.
        This is a protocol demonstration, not independently collected natural Hinglish evidence.</span></div>
    {error ? <div className="alert" role="alert">{error}</div> : !study ? <p role="status">Loading completed diagnostic results…</p> : <>
      <section className="evidence-panel intervention-panel"><div className="panel-heading"><div>
        <h2>Did the intervention help?</h2><p>Development selected <strong>{methodLabel(study.selection.selected)}</strong>.
          Conservative spelling repair and original/repair fusion were predeclared alternatives. Simpler methods win ties.</p></div></div>
        <div className="table-scroll" tabIndex={0} role="region" aria-label="Intervention results; scroll horizontally">
          <table><caption className="sr-only">Development and test intervention Recall at five</caption>
            <thead><tr><th scope="col">Configuration</th><th scope="col">Development</th><th scope="col">Test</th></tr></thead>
            <tbody>{['nandi-128', 'nandi-repair', 'nandi-fusion'].map(name => <tr key={name}>
              <th scope="row">{methodLabel(name)} {study.selection.selected === name ? <span className="selected-method">Selected on dev</span> : null}</th>
              <td>{pct(study.development.summary[name]['recall@5'])}</td>
              <td>{pct(study.test.summary[name]['recall@5'])}</td>
            </tr>)}</tbody></table>
        </div><p className="table-footnote">40 questions and 10 intent groups per split. Test results do not choose the intervention.
          The live search method is unchanged. See individual outcomes below.</p>
      </section>

      <section className="inspector-controls" aria-label="Inspection filters">
        <label>Study split<select aria-label="Study split" value={split} onChange={e => setSplit(e.target.value)}>
          <option value="test">Test · 40 questions</option><option value="dev">Development · 40 questions</option>
          <option value="diagnostic">No-answer diagnostics · 6 questions</option></select></label>
        <label>Compared method<select aria-label="Compared method" value={method} onChange={e => setMethod(e.target.value)}>
          {Object.keys(study.test.summary).map(name => <option key={name} value={name}>{methodLabel(name)}</option>)}</select></label>
        <label>Outcome filter<select aria-label="Outcome filter" value={outcome} disabled={split === 'diagnostic'} onChange={e => setOutcome(e.target.value)}>
          <option value="regressed">Lower recall than Nandi 768d</option><option value="misses">Incomplete Recall@5</option>
          <option value="all">All outcomes</option></select></label>
      </section>
      {summary ? <p className="inspection-context">{methodLabel(method)}: {pct(summary[method]['recall@5'])} Recall@5 on this split.
        {' '}95% intent-group bootstrap interval {pct(summary[method].interval.low)}–{pct(summary[method].interval.high)}.
        {' '}Showing {filtered.length} matching questions.</p> : <p className="inspection-context">These queries have no labelled source in the collection.
          Retrieval still returns neighbours. Similarity is not confidence; no abstention policy is implemented.</p>}

      {selected ? <>
        <label className="query-picker">Query to inspect<select aria-label="Query to inspect" value={selected.id} onChange={e => setQueryId(e.target.value)}>
          {filtered.map(query => <option key={query.id} value={query.id}>{query.text}</option>)}</select></label>
        <div className="inspected-query"><span className="domain">{selected.variant} / {selected.intent.replaceAll('_', ' ')}</span>
          <h2>{selected.text}</h2><p>{selected.id}</p></div>
        <section className="expected-passages" data-testid="expected-passages"><h3>Expected source passages</h3>
          {selected.relevant_ids.length ? selected.relevant_ids.map((id, i) => <details key={id} open={i === 0}>
            <summary>{documents.get(id)?.title ?? id}</summary><p>{documents.get(id)?.body}</p></details>) :
            <p>No relevant passage is labelled for this out-of-scope question. It is excluded from Recall@5.</p>}
        </section>
        <div className="inspection-grid">{ranking(baseline, 'Nandi · 768d baseline', 'baseline-ranking')}
          {ranking(candidate, methodLabel(method), 'candidate-ranking')}</div>
        <p className="small muted">Showing the first five of ten stored results. Relevance labels are provisional.
          Raw scores from different methods are not comparable. Expand a title to read its actual passage.</p>
      </> : <p className="empty-message" role="status">No questions match this filter. Choose “All outcomes” to inspect the complete split.</p>}
      <section className="limits-section"><h2>Keep the diagnostic in context.</h2><ul className="limitations">
        {study.limitations.map(item => <li key={item}>{item}</li>)}</ul>
        <a href="/api/v1/studies/challenge/review.csv" download>Download the pending human-review sheet</a>
        <span className="evidence-download"><a href="/api/v1/studies/challenge" target="_blank" rel="noreferrer">Open measured JSON</a></span>
        <p className="small muted">Frozen queries: {study.queries_sha256.slice(0, 16)}</p>
      </section>
    </>}
    <section className="evidence-panel efficiency-panel"><div className="panel-heading"><div><h2>What does PostgreSQL actually save?</h2>
      <p>Same 160 passages, four dimensions, temporary relations with a text primary key. Measured separately from the encoder.</p></div></div>
      {efficiency ? <><div className="table-scroll" tabIndex={0} role="region" aria-label="Measured PostgreSQL efficiency; scroll horizontally">
        <table><caption className="sr-only">Actual PostgreSQL storage and exact ranking latency</caption>
          <thead><tr><th scope="col">Dimensions</th><th scope="col">Raw vectors</th><th scope="col">Table + TOAST</th>
            <th scope="col">Primary index</th><th scope="col">Total relation</th><th scope="col">SQL p50 / p95</th></tr></thead>
          <tbody>{efficiency.results.map(row => <tr key={row.dimension}><th scope="row">{row.dimension}d</th>
            {[row.raw_vector_bytes, row.table_bytes, row.primary_index_bytes, row.total_relation_bytes].map((bytes, i) => <td key={i}>{(bytes / 1024).toFixed(1)} KiB</td>)}
            <td>{row.sql_p50_ms.toFixed(2)} / {row.sql_p95_ms.toFixed(2)} ms<small>{row.samples} warm samples</small></td></tr>)}</tbody>
        </table></div><div className="efficiency-notes"><p>{efficiency.timing_scope}.</p><p>{efficiency.storage_scope}.</p>
          <ul>{efficiency.limitations.map(item => <li key={item}>{item}</li>)}</ul></div></> :
        <p className="efficiency-notes" role="status">{efficiencyError || 'Loading completed storage measurements…'}</p>}
    </section>
  </section>;
}
