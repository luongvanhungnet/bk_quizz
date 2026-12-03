import { apiClient } from './runtime';

export interface ComparisonVariant { id: string; label: string; contract: string }
export interface ProbeResult {
  request_id: string; base_model: string; variant?: string; gpu?: string;
  revision?: string; quantization?: string; request_sha256?: string; adapter_sha256?: string;
  generation_seconds?: number; load_seconds?: number; generated_tokens?: number;
  tokens_per_second?: number; peak_allocated_vram_bytes?: number;
  contract_valid?: boolean; hit_token_cap?: boolean; raw: string;
  semantic_quality_verified?: boolean;
  benchmark_id?: string; cognitive_level?: string; difficulty?: string;
  snapshot_sha256?: string; source_name?: string; source_chunk_count?: number;
  normalized_quiz?: {question: string; answer: string; distractors: string[]; explanation?: string} | null;
  batch_size?: number; batch_seconds?: number;
}
export interface ComparisonEvidence {
  result: ProbeResult;
  request?: { messages?: Array<{role: string; content: string}> };
  environment?: unknown;
  review?: {status: string; reviewer: string; reason: string; independent_expert?: boolean};
  validation?: {native_contract_valid: boolean; errors: string[]};
}
export interface ComparisonRun {
  id: string; variant: string; shared: boolean; createdAt: string; evidence: ComparisonEvidence;
}
export interface ComparisonData { variants: ComparisonVariant[]; runs: ComparisonRun[] }
export const comparisonApi = {
  list: () => apiClient.request<ComparisonData>('/ai-comparisons'),
  importRun: (evidence: unknown) => apiClient.request<ComparisonRun>('/ai-comparisons', {
    method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(evidence),
  }),
};
