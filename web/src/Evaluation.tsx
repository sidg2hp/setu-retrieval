import { useEffect, useState } from 'react';
import { labels, type Report, request } from './api';
import Icon from './Icon';

const percent = (value: number) => `${(value * 100).toFixed(1)}%`;
const storage = (bytes: number) => bytes >= 1024 ** 2
  ? `${(bytes / 1024 ** 2).toFixed(2)} MiB` : `${(bytes / 1024).toFixed(0)} KiB`;

export default function Evaluation() {
  const [reports, setReports] = useState<Record<string, Report>>({});
  const [dataset, setDataset] = useState('dev');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let active = true;
    request<Record<string, Report>>('/api/v1/benchmarks').then(value => {
      if (active) { setReports(value); setDataset(value.external ? 'external' : 'dev'); }
    }).catch(failure => { if (active) setError(failure.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const report = reports[dataset];
  const methods = Object.entries(report?.methods ?? {});
  const variants = methods.length ? Object.keys(methods[0][1].slices) : [];
  const nandi = methods.filter(([name]) => name.startsWith('nandi-'));
  const fullVectorBytes = Math.max(1, ...nandi.map(([, value]) => value.raw_vector_bytes));
  const bestRecall = Object.fromEntries(variants.map(variant => [variant,
    Math.max(...methods.map(([, value]) => value.slices[variant]['recall@5']))]));

  return <section className="document-view">
    <header className="document-intro"><div className="intro-label"><span className="short-line" /> Reproducible evaluation</div>
      <h1>Evidence, before claims.</h1><p className="lead">See what changes when the script changes.<br />Measured runs, explicit protocols, and a smaller search index.</p></header>
    {error ? <div role="alert" className="alert"><strong>Results could not be loaded.</strong><span>{error}</span></div> : null}
    <div className="dataset-switch" role="group" aria-label="Evaluation dataset">{[
      ['external', 'MIRACL Hindi'], ['dev', 'Controlled development'], ['test', 'Controlled test'],
    ].map(([id, label]) => <button key={id} disabled={!reports[id]?.methods}
      className={dataset === id ? 'selected' : ''} aria-pressed={dataset === id}
      onClick={() => setDataset(id)}>{dataset === id ? <Icon name="check" size={14} /> : null}{label}</button>)}</div>

    {report ? <>
      <div className="study-overview"><div className="evaluation-context">
        <div><strong>{report.original_queries ?? report.queries}</strong><span>{dataset === 'external' ? 'original Hindi queries' : 'query variants'}</span></div>
        <div><strong>{(report.candidate_documents ?? report.documents)?.toLocaleString()}</strong><span>candidate passages</span></div>
        <div><strong>{methods.length}</strong><span>retrieval configurations</span></div>
      </div><div className="research-warning"><strong>Read this result in context.</strong><span>{dataset === 'external' ?
        'Qrels-derived candidate pool, not official full-corpus MIRACL scores. Romanised queries use mechanical ITRANS, not natural Hinglish.' :
        'Agent-authored synthetic policies and queries. Human review is pending. This small collection has a ceiling effect and does not establish general retrieval quality.'}</span></div></div>

      <section className="evidence-panel"><div className="panel-heading"><div><h2>Retrieval quality by script</h2>
        <p>Recall@5 measures the fraction of known relevant passages found in the first five results.</p></div><span className="outline-tag">Higher is better</span></div>
        <div className="table-scroll" tabIndex={0} role="region" aria-label="Retrieval quality table; scroll horizontally on small screens">
          <table><caption className="sr-only">Recall at five by retrieval method and query script</caption>
            <thead><tr><th scope="col">Retrieval method</th>{variants.map(variant => <th key={variant} scope="col">{labels[variant] ?? variant}</th>)}</tr></thead>
            <tbody>{methods.map(([name, metrics]) => <tr key={name} className={name.startsWith('nandi') ? 'nandi-row' : ''}>
              <th scope="row"><span className={`model-mark ${name.startsWith('nandi') ? 'nandi-mark' : ''}`} aria-hidden="true">{name.startsWith('nandi') ? 'N' : name === 'bm25' ? 'B' : 'E'}</span>{labels[name] ?? name}</th>
              {variants.map(variant => <td key={variant} className={metrics.slices[variant]['recall@5'] === bestRecall[variant] ? 'best-value' : ''}>
                <strong>{percent(metrics.slices[variant]['recall@5'])}</strong>
                {metrics.slices[variant]['recall@5'] === bestRecall[variant] ? <span aria-label="Highest in this run"> ★</span> : null}
                {metrics.slices[variant].recall_interval ? <small>95% interval {percent(metrics.slices[variant].recall_interval!.low)}–{percent(metrics.slices[variant].recall_interval!.high)}</small> : null}
              </td>)}
            </tr>)}</tbody>
          </table>
        </div><p className="table-footnote"><span className="best-key" aria-hidden="true" />★ marks the highest values in this run, including ties. Differences may be within the reported uncertainty.</p>
      </section>

      {nandi.length ? <section className="evidence-panel compression-panel"><div className="panel-heading"><div>
        <h2>What does a smaller index cost?</h2><p>Raw float32 vectors for the same candidate collection. Encoder weights and inference work stay the same.</p>
      </div><Icon name="chart" size={23} /></div>
        <div className="dimension-bars">{nandi.map(([name, metrics]) => <div className="dimension-row" key={name}>
          <strong>{labels[name]}</strong><div className="bar-track" aria-hidden="true"><div style={{ width: `${metrics.raw_vector_bytes / fullVectorBytes * 100}%` }} /></div>
          <span>{storage(metrics.raw_vector_bytes)}<small>{(metrics.raw_vector_bytes / fullVectorBytes * 100).toFixed(1)}% of full vectors</small></span>
        </div>)}</div>
      </section> : null}

      <section className="limits-section"><h2>Read the limits with the results.</h2>
        <ul className="limitations">{(report.limitations ?? []).map(item => <li key={item}>{item}</li>)}</ul></section>
      <div className="provenance"><strong><Icon name="document" size={15} />Run provenance</strong>
        <span>{report.corpus_hash ? `Corpus ${report.corpus_hash.slice(0, 16)}` : 'Pinned MIRACL dataset revisions recorded in report'}</span>
        {report.git_sha ? <span>Commit {report.git_sha.slice(0, 12)}</span> : null}<span>1,000 cluster bootstrap samples · seed 42</span></div>
    </> : loading ? <p role="status" className="view-loading">Loading completed evaluation runs…</p> :
      !error ? <p className="empty-message">No completed evaluation runs are available. Prepare the research reports and seed the service.</p> : null}
  </section>;
}
