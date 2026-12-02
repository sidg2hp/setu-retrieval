import { readFileSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { LexicalIndex, validateSearch } from "../hosting/lexical.mjs";
const bundle = JSON.parse(
  readFileSync(
    new URL("../hosting/_data/bundle.json", import.meta.url),
    "utf8",
  ),
);
const index = new LexicalIndex(bundle.documents),
  byId = new Map(bundle.documents.map((d) => [d.id, d]));
const methods = {
  available: ["bm25"],
  processing_mode: "hosted_lexical",
  active_indexes: {
    bm25: {
      model_id: "bm25-unicode-v1",
      corpus_id: bundle.corpus,
      dimension: 0,
    },
  },
};
export default async function handler(req, res) {
  const request_id = randomUUID(),
    started = performance.now();
  res.setHeader("X-Request-ID", request_id);
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Cache-Control", "no-store");
  const fail = (status, detail) =>
    res.status(status).json({ detail, request_id });
  const path = String(
    req.query?.path ??
      new URL(req.url, "http://localhost").searchParams.get("path") ??
      "",
  ).replace(/^\/+|\/+$/g, "");
  if (path === "search") {
    if (req.method !== "POST") {
      res.setHeader("Allow", "POST");
      return fail(405, "Use POST for search");
    }
    let body;
    try {
      if (Number(req.headers["content-length"]) > 16384)
        return fail(413, "Request body exceeds 16 KiB");
      if (req.body !== undefined) {
        if (
          Buffer.byteLength(
            typeof req.body === "string" ? req.body : JSON.stringify(req.body),
          ) > 16384
        )
          return fail(413, "Request body exceeds 16 KiB");
        body = typeof req.body === "string" ? JSON.parse(req.body) : req.body;
      } else {
        const chunks = [];
        let size = 0;
        for await (const chunk of req) {
          size += chunk.length;
          if (size > 16384) return fail(413, "Request body exceeds 16 KiB");
          chunks.push(chunk);
        }
        body = JSON.parse(Buffer.concat(chunks).toString());
      }
      body = validateSearch(body, bundle.corpus);
    } catch {
      return fail(422, "Invalid search request");
    }
    if (body.method !== "bm25")
      return fail(
        503,
        "This free deployment runs BM25 only. Dense models require the full CPU/PostgreSQL deployment.",
      );
    if (body.corpus_version !== bundle.corpus)
      return fail(503, "Requested corpus is not available.");
    const hits = index
      .search(body.query, body.top_k)
      .map(({ id, score }, i) => {
        const d = byId.get(id);
        return {
          id,
          title: d.title,
          body: d.body,
          domain: d.domain,
          source_label: d.source_label,
          score,
          rank: i + 1,
        };
      });
    return res
      .status(200)
      .json({
        hits,
        method: "bm25",
        elapsed_ms: performance.now() - started,
        corpus_version: bundle.corpus,
        model_version: "bm25-unicode-v1",
        request_id,
        processing_mode: "hosted_lexical",
      });
  }
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return fail(405, "Use GET for this resource");
  }
  if (path === "methods") return res.status(200).json(methods);
  if (path === "health/live") return res.status(200).json({ status: "alive" });
  if (path === "health/ready")
    return res.status(200).json({ status: "ready", ...methods });
  if (path === "benchmarks") return res.status(200).json(bundle.benchmarks);
  if (path.startsWith("benchmarks/")) {
    const report = bundle.benchmarks[path.slice(11)];
    return report
      ? res.status(200).json(report)
      : fail(404, "Benchmark run not found");
  }
  if (path === "studies/challenge/review.csv") {
    res.setHeader("Content-Type", "text/csv; charset=utf-8");
    res.setHeader(
      "Content-Disposition",
      'attachment; filename="setu-challenge-review.csv"',
    );
    return res.status(200).send(bundle.review);
  }
  if (path.startsWith("studies/")) {
    const report = bundle.studies[path.slice(8)];
    return report ? res.status(200).json(report) : fail(404, "Study not found");
  }
  return fail(404, "Resource not found");
}
