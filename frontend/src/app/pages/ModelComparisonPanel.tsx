import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { comparisonApi, type ComparisonRun } from '../../api/comparisons';
import { Button, Card } from '../components/ui';
import { useAuth } from '../../auth/AuthProvider';

const metric = (value: number | undefined, unit = '', scale = 1) =>
  typeof value === 'number' && Number.isFinite(value)
    ? `${new Intl.NumberFormat('vi-VN', {maximumFractionDigits: 2}).format(value / scale)}${unit}` : '—';
const validStructure = (run: ComparisonRun) => run.evidence.validation?.native_contract_valid ?? (run.evidence.result.contract_valid === true);

function QuizOutput({ raw }: {raw: string}) {
  let quiz: {question?: unknown; answer?: unknown; distractors?: unknown} | null = null;
  try { quiz = JSON.parse(raw); } catch { /* Other native contracts remain available as raw output. */ }
  if (quiz && typeof quiz.question === 'string' && typeof quiz.answer === 'string' && Array.isArray(quiz.distractors)) {
    return <div className="space-y-2 text-sm">
      <p className="font-semibold">{quiz.question}</p>
      <p className="rounded border border-green-200 bg-green-50 p-2 text-green-800">{quiz.answer}</p>
      {quiz.distractors.map((answer, index) => <p key={index} className="rounded border p-2">{String(answer)}</p>)}
      <details><summary className="cursor-pointer text-slate-500">JSON gốc</summary><pre className="mt-2 whitespace-pre-wrap break-words text-xs">{raw}</pre></details>
    </div>;
  }
  return <pre className="max-h-96 overflow-auto whitespace-pre-wrap break-words text-xs">{raw}</pre>;
}

