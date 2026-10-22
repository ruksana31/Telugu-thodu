import { useState } from "react";
import type { CheckQuestion } from "../types";

export default function QuizCard({ quiz }: { quiz: CheckQuestion }) {
  const [picked, setPicked] = useState<number | null>(null);
  const answered = picked !== null;
  const correct = picked === quiz.correct_index;

  return (
    <div className="quiz">
      <p className="quiz-q">{quiz.question}</p>
      {quiz.options.map((opt, i) => {
        let cls = "option";
        if (answered && i === quiz.correct_index) cls += " right";
        else if (answered && i === picked) cls += " wrong";
        return (
          <button
            key={i}
            className={cls}
            disabled={answered}
            onClick={() => setPicked(i)}
          >
            {opt}
          </button>
        );
      })}
      {answered && (
        <p className="feedback">
          {correct
            ? "✅ బాగా చెప్పావు!"
            : "❌ మళ్ళీ ప్రయత్నించు. సరైన సమాధానం పచ్చగా చూపించాను."}
        </p>
      )}
    </div>
  );
}