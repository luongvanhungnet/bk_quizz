import {useQuery} from '@tanstack/react-query';
import {generationResultsApi} from '../../api/generationResults';
export function QuizModelPicker({value,onChange}:{value:string;onChange:(value:string)=>void}){
 const query=useQuery({queryKey:['quiz-model-catalog'],queryFn:generationResultsApi.models});
 const selected=query.data?.find(m=>m.id===value);
 return <fieldset className="space-y-2"><legend className="text-sm font-bold">Model sinh quiz</legend>
  {query.isLoading&&<p>Đang tải model…</p>}{query.error&&<p role="alert">Không tải được danh mục model: {query.error.message}</p>}
  <div className="max-h-56 space-y-2 overflow-y-auto rounded border p-2">{query.data?.map(m=><label key={m.id} title={m.trainingDescription} className={`flex cursor-pointer items-start gap-2 rounded border p-2 text-sm ${m.id===value?'border-red-300 bg-red-50':''}`}><input type="radio" name="quiz-model" aria-label={m.label} checked={value===m.id} onChange={()=>onChange(m.id)}/><span className="min-w-0 break-words">{m.label}{m.runtimeStatus!=='AVAILABLE'&&<small className="ml-2 text-amber-800">Chưa sẵn sàng · vẫn lưu lỗi yêu cầu</small>}</span></label>)}</div>
  {selected&&<p className="break-words rounded bg-slate-50 p-2 text-xs">{selected.trainingDescription}</p>}
  <p className="text-xs text-slate-500">Rê chuột lên tên để xem CPT/SFT. Mọi đầu ra, kể cả lỗi hoặc null, được lưu và hiển thị.</p>
 </fieldset>;
}
