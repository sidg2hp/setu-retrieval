import { useEffect, useState } from 'react';
import { labels, type Report, request } from './api';

const percent = (value: number) => `${(value * 100).toFixed(1)}%`;

export default function Evaluation() {
  const [reports, setReports] = useState<Record<string, Report>>({});
  const [dataset, setDataset] = useState('dev');
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    request<Record<string, Report>>('/api/v1/benchmarks').then(value => {
      if (active) { setReports(value); setDataset(value.external ? 'external' : 'dev'); }
    }).catch(failure => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, []);
  const report = reports[dataset];
  const methods = Object.entries(report?.methods ?? {});
  const variants = methods.length ? Object.keys(methods[0][1].slices) : [];
  const nandi = methods.filter(([name]) => name.startsWith('nandi-'));
  return <section className="document-view"><div className="intro-label"><span className="short-line" /> Reproducible evaluation</div>
    <h1>Evidence, before claims.</h1><p className="lead">See what changes when the script changes.<br />Measured runs, explicit protocols, and a smaller search index.</p>
    {error ? <div role="alert" className="alert">{error}</div> : null}
    <div className="dataset-switch" aria-label="Evaluation dataset">{[
      ['external', 'MIRACL Hindi'], ['dev', 'Controlled development'], ['test', 'Controlled test'],
    ].map(([id, label]) => <button key={id} disabled={!reports[id]?.methods}
      className={dataset === id ? 'selected' : ''} aria-pressed={dataset === id}
      onClick={() => setDataset(id)}>{label}</button>)}</div>
    {report ? <>
      <div className="evaluation-context"><div><strong>{report.original_queries ?? report.queries}</strong><span>{dataset === 'external' ? 'original Hindi queries' : 'query variants'}</span></div>
        <div><strong>{report.candidate_documents ?? report.documents}</strong><span>candidate passages</span></div>
        <div><strong>{methods.length}</strong><span>retrieval configurations</span></div></div>
      <div className="research-warning">{dataset === 'external' ?
        'Qrels-derived candidate pool; these are not official full-corpus MIRACL scores. Romanised queries use mechanical ITRANS, not natural Hinglish.' :
        'Agent-authored synthetic policies and queries. Human review is pending. This small collection has a ceiling effect and does not establish general retrieval quality.'}</div>
      <h2>Retrieval quality by script</h2><p className="muted">Recall@5: the fraction of known relevant passages found among the first five results. Higher is better.</p>
      <div className="table-scroll"><table><caption className="sr-only">Recall at five by retrieval method and query script</caption>
        <thead><tr><th scope="col">Method</th>{variants.map(variant => <th key={variant} scope="col">{labels[variant] ?? variant}</th>)}</tr></thead>
        <tbody>{methods.map(([name, metrics]) => <tr key={name}><th scope="row">{labels[name] ?? name}</th>
          {variants.map(variant => <td key={variant}><strong>{percent(metrics.slices[variant]['recall@5'])}</strong>
            {metrics.slices[variant].recall_interval ? <small>95% interval {percent(metrics.slices[variant].recall_interval!.low)}–{percent(metrics.slices[variant].recall_interval!.high)}</small> : null}</td>)}</tr>)}</tbody>
      </table></div>
      {nandi.length ? <><h2 className="spaced-heading">What does a smaller index cost?</h2><p className="muted">Raw float32 vectors for this candidate collection. Encoder weights and inference work stay the same.</p>
        <div className="dimension-bars">{nandi.map(([name, metrics]) => <div className="dimension-row" key={name}>
          <strong>{labels[name]}</strong><div className="bar-track"><div style={{ width: `${metrics.raw_vector_bytes / nandi[0][1].raw_vector_bytes * 100}%` }} /></div>
          <span>{(metrics.raw_vector_bytes / 1024).toFixed(0)} KiB</span></div>)}</div></> : null}
      <h2 className="spaced-heading">Read the limits with the results.</h2><ul className="limitations">{(report.limitations ?? []).map(item => <li key={item}>{item}</li>)}</ul>
      <div className="provenance"><strong>Run provenance</strong><span>{report.corpus_hash ? `Corpus ${report.corpus_hash.slice(0, 16)}` : 'Pinned MIRACL dataset revisions recorded in report'}</span>
        {report.git_sha ? <span>Commit {report.git_sha.slice(0, 12)}</span> : null}<span>1,000 cluster bootstrap samples · seed 42</span></div>
    </> : <p role="status" className="muted">Loading completed evaluation runs…</p>}
  </section>;
}
