import type { ExplainResponse } from "../types";
import QuizCard from "./QuizCard";

export default function AnswerCard({ data }: { data: ExplainResponse }) {
  return (
    <div className="card">
      <p>{data.explanation}</p>
      <div className="sources">
  {data.from_textbook
    ? `📖 ${data.sources.map((s) => s.lesson_name).join(", ")}`
    : "ℹ️ పాఠ్యపుస్తకంలో లేదు, సాధారణ సమాధానం"}
</div>
      <QuizCard quiz={data.check_question} />
    </div>
  );
}