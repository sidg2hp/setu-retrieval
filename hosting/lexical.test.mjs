import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { LexicalIndex, tokens, validateSearch } from "./lexical.mjs";
import handler from "../api/router.mjs";
const bundle = JSON.parse(
  readFileSync(new URL("./_data/bundle.json", import.meta.url)),
);
const references = JSON.parse(
  readFileSync(new URL("./parity.json", import.meta.url)),
);
test("Hindi, Romanised, repeated and unknown terms match Python BM25Okapi rankings and scores", () => {
  const index = new LexicalIndex(bundle.documents);
  for (const reference of references) {
    const actual = index.search(reference.query, 5);
    assert.deepEqual(
      actual.map((x) => x.id),
      reference.ranking.map((x) => x[0]),
    );
    for (let i = 0; i < actual.length; i++)
      assert.ok(Math.abs(actual[i].score - reference.ranking[i][1]) < 1e-10);
  }
  assert.deepEqual(tokens("  मेरा\u200b रिफंड  "), ["मेरा", "रिफंड"]);
});
test("search request boundaries reject wrong types, extra fields, blank and oversized input", () => {
  for (const input of [
    { query: " " },
    { query: 42 },
    { query: "a".repeat(1001) },
    { query: "x", top_k: 2.5 },
    { query: "x", top_k: 21 },
    { query: "x", extra: true },
    { query: "x", corpus_version: "bad" },
  ])
    assert.throws(() => validateSearch(input, bundle.corpus));
});
async function call(path, method = "GET", body) {
  let status, payload;
  const headers = {};
  const response = {
    setHeader(k, v) {
      headers[k] = v;
    },
    status(n) {
      status = n;
      return this;
    },
    json(value) {
      payload = value;
      return this;
    },
    send(value) {
      payload = value;
      return this;
    },
  };
  await handler({ query: { path }, method, headers: {}, body }, response);
  return { status, payload, headers };
}
test("hosted API exposes only real lexical retrieval and recorded reports", async () => {
  const methods = await call("methods");
  assert.deepEqual(methods.payload.available, ["bm25"]);
  const result = await call("search", "POST", {
    query: references[0].query,
    method: "bm25",
  });
  assert.equal(result.status, 200);
  assert.equal(result.payload.hits[0].id, references[0].ranking[0][0]);
  assert.equal(result.payload.processing_mode, "hosted_lexical");
  assert.equal(
    (await call("search", "POST", { query: "refund", method: "nandi" })).status,
    503,
  );
  assert.equal(
    (
      await call("search", "POST", {
        query: "refund",
        corpus_version: "0".repeat(64),
      })
    ).status,
    503,
  );
  assert.equal((await call("search", "GET")).status, 405);
  assert.equal((await call("benchmarks", "POST")).status, 405);
  assert.equal(
    (await call("benchmarks/external")).payload.original_queries,
    100,
  );
  assert.equal((await call("studies/challenge")).payload.queries.length, 86);
  assert.ok(
    (await call("studies/challenge/review.csv")).payload
      .trimStart()
      .startsWith("id,text,split,intent,"),
  );
});
