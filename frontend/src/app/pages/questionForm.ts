import type { CognitiveLevel, Question, QuestionType } from "../../api/bkquiz";

export interface QuestionFormState {
  type: QuestionType;
  prompt: string;
  explanation: string;
  points: string;
  cognitiveLevel: CognitiveLevel;
  options: string[];
  correct: number[];
  answers: string;
}

export function questionToFormState(question: Question): QuestionFormState {
  return {
    type: "SINGLE_CHOICE",
    prompt: question.prompt,
    explanation: question.explanation ?? "",
    points: String(question.points),
    cognitiveLevel: question.cognitiveLevel,
    options: Array.from({ length: 4 }, (_, index) => question.options[index]?.text ?? ""),
    correct: question.options.flatMap((option, index) => option.correct ? [index] : []),
    answers: question.acceptedAnswers.join("\n"),
  };
}

export function questionFormToRequest(form: QuestionFormState) {
  const selected = form.correct[0] ?? -1;
  if (form.type !== "SINGLE_CHOICE" || form.options.length !== 4
      || form.correct.length !== 1 || !Number.isInteger(selected)
      || selected < 0 || selected > 3) {
    throw new Error("Câu hỏi phải có đúng 4 lựa chọn và một đáp án đúng.");
  }
  const normalized = form.options.map((text) => text.trim().toLocaleLowerCase());
  if (normalized.some((text) => !text) || new Set(normalized).size !== 4) {
    throw new Error("Bốn lựa chọn phải có nội dung và không được trùng nhau.");
  }
  return {
    type: form.type,
    prompt: form.prompt.trim(),
    explanation: form.explanation.trim() || null,
    points: Number(form.points),
    cognitiveLevel: form.cognitiveLevel,
    complexityProfile: null,
    sourceChunkId: null,
    options: form.options.map((text, index) => ({
      text: text.trim(),
      correct: form.correct.includes(index),
    })),
    acceptedAnswers: [],
  };
}