export function ModelComparisonPanel() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const queryKey = ['ai-comparisons', user?.id];
  const query = useQuery({queryKey, queryFn: comparisonApi.list});
  const [selected, setSelected] = useState<string[]>(['base', 'sft_repair200']);
  const [runIds, setRunIds] = useState<Record<string,string>>({});
  const [importing, setImporting] = useState(false);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [benchmark, setBenchmark] = useState('latest');
  const [level, setLevel] = useState('all');
  const data = query.data;
  const levels = ['L1','L2','L3','L4','L5'];
  const benchmarks = [...new Set(data?.runs.map(run => run.evidence.result.benchmark_id).filter((id): id is string => Boolean(id)) ?? [])];
  const activeBenchmark = benchmark === 'latest' ? benchmarks[0] : benchmark;
  const benchmarkRuns = data?.runs.filter(run => !activeBenchmark || run.evidence.result.benchmark_id === activeBenchmark) ?? [];
  const visibleRuns = benchmarkRuns.filter(run => level === 'all' || run.evidence.result.cognitive_level === level);
  const covered = data?.variants.reduce((count, variant) => count + levels.filter(l => benchmarkRuns.some(run => run.variant === variant.id && run.evidence.result.cognitive_level === l && validStructure(run))).length, 0) ?? 0;
  const attempted = data?.variants.reduce((count, variant) => count + levels.filter(l => benchmarkRuns.some(run => run.variant === variant.id && run.evidence.result.cognitive_level === l)).length, 0) ?? 0;
  const displayed = data?.variants.filter(variant => selected.includes(variant.id)) ?? [];
  const chosen = (variant: string): ComparisonRun | undefined => {
    const runs = visibleRuns.filter(run => run.variant === variant);
    return runs.find(run => run.id === runIds[variant]) ?? runs[0];
  };
  const measured = displayed.map(v => chosen(v.id)).filter((run): run is ComparisonRun => Boolean(run));
  const hashes = measured.map(run => run.evidence.result.request_sha256);
  const sameRequest = measured.length > 1 && hashes.every(hash => hash && hash === hashes[0]);

  async function importFile(file: File | undefined) {
    if (!file) return;
    setError(''); setNotice('');
    if (file.size > 1024 * 1024) { setError('File kết quả tối đa 1 MiB. Chọn JSON kết quả, không chọn weights hoặc ZIP.'); return; }
    setImporting(true);
    try {
      const result = await comparisonApi.importRun(JSON.parse(await file.text()));
      await queryClient.invalidateQueries({queryKey});
      setSelected(current => current.includes(result.variant) ? current : [...current, result.variant]);
      setRunIds(current => ({...current, [result.variant]: result.id}));
      setNotice('Đã lưu kết quả vào hệ thống. Bạn có thể xem lại sau khi tải lại trang.');
    } catch (err) { setError(err instanceof Error ? err.message : 'Không thể nhập kết quả.'); }
    finally { setImporting(false); }
  }

  return <section aria-label="So sánh AI Qwen3" className="space-y-5">
    <div className="flex flex-wrap items-start justify-between gap-4">
      <div><h2 className="text-xl font-black">So sánh AI sinh quiz</h2>
        <p className="mt-1 text-sm text-slate-600">9 phiên bản phát triển từ Qwen3-1.7B · Kết quả thực nghiệm đã chạy</p>
      </div>
      <Button variant="outline" onClick={() => void query.refetch()} disabled={query.isFetching}>Làm mới</Button>
    </div>
    <Card className="space-y-3 p-4">
      <label htmlFor="comparison-result" className="block text-sm font-semibold">Nhập kết quả Colab (JSON)</label>
      <input id="comparison-result" type="file" accept=".json,application/json" disabled={importing}
        className="block max-w-full text-sm file:mr-3 file:rounded file:border-0 file:bg-red-50 file:px-3 file:py-2 file:text-red-700"
        onChange={event => { const file = event.target.files?.[0]; event.target.value = ''; void importFile(file); }} />
      <p className="text-xs text-slate-500">Chấp nhận adapter-probe-v1.json hoặc file bằng chứng có trường result. Kết quả bạn nhập chỉ hiển thị với tài khoản của bạn; mẫu nghiên cứu chung được mọi tài khoản xem.</p>
      {importing && <p role="status" className="text-sm">Đang lưu kết quả…</p>}
      {notice && <p role="status" className="text-sm text-green-700">{notice}</p>}
      {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
    </Card>
    {query.isLoading && <p role="status">Đang tải kết quả so sánh…</p>}
    {query.error && <p role="alert" className="text-red-700">{query.error instanceof Error ? query.error.message : 'Không thể tải kết quả.'}</p>}
    {data && <>
      {benchmarks.length > 0 && <Card className="space-y-3 p-4">
        <div className="flex flex-wrap gap-4">
          <label className="text-sm">Đợt chạy<select aria-label="Đợt so sánh" value={benchmark} onChange={event => setBenchmark(event.target.value)} className="ml-2 max-w-full rounded border p-2"><option value="latest">Mới nhất</option>{benchmarks.map(id => <option key={id} value={id}>{id}</option>)}</select></label>
          <label className="text-sm">Mức câu hỏi<select aria-label="Mức câu hỏi" value={level} onChange={event => setLevel(event.target.value)} className="ml-2 rounded border p-2"><option value="all">Tất cả mức</option>{levels.map(l => <option key={l}>{l}</option>)}</select></label>
        </div>
        <p className="text-sm font-semibold">{covered}/{data.variants.length * 5} ô có đầu ra hợp lệ</p>
        <p className="text-xs text-slate-600">{attempted}/{data.variants.length * 5} ô đã thực thi · Độ phủ thực thi {Math.round(attempted / Math.max(1, data.variants.length * 5) * 100)}%</p>
        <p className="text-xs text-slate-500">Độ phủ theo mức được yêu cầu; chưa phải xác nhận độc lập rằng câu hỏi đạt đúng độ khó hay đúng nội dung. Không cộng kết quả từ các đợt khác nhau.</p>
        <div className="overflow-x-auto"><table aria-label="Độ phủ phiên bản và mức câu hỏi" className="w-full text-left text-xs">
          <thead><tr><th className="p-2">Phiên bản</th>{levels.map(l => <th key={l} className="p-2">{l}</th>)}</tr></thead>
          <tbody>{data.variants.map(v => <tr key={v.id} className="border-t"><th className="p-2 font-medium">{v.label}</th>{levels.map(l => {
            const rows = benchmarkRuns.filter(run => run.variant === v.id && run.evidence.result.cognitive_level === l);
            const valid = rows.some(validStructure);
            const rejected = rows.some(run => run.evidence.review?.status === 'REJECTED');
            return <td key={l} className={`p-2 ${rejected ? 'text-red-700' : valid ? 'text-green-700' : rows.length ? 'text-red-700' : 'text-slate-400'}`}>{valid ? rejected ? 'Đạt cấu trúc · Lỗi nội dung' : 'Đạt cấu trúc' : rows.length ? 'Lỗi cấu trúc' : 'Chưa chạy'}</td>;
          })}</tr>)}</tbody>
        </table></div>
      </Card>}
      <fieldset className="flex flex-wrap gap-2"><legend className="mb-2 text-sm font-semibold">Chọn phiên bản để đối chiếu</legend>
        {data.variants.map(variant => <label key={variant.id} className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-sm ${selected.includes(variant.id) ? 'border-red-300 bg-red-50' : 'bg-white'}`}>
          <input type="checkbox" checked={selected.includes(variant.id)} onChange={event => setSelected(current => event.target.checked ? [...current, variant.id] : current.filter(id => id !== variant.id))} />
          {variant.label}<span className="text-xs text-slate-500">({visibleRuns.filter(run => run.variant === variant.id).length})</span>
        </label>)}
      </fieldset>
      <p className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">Chỉ đối chiếu số liệu đã đo, không xếp hạng chất lượng từ một mẫu. Khác đầu vào, GPU, lượng tử hóa hoặc cách sinh quiz thì tốc độ không so sánh trực tiếp được.</p>
      {measured.length > 1 && <p className="text-sm text-slate-600">{sameRequest ? 'Các lượt đã chọn có cùng hash yêu cầu.' : 'Các lượt đã chọn khác đầu vào hoặc thiếu hash yêu cầu.'}</p>}
      {!displayed.length && <p className="p-6 text-center text-slate-500">Chọn ít nhất một phiên bản để xem.</p>}
      <div className="grid gap-4 xl:grid-cols-2">
        {displayed.map(variant => {
          const run = chosen(variant.id);
          const result = run?.evidence.result;
          const runs = visibleRuns.filter(item => item.variant === variant.id);
          return <Card key={variant.id} className="min-w-0 space-y-4 p-5">
            <div><h3 className="font-bold">{variant.label}</h3><p className="text-xs text-slate-500">{variant.contract}</p></div>
            {!run || !result ? <p className="rounded bg-slate-50 p-8 text-center text-sm text-slate-500">Chưa có kết quả</p> : <>
              <label className="block text-xs text-slate-500">Lượt thực nghiệm
                <select aria-label={`Lượt chạy ${variant.label}`} className="mt-1 w-full rounded border bg-white p-2 text-sm text-slate-800" value={run.id} onChange={event => setRunIds(current => ({...current, [variant.id]:event.target.value}))}>
                  {runs.map(item => <option key={item.id} value={item.id}>{item.evidence.result.request_id} · {item.shared ? 'Mẫu chung' : 'Của bạn'} · {new Date(item.createdAt).toLocaleDateString('vi-VN')}</option>)}
                </select>
              </label>
              <dl className="grid grid-cols-2 gap-3 text-sm">
                <div><dt className="text-slate-500">Thiết bị</dt><dd className="font-semibold">{result.gpu ?? '—'}</dd></div>
                <div><dt className="text-slate-500">{result.batch_size && result.batch_size > 1 ? `Thời gian batch (${result.batch_size} câu)` : 'Thời gian sinh'}</dt><dd className="font-semibold">{metric(result.generation_seconds, ' giây')}</dd></div>
                <div><dt className="text-slate-500">Token đầu ra</dt><dd>{metric(result.generated_tokens)}</dd></div>
                <div><dt className="text-slate-500">Token / giây</dt><dd>{metric(result.tokens_per_second)}</dd></div>
                <div><dt className="text-slate-500">VRAM allocated đỉnh</dt><dd>{metric(result.peak_allocated_vram_bytes, ' GiB', 1024 ** 3)}</dd></div>
                <div><dt className="text-slate-500">Thời gian nạp</dt><dd>{metric(result.load_seconds, ' giây')}</dd></div>
              </dl>
              {result.batch_size && result.batch_size > 1 ? <p className="text-xs text-slate-500">Thời gian và VRAM được đo cho toàn batch; token/giây là số token của câu này chia thời gian batch, không phải độ trễ đo riêng từng câu.</p> : null}
              <p className="text-xs text-slate-600">{result.contract_valid === true ? 'Đúng định dạng theo báo cáo' : result.contract_valid === false ? 'Không đạt định dạng theo báo cáo' : 'Chưa có kiểm tra định dạng'} · {result.quantization ?? 'Chưa rõ lượng tử hóa'}{result.hit_token_cap ? ' · Đã chạm giới hạn token' : ''}</p>
              {run.evidence.validation && <p className={`text-xs ${run.evidence.validation.native_contract_valid ? 'text-green-700' : 'text-red-700'}`}>Kiểm tra codec gốc: {run.evidence.validation.native_contract_valid ? 'Đạt' : 'Không đạt'}{run.evidence.validation.errors.length ? ` · ${run.evidence.validation.errors.join('; ')}` : ''}</p>}
              {run.evidence.review && <div className={`rounded border p-3 text-sm ${run.evidence.review.status === 'REJECTED' ? 'border-red-200 bg-red-50 text-red-800' : 'border-blue-200 bg-blue-50 text-blue-800'}`}>
                <p className="font-semibold">Nhận xét nội dung · {run.evidence.review.reviewer}</p>
                <p>{run.evidence.review.reason}</p>
                <p className="mt-1 text-xs">{run.evidence.review.independent_expert ? 'Có đánh giá chuyên gia độc lập' : 'Chưa có xác nhận chuyên gia độc lập'}</p>
              </div>}
              <p className="text-xs text-slate-500">{result.cognitive_level ? `Mức yêu cầu: ${result.cognitive_level} / ${result.difficulty ?? ''}` : ''}{result.source_name ? ` · ${result.source_name} (${result.source_chunk_count ?? '?'} chunk)` : ''}</p>
              <div className="border-t pt-4"><h4 className="mb-3 text-sm font-semibold">Quiz đã sinh</h4><QuizOutput raw={result.normalized_quiz ? JSON.stringify(result.normalized_quiz) : result.raw} />{result.normalized_quiz && <details className="mt-2 text-xs"><summary>Đầu ra codec gốc</summary><pre className="whitespace-pre-wrap break-words">{result.raw}</pre></details>}</div>
              <details className="text-xs"><summary className="cursor-pointer text-slate-500">Đầu vào và thông tin thực nghiệm</summary>
                <pre className="mt-2 max-h-72 overflow-auto whitespace-pre-wrap break-words">{JSON.stringify({request:run.evidence.request ?? 'Chưa cung cấp', base:result.base_model, revision:result.revision, request_sha256:result.request_sha256, adapter_sha256:result.adapter_sha256}, null, 2)}</pre>
              </details>
            </>}
          </Card>;
        })}
      </div>
    </>}
  </section>;
}
