export default function Methodology() {
  return <section className="document-view methodology"><div className="intro-label"><span className="short-line" /> About the experiment</div>
    <h1>A smaller bridge.<br />The same meaning?</h1><p className="lead">A practical study of Hindi–English retrieval under script shifts, spelling noise, and embedding compression.</p>
    <div className="method-section"><span className="method-number">Question</span><div><h2>Does compact search work equally across scripts?</h2>
      <p>Setu compares English, native Hindi, Romanised Hindi, Hinglish, and noisy Hinglish. It tests whether supported smaller EmbeddingNandi vectors preserve retrieval quality, and compares lexical, dense, hybrid, spelling-repair, and lightweight adaptation approaches.</p></div></div>
    <div className="method-section"><span className="method-number">Data</span><div><h2>Two collections, two different claims.</h2>
      <p>The controlled collection contains 160 original fictional policies, built from 40 intent templates across four fictional brands. Five query variants give 800 examples. Entire semantic template groups stay in one split, including every brand and script variant.</p>
      <p><strong>Human review is still pending.</strong> Repeated templates and an easy candidate pool create a ceiling effect. This collection demonstrates the protocol and product; it is not a general Indic benchmark.</p>
      <p>The external study samples 100 original MIRACL Hindi development queries with seed 42. It searches the union of judged Hindi development passages. Mechanical ITRANS transformations test a specific script shift. They do not represent natural, human-authored Hinglish.</p></div></div>
    <div className="method-section"><span className="method-number">Models</span><div><h2>Existing models. A transparent experiment.</h2>
      <p>Multilingual E5-small uses its documented query and passage prefixes. EmbeddingNandi-150M uses its own search prompts, masked mean pooling, and normalized vectors. We pin model revisions and preserve corpus hashes with each index.</p>
      <p>Nandi supports 768, 512, 256, and 128 dimensions. Every truncated vector is normalized again on both sides. This reduces vector storage; it does not make the encoder smaller. A short E5 LoRA experiment uses only training-family passages and explicit hard negatives.</p></div></div>
    <div className="method-section"><span className="method-number">Evidence</span><div><h2>Keep selection separate from evaluation.</h2>
      <p>Method selection uses development macro Recall@5, then noisy-query recall. Final controlled test results are reported after selection. Confidence intervals resample complete template groups, or original query IDs for the external study. Failed cases and training limitations belong in the report.</p>
      <p>MIRACL is part of E5's published training-data mixture. Its development slice is an external domain check, not proof of an uncontaminated new benchmark. Candidate-pool scores cannot be compared directly with official full-corpus scores.</p></div></div>
    <div className="method-section"><span className="method-number">Operation</span><div><h2>Local means local. Hosted means hosted.</h2>
      <p>In local mode, inference and PostgreSQL run on the user's machine after model downloads. A hosted instance sends search text to its server. The workspace status identifies the current mode. Routine application logs exclude raw query text.</p>
      <p>The public API serves a fixed, read-only demonstration corpus. It does not ingest arbitrary uploads, generate answers, or promise calibrated confidence. One inference slot bounds GPU use; requests receive explicit errors when unavailable or busy.</p></div></div>
    <div className="method-section"><span className="method-number">Diagnostics</span><div><h2>New questions, explicit provenance.</h2>
      <p>Failure Explorer adds 80 AI-authored casual-style questions over 20 known policy intents, plus six separate no-answer cases. Ten intents are development and ten are test. Brandless queries label all matching brand policies. The query, corpus and intervention protocol were frozen before inference.</p>
      <p>This is not an independently authored human benchmark. The corpus and prior experiments were known during authoring; label review remains pending. Conservative repair and fusion added no Recall@5 benefit here, so the simpler Nandi-128 candidate was retained. Storage measurements use temporary PostgreSQL tables and exclude encoder time from SQL latency.</p></div></div>
    <div className="references"><h2>Sources and model cards</h2><a href="https://huggingface.co/FrontiersMind/EmbeddingNandi-150M" target="_blank" rel="noreferrer">EmbeddingNandi-150M ↗</a>
      <a href="https://huggingface.co/intfloat/multilingual-e5-small" target="_blank" rel="noreferrer">Multilingual E5-small ↗</a>
      <a href="https://huggingface.co/datasets/miracl/miracl" target="_blank" rel="noreferrer">MIRACL topics and relevance judgements ↗</a>
    </div>
  </section>;
}
