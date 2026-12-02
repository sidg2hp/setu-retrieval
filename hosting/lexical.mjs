// BM25Okapi defaults and Unicode tokenization match src/setu/retrieval.py.
export const cleanText = (value) =>
  value
    .normalize("NFC")
    .replace(/\u200b/g, "")
    .replace(/\s+/gu, " ")
    .trim();
export const tokens = (text) =>
  cleanText(text)
    .toLowerCase()
    .match(/[\p{L}\p{M}\p{N}]+/gu) || [];

export class LexicalIndex {
  constructor(documents) {
    if (
      !documents.length ||
      new Set(documents.map((d) => d.id)).size !== documents.length
    )
      throw Error("Nonempty unique documents required");
    this.documents = documents;
    this.rows = documents.map((d) => {
      const words = tokens(d.body);
      const counts = new Map();
      for (const word of words) counts.set(word, (counts.get(word) || 0) + 1);
      return { length: words.length, counts };
    });
    this.averageLength =
      this.rows.reduce((sum, row) => sum + row.length, 0) / this.rows.length;
    const df = new Map();
    for (const row of this.rows)
      for (const word of row.counts.keys())
        df.set(word, (df.get(word) || 0) + 1);
    this.idf = new Map(
      [...df].map(([word, count]) => [
        word,
        Math.log(documents.length - count + 0.5) - Math.log(count + 0.5),
      ]),
    );
    const averageIdf =
      [...this.idf.values()].reduce((sum, n) => sum + n, 0) / this.idf.size;
    for (const [word, value] of this.idf)
      if (value < 0) this.idf.set(word, 0.25 * averageIdf);
  }
  search(query, k = 5) {
    const words = tokens(query);
    return this.rows
      .map((row, i) => ({
        id: this.documents[i].id,
        score: words.reduce((sum, word) => {
          const f = row.counts.get(word) || 0;
          return (
            sum +
            ((this.idf.get(word) || 0) * (f * 2.5)) /
              (f + 1.5 * (0.25 + (0.75 * row.length) / this.averageLength))
          );
        }, 0),
      }))
      .sort(
        (a, b) => b.score - a.score || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0),
      )
      .slice(0, k);
  }
}

export function validateSearch(value, corpus) {
  if (
    !value ||
    Array.isArray(value) ||
    typeof value !== "object" ||
    Object.keys(value).some(
      (k) => !["query", "method", "top_k", "corpus_version"].includes(k),
    )
  )
    throw Error("Invalid search request");
  if (
    typeof value.query !== "string" ||
    value.query.length > 1000 ||
    !cleanText(value.query)
  )
    throw Error("Query must contain 1–1000 characters");
  const method = value.method ?? "bm25",
    top_k = value.top_k ?? 5;
  if (
    !["bm25", "e5", "hybrid", "normalized", "nandi", "adapted"].includes(
      method,
    ) ||
    !Number.isInteger(top_k) ||
    top_k < 1 ||
    top_k > 20
  )
    throw Error("Invalid search method or result count");
  if (
    value.corpus_version != null &&
    (typeof value.corpus_version !== "string" ||
      !/^[a-f0-9]{64}$/.test(value.corpus_version))
  )
    throw Error("Invalid corpus version");
  return {
    query: cleanText(value.query),
    method,
    top_k,
    corpus_version: value.corpus_version ?? corpus,
  };
}
