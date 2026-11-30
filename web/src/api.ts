export type Method = 'bm25' | 'e5' | 'hybrid' | 'normalized' | 'nandi';
export type Hit = { id: string; title: string; body: string; domain: string;
  source_label: string; score: number; rank: number };
export type SearchResponse = { hits: Hit[]; method: Method; elapsed_ms: number;
  corpus_version: string; model_version: string; request_id: string; processing_mode: string };
export type Methods = { available: Method[]; processing_mode: string;
  active_indexes: Record<string, { model_id: string; corpus_id: string; dimension: number }> };
export type Interval = { mean: number; low: number; high: number; groups: number };
export type Slice = { 'recall@5': number; 'mrr@10': number; 'ndcg@10': number;
  recall_interval?: Interval; count?: number };
export type Metrics = { slices: Record<string, Slice>; raw_vector_bytes: number;
  ranking_p50_ms?: number; 'macro_recall@5'?: number };
export type Report = { methods?: Record<string, Metrics>; queries?: number;
  original_queries?: number; documents?: number; candidate_documents?: number;
  human_reviewed?: boolean; split?: string; corpus_hash?: string; git_sha?: string;
  limitations?: string[]; candidate_protocol?: string; models?: Record<string, { revision: string }> };

export const labels: Record<string, string> = {
  bm25: 'BM25', e5: 'Multilingual E5', 'e5-384': 'E5 · 384d', hybrid: 'Hybrid search',
  normalized: 'E5 + spelling repair', nandi: 'Nandi · compact', adapted: 'Adapted E5',
  'nandi-768': 'Nandi · 768d', 'nandi-512': 'Nandi · 512d',
  'nandi-256': 'Nandi · 256d', 'nandi-128': 'Nandi · 128d',
  english: 'English', hindi: 'हिन्दी', romanised: 'Romanised Hindi', hinglish: 'Hinglish',
  noisy: 'Noisy Hinglish', native_hindi: 'Native Hindi', itrans_romanised: 'ITRANS Romanisation',
};

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch(path, { ...init, signal: controller.signal });
    const body = await response.json();
    if (!response.ok) throw new Error(typeof body.detail === 'string' ? body.detail :
      `Request failed (${response.status}). Check the local service and retry.`);
    return body as T;
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('The search timed out. Check service readiness and try again.');
    }
    throw error;
  } finally { clearTimeout(timeout); }
}

export function search(query: string, method: Method, corpus_version?: string) {
  return request<SearchResponse>('/api/v1/search', { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query, method, top_k: 5, corpus_version }) });
}
