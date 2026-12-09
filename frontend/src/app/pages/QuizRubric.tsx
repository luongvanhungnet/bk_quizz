import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router";
import type { Question } from "../../api/bkquiz";
import { apiClient } from "../../api/runtime";
import { Button } from "../components/ui";

type Scores = Record<string, Record<string, number>>;
type Criterion = { key: string; label: string; max: number; weight: number; guidance: string };
type Review = { revision: string; version: number; scores: Scores; questions: Question[]; finalScore: number | null; finalizedAt: string | null };
type View = {
  title: string; topicId: string; revision: string; rubricVersion: string;
  criteria: Criterion[]; questions: Question[]; unavailableReason: string | null;
  review: Review | null; previousFinal: Review | null;
};

const formatScore = (value: number) => value.toLocaleString("vi-VN", {
  minimumFractionDigits: 2, maximumFractionDigits: 2,
});

function questionScore(criteria: Criterion[], scores: Record<string, number>) {
  if (!criteria.every(({ key }) => scores[key] !== undefined)) return null;
  return criteria.reduce((sum, c) => sum + (scores[c.key] ?? 0) * c.weight / c.max, 0);
}

export default function QuizRubric() {
  const { quizId } = useParams();
  const path = `/quizzes/${quizId}/rubric`;
  const query = useQuery({
    queryKey: ["quiz-rubric", quizId],
    queryFn: () => apiClient.request<View>(path),
    enabled: Boolean(quizId),
    refetchOnWindowFocus: false,
  });
  if (query.isPending) return <p role="status">Đang tải phiếu chấm…</p>;
  if (!query.data || query.error) return <p role="alert">{query.error?.message ?? "Không tìm thấy quiz."}</p>;
  return <RubricForm key={quizId} initialView={query.data} path={path} reload={async () => {
    const result = await query.refetch({ throwOnError: true });
    return result.data!;
  }} quizId={quizId!} />;
}

