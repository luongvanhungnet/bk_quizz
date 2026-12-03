import {useState} from 'react';
import {useQuery} from '@tanstack/react-query';
import {generationResultsApi} from '../../api/generationResults';
import {useAuth} from '../../auth/AuthProvider';
import {Button,Card} from '../components/ui';
import {MathMarkdown} from '../components/MathMarkdown';
import {Link} from 'react-router';

export function GenerationResultsPanel({quizId}:{quizId?:string}) {
 const {user}=useAuth();
 const [page,setPage]=useState(0);const [modelId,setModelId]=useState('');const [query,setQuery]=useState('');const [selected,setSelected]=useState<string>();
 const models=useQuery({queryKey:['quiz-model-catalog'],queryFn:generationResultsApi.models});
 const list=useQuery({queryKey:['quiz-generation-results',user?.id,quizId,page,modelId,query],queryFn:()=>generationResultsApi.list({...(quizId?{quizId}:{}),page,modelId,query}),refetchInterval:quizId?5000:false});
 const active=list.data?.items.find(x=>x.id===selected)?.id??list.data?.items[0]?.id;
 const detail=useQuery({queryKey:['quiz-generation-output',user?.id,active],queryFn:()=>generationResultsApi.detail(active!),enabled:Boolean(active)});
 return <section aria-label="Kết quả sinh quiz" className="space-y-4">
  <div className="flex flex-wrap items-center justify-between gap-3"><div><h2 className="text-xl font-bold">Toàn bộ kết quả sinh quiz</h2><p className="text-sm text-slate-600">Giữ nguyên đầu ra AI, kể cả lỗi định dạng, từ chối và kết quả chưa được duyệt.</p></div><Button variant="outline" onClick={()=>void list.refetch()}>Làm mới kết quả</Button></div>
  <div className="flex flex-wrap gap-3"><input aria-label="Tìm kết quả sinh" placeholder="Tìm tên hoặc artifact…" className="rounded border p-2" value={query} onChange={e=>{setQuery(e.target.value);setPage(0);}}/><select aria-label="Lọc model kết quả" className="max-w-full rounded border p-2" value={modelId} onChange={e=>{setModelId(e.target.value);setPage(0);}}><option value="">Tất cả model</option>{models.data?.map(m=><option key={m.id} value={m.id}>{m.label}</option>)}</select></div>
  {list.isLoading&&<p role="status">Đang tải kết quả…</p>}
  {(list.error||detail.error)&&<p role="alert">{String(list.error?.message??detail.error?.message)}</p>}
  <p className="text-sm">{list.data?.total??0} lượt sinh · Trang {page+1}</p>
  <div className="grid gap-4 lg:grid-cols-[minmax(220px,1fr)_minmax(0,3fr)]"><div className="space-y-2">{list.data?.items.map(item=><button key={item.id} onClick={()=>setSelected(item.id)} className={`block w-full rounded border p-3 text-left ${active===item.id?'border-red-400 bg-red-50':'bg-white'}`}><b className="block break-words">{item.title}</b><span className="block text-xs">{item.modelId} · {item.parseStatus} · {item.questionCount} câu đọc được</span><span className="block break-all text-xs text-slate-500">{item.origin}</span></button>)}{list.data?.total===0&&<p>Chưa có kết quả sinh.</p>}</div>
  {detail.data&&<Card className="min-w-0 space-y-4 p-4"><h3 className="font-bold">{detail.data.item.title}</h3>{detail.data.item.quizId&&detail.data.item.topicId&&<Link className="text-red-700 underline" to={`/workspace/${detail.data.item.topicId}?quiz=${detail.data.item.quizId}`}>Mở quiz trong BKQuiz</Link>}{detail.data.item.errorMessage&&<p className="rounded bg-red-50 p-3 text-red-800">{detail.data.item.errorMessage}</p>}
   <p className="text-xs text-amber-800">Đáp án dưới đây là nội dung AI trả về, chưa phải xác nhận đúng về kiến thức. Câu thiếu lựa chọn vẫn được giữ nguyên.</p>
   {detail.data.questions.map((q,i)=><article key={i} className="space-y-2 rounded border p-3"><MathMarkdown>{`${i+1}. ${q.prompt}`}</MathMarkdown><ol className="space-y-2">{q.options.map((o,j)=><li key={j} className="rounded bg-slate-50 p-2"><span className="mr-2">{String.fromCharCode(65+j)}.</span>{o.text}{o.correct===true&&<span className="ml-2 text-xs text-blue-700">AI đánh dấu đúng</span>}</li>)}</ol>{q.explanation&&<MathMarkdown>{q.explanation}</MathMarkdown>}</article>)}
   <div><h4 className="font-bold">Đầu ra AI nguyên văn</h4>{detail.data.raw===''?<p>Không nhận được nội dung AI. Xem lỗi của lượt yêu cầu ở trên.</p>:<pre className="max-h-[600px] overflow-auto whitespace-pre-wrap break-words rounded bg-slate-950 p-4 text-xs text-slate-100">{detail.data.raw}</pre>}</div>
  </Card>}</div>
  <div className="flex gap-2"><Button variant="outline" disabled={page===0} onClick={()=>setPage(p=>p-1)}>Trang trước</Button><Button variant="outline" disabled={!list.data||(page+1)*list.data.size>=list.data.total} onClick={()=>setPage(p=>p+1)}>Trang sau</Button></div>
 </section>;
}
