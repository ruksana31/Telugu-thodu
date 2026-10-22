import { useState } from "react";
import { summarize } from "../services/api";
import type { SummaryResponse } from "../types";

export default function SummarizePanel({ grade }: { grade: number }) {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<SummaryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function run() {
    if (!file || loading) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await summarize(grade, file));
    } catch {
      setError("ఏదో తప్పు జరిగింది. మళ్ళీ ప్రయత్నించు.");
    }
    setLoading(false);
  }

  return (
    <main className="chat">
      <p className="hint">పాఠ్యపుస్తకం పేజీ ఫోటో లేదా PDF అప్‌లోడ్ చేయి</p>
      <input
        type="file"
        accept="image/png,image/jpeg,application/pdf"
        onChange={(e) => {
          setFile(e.target.files?.[0] ?? null);
          setResult(null);
        }}
      />
      <button className="primary" onClick={run} disabled={!file || loading}>
        {loading ? "చదువుతున్నాను…" : "సారాంశం చెప్పు"}
      </button>

      {error && <div className="bubble bot">{error}</div>}

      {result && (
        <div className="card">
          <h3>సారాంశం</h3>
          <p>{result.summary}</p>
          {result.key_points.length > 0 && (
            <>
              <h3>ముఖ్యాంశాలు</h3>
              <ul>
                {result.key_points.map((p, i) => (
                  <li key={i}>{p}</li>
                ))}
              </ul>
            </>
          )}
          {result.vocabulary_list.length > 0 && (
            <>
              <h3>పదాలు – అర్థాలు</h3>
              <ul>
                {result.vocabulary_list.map((v, i) => (
                  <li key={i}>
                    <b>{v.word}</b>: {v.meaning}
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </main>
  );
}