function RubricForm({ initialView, path, reload, quizId }: {
  initialView: View; path: string; reload: () => Promise<View>; quizId: string;
}) {
  const [view, setView] = useState(initialView);
  const [scores, setScores] = useState<Scores>(initialView.review?.scores ?? {});
  const [message, setMessage] = useState("");
  const finalized = Boolean(view.review?.finalizedAt);
  const disabled = finalized || Boolean(view.unavailableReason);
  const completed = view.questions.filter(q => questionScore(view.criteria, scores[q.id] ?? {}) !== null).length;
  const save = useMutation({
    mutationFn: (finalize: boolean) => apiClient.request<View>(path + (finalize ? "/finalize" : ""), {
      method: finalize ? "POST" : "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ revision: view.revision, version: view.review?.version ?? 0, scores }),
    }),
    onSuccess: (next) => {
      setView(next);
      setScores(next.review?.scores ?? {});
      setMessage(next.review?.finalizedAt ? "Đã chốt đánh giá." : "Đã lưu bản nháp.");
    },
  });
  function setPoint(id: string, key: string, value: string) {
    setScores(previous => {
      const row = { ...previous[id] };
      if (value === "") delete row[key];
      else row[key] = Number(value);
      return { ...previous, [id]: row };
    });
    setMessage("");
  }
  return <main className="mx-auto max-w-4xl space-y-5 px-4 py-6">
    <Link className="text-red-700 underline" to={`/workspace/${view.topicId}?quiz=${quizId}`}>Quay lại quiz</Link>
    <header className="space-y-1">
      <h1 className="text-2xl font-bold">Chấm theo rubric · {view.title}</h1>
      <p>Rubric {view.rubricVersion} · Đã chấm đủ {completed}/{view.questions.length} câu</p>
      {view.review?.finalScore != null && <p className="font-bold">Điểm đã chốt {formatScore(view.review.finalScore)}/100</p>}
    </header>
    {view.unavailableReason && <p role="status">{view.unavailableReason}</p>}
    {view.previousFinal && <details className="rounded border p-4">
      <summary>Đánh giá nội dung trước · {formatScore(view.previousFinal.finalScore!)}/100</summary>
      <p className="my-2">{new Date(view.previousFinal.finalizedAt!).toLocaleString("vi-VN")}</p>
      <ol className="list-decimal space-y-1 pl-5">{view.previousFinal.questions.map(q => {
        const points = questionScore(view.criteria, view.previousFinal!.scores[q.id] ?? {});
        return <li key={q.id}>{q.prompt} · {points === null ? "Chưa chấm" : `${formatScore(points)}/100`}</li>;
      })}</ol>
    </details>}
    {view.questions.map((q, index) => {
      const row = scores[q.id] ?? {};
      const points = questionScore(view.criteria, row);
      return <section key={q.id} className="space-y-3 rounded-lg border bg-white p-4">
        <h2 className="font-semibold">Câu {index + 1} · {points === null ? "Chưa chấm đủ" : `${formatScore(points)}/100`}</h2>
        <p className="whitespace-pre-wrap">{q.prompt}</p>
        {q.cognitiveLevel && <p className="text-sm text-slate-600">Mức nhận thức {q.cognitiveLevel}</p>}
        <ol className="list-[upper-alpha] pl-6">{q.options.map(option => <li key={option.id}>
          {option.text}{option.correct && <strong className="ml-2 text-green-800">Đáp án đánh dấu</strong>}
        </li>)}</ol>
        {q.explanation && <p className="whitespace-pre-wrap"><strong>Lời giải</strong> · {q.explanation}</p>}
        {q.citations.map((citation, i) => <blockquote className="border-l-2 pl-3 text-sm" key={i}>
          {citation.evidenceQuote}<footer>{citation.filename}</footer>
        </blockquote>)}
        <fieldset disabled={disabled || save.isPending} className="grid gap-3 sm:grid-cols-2">
          <legend className="mb-2 font-medium">Điểm từng tiêu chí</legend>
          {view.criteria.map(c => <fieldset className="min-w-0 space-y-2 rounded-md border p-3" key={c.key}>
            <legend className="px-1 text-sm font-medium">{c.label} ({c.weight}%)</legend>
            <div className="flex flex-wrap gap-2">
              {Array.from({ length: c.max + 1 }, (_, points) => (
                <label key={points} className="relative cursor-pointer">
                  <input type="radio" className="peer sr-only"
                    name={`rubric-${q.id}-${c.key}`}
                    value={points}
                    checked={row[c.key] === points}
                    onChange={event => setPoint(q.id, c.key, event.target.value)} />
                  <span className="flex min-h-10 min-w-10 items-center justify-center rounded-full border border-slate-300 px-2 text-sm
                    peer-checked:border-[#C8102E] peer-checked:bg-[#FDE7EA] peer-checked:font-semibold peer-checked:text-[#A00D24]
                    peer-focus-visible:ring-2 peer-focus-visible:ring-[#C8102E] peer-disabled:cursor-default">
                    {points}/{c.max}
                  </span>
                </label>
              ))}
            </div>
            <small className="block text-slate-600">{c.guidance}</small>
            {!disabled && row[c.key] !== undefined && (
              <button type="button" className="text-xs text-slate-700 underline"
                aria-label={`Bỏ điểm ${c.label}, câu ${index + 1}`}
                onClick={() => setPoint(q.id, c.key, "")}>Bỏ chọn</button>
            )}
          </fieldset>)}
        </fieldset>
      </section>;
    })}
    {save.error && <div role="alert" className="space-y-2">
      <p>{save.error.message}</p>
      <Button variant="outline" onClick={async () => {
        try {
          const next = await reload();
          setView(next);
          setScores(next.review?.scores ?? {});
          save.reset();
        } catch {
          setMessage("Không tải lại được phiếu chấm.");
        }
      }}>Tải lại phiếu chấm</Button>
    </div>}
    {message && <p role="status">{message}</p>}
    {!disabled && <div className="flex gap-3">
      <Button variant="outline" disabled={save.isPending} onClick={() => save.mutate(false)}>Lưu nháp</Button>
      <Button disabled={save.isPending || completed !== view.questions.length}
        onClick={() => {
          if (window.confirm("Chốt điểm cho phiên bản quiz này?")) save.mutate(true);
        }}>Chốt đánh giá</Button>
    </div>}
  </main>;
}
