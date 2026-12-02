// Package committed public evidence only. No model weights, query logs or secrets.
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { cleanText } from "../hosting/lexical.mjs";
const root = new URL("../", import.meta.url);
const text = (path) => readFile(new URL(path, root), "utf8");
const json = async (path) => JSON.parse(await text(path));
const documents = (await text("data/documents.jsonl"))
  .trim()
  .split(/\r?\n/)
  .map(JSON.parse)
  .map((d) =>
    Object.fromEntries(
      Object.entries(d).map(([key, value]) => [
        key,
        typeof value === "string" ? cleanText(value) : value,
      ]),
    ),
  )
  .sort((a, b) => (a.id < b.id ? -1 : 1));
const canonical = (value) =>
  Array.isArray(value)
    ? "[" + value.map(canonical).join(", ") + "]"
    : value && typeof value === "object"
      ? "{" +
        Object.keys(value)
          .sort()
          .map((k) => JSON.stringify(k) + ": " + canonical(value[k]))
          .join(", ") +
        "}"
      : JSON.stringify(value);
const corpus = createHash("sha256").update(canonical(documents)).digest("hex");
const bundle = {
  corpus,
  documents,
  benchmarks: {},
  studies: {},
  review: await text("data/challenge/review.csv"),
};
for (const name of ["dev", "test", "external"])
  bundle.benchmarks[name] = await json(`artifacts/reports/${name}.json`);
if (
  bundle.benchmarks.dev.corpus_hash &&
  bundle.benchmarks.dev.corpus_hash !== corpus
)
  throw Error("Packaged corpus differs from the published study");
for (const name of ["challenge", "efficiency"])
  bundle.studies[name] = await json(`artifacts/reports/v02/${name}.json`);
await mkdir(new URL("hosting/_data/", root), { recursive: true });
await writeFile(
  new URL("hosting/_data/bundle.json", root),
  JSON.stringify(bundle),
);
console.log(
  `Packaged ${documents.length} fixed passages and committed research reports. Corpus ${corpus.slice(0, 12)}.`,
);
