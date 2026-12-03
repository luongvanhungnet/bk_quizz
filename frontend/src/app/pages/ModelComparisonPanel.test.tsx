import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { afterEach, expect, it, vi } from 'vitest';
import { comparisonApi } from '../../api/comparisons';
import { ModelComparisonPanel } from './ModelComparisonPanel';
const actor = vi.hoisted(() => ({id:'actor-a'}));
vi.mock('../../auth/AuthProvider', () => ({useAuth: () => ({user: {id:actor.id}})}));
afterEach(() => { cleanup(); vi.restoreAllMocks(); actor.id = 'actor-a'; });

it('shows measured Colab output and keeps missing variants explicitly unmeasured', async () => {
  vi.spyOn(comparisonApi, 'list').mockResolvedValue({
    variants: [
      { id: 'base', label: 'Qwen3 1.7B base', contract: 'grounded JSON' },
      { id: 'sft_repair200', label: 'SFT repair200', contract: 'minimal-v1' },
    ],
    runs: [{ id: 'run-1', variant: 'sft_repair200', shared: true, createdAt: '2026-11-12T00:00:00Z',
      evidence: { result: { request_id: 'adapter-probe-v1', base_model: 'Qwen/Qwen3-1.7B', gpu: 'Tesla T4',
        generation_seconds: 9.46, generated_tokens: 35, peak_allocated_vram_bytes: 2121357312,
        contract_valid: true, raw: '{"question":"Lưu vector ở đâu?","answer":"Qdrant","distractors":["Redis","PostgreSQL","Khác"]}' } } }],
  });
  render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}>
    <ModelComparisonPanel />
  </QueryClientProvider>);
  expect(await screen.findByText('Tesla T4')).toBeInTheDocument();
  expect(screen.getByText('Chưa có kết quả')).toBeInTheDocument();
  expect(screen.getByText('Qdrant')).toBeInTheDocument();
  expect(screen.getByText(/không xếp hạng/i)).toBeInTheDocument();
});

it('does not reuse private results when switching accounts in the same browser', async () => {
  const list = vi.spyOn(comparisonApi, 'list').mockResolvedValue({variants:[], runs:[]});
  const client = new QueryClient({defaultOptions:{queries:{retry:false, staleTime:Infinity}}});
  const view = render(<QueryClientProvider client={client}><ModelComparisonPanel /></QueryClientProvider>);
  await waitFor(() => expect(list).toHaveBeenCalledTimes(1));
  actor.id = 'actor-b';
  view.rerender(<QueryClientProvider client={client}><ModelComparisonPanel /></QueryClientProvider>);
  await waitFor(() => expect(list).toHaveBeenCalledTimes(2));
});

it('imports a JSON file and refreshes persisted results before reporting success', async () => {
  const run = {id:'saved-1', variant:'sft_repair200', shared:false, createdAt:'2026-11-12T00:00:00Z',
    evidence:{result:{request_id:'probe', base_model:'Qwen/Qwen3-1.7B', raw:'null'}}};
  const list = vi.spyOn(comparisonApi, 'list').mockResolvedValue({variants:[],runs:[]});
  const save = vi.spyOn(comparisonApi, 'importRun').mockResolvedValue(run);
  render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><ModelComparisonPanel /></QueryClientProvider>);
  await waitFor(() => expect(list).toHaveBeenCalledTimes(1));
  const file = new File([JSON.stringify(run.evidence)], 'probe.json', {type:'application/json'});
  Object.defineProperty(file, 'text', {value:async () => JSON.stringify(run.evidence)});
  fireEvent.change(screen.getByLabelText('Nhập kết quả Colab (JSON)'), {target:{files:[file]}});
  expect(await screen.findByText(/Đã lưu kết quả vào hệ thống/)).toBeInTheDocument();
  expect(save).toHaveBeenCalledWith(run.evidence);
  expect(list).toHaveBeenCalledTimes(2);
});

it('shows level coverage for one benchmark without counting an old probe as coverage', async () => {
  vi.spyOn(comparisonApi, 'list').mockResolvedValue({variants:[{id:'base',label:'Base',contract:'grounded'}],runs:[
    {id:'run',variant:'base',shared:false,createdAt:'2026-11-12T00:00:00Z',evidence:{result:{request_id:'L1',base_model:'Qwen/Qwen3-1.7B',raw:'{}',benchmark_id:'matrix',cognitive_level:'L1',contract_valid:true}}},
  ]});
  render(<QueryClientProvider client={new QueryClient()}><ModelComparisonPanel /></QueryClientProvider>);
  expect(await screen.findByRole('table',{name:'Độ phủ phiên bản và mức câu hỏi'})).toBeInTheDocument();
  expect(screen.getByText('1/5 ô có đầu ra hợp lệ')).toBeInTheDocument();
});

it('shows a content rejection even when the model output is structurally valid', async () => {
  vi.spyOn(comparisonApi,'list').mockResolvedValue({variants:[{id:'base',label:'Base',contract:'grounded'}],runs:[
    {id:'run',variant:'base',shared:false,createdAt:'2026-11-12T00:00:00Z',evidence:{result:{request_id:'probe',base_model:'Qwen/Qwen3-1.7B',raw:'{}',contract_valid:true},review:{status:'REJECTED',reviewer:'Codex',reason:'Có nhiều phương án đúng theo nguồn.'}}},
  ]});
  render(<QueryClientProvider client={new QueryClient()}><ModelComparisonPanel /></QueryClientProvider>);
  expect(await screen.findByText('Có nhiều phương án đúng theo nguồn.')).toBeInTheDocument();
});

it('does not count a worker success when the native codec validation fails', async () => {
  vi.spyOn(comparisonApi,'list').mockResolvedValue({variants:[{id:'base',label:'Base',contract:'grounded'}],runs:[
    {id:'run',variant:'base',shared:false,createdAt:'2026-11-12T00:00:00Z',evidence:{result:{request_id:'probe',base_model:'Qwen/Qwen3-1.7B',raw:'{}',contract_valid:true,benchmark_id:'matrix',cognitive_level:'L1'},validation:{native_contract_valid:false,errors:['invalid codec']}}},
  ]});
  render(<QueryClientProvider client={new QueryClient()}><ModelComparisonPanel /></QueryClientProvider>);
  expect(await screen.findByText('0/5 ô có đầu ra hợp lệ')).toBeInTheDocument();
});

it('labels shared batch timing instead of presenting it as single-question latency', async () => {
  vi.spyOn(comparisonApi,'list').mockResolvedValue({variants:[{id:'base',label:'Base',contract:'grounded'}],runs:[
    {id:'run',variant:'base',shared:false,createdAt:'2026-11-12T00:00:00Z',evidence:{result:{request_id:'probe',base_model:'Qwen/Qwen3-1.7B',raw:'{}',batch_size:5,generation_seconds:12}}},
  ]});
  render(<QueryClientProvider client={new QueryClient()}><ModelComparisonPanel /></QueryClientProvider>);
  expect(await screen.findByText('Thời gian batch (5 câu)')).toBeInTheDocument();
});
