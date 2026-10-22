import type { ExplainResponse, SummaryResponse } from "../types";
const BASE = "http://localhost:8000";

export async function explain(
  grade: number,
  query: string
): Promise<ExplainResponse> {
  const res = await fetch(`${BASE}/api/v1/explain`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ grade, query }),
  });
  if (!res.ok) throw new Error(`Server error ${res.status}`);
  return res.json();
}
export async function summarize(
  grade: number,
  file: File
): Promise<SummaryResponse> {
  const form = new FormData();
  form.append("grade", String(grade));
  form.append("file", file);
  const res = await fetch(`${BASE}/api/v1/summarize`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(`Server error ${res.status}`);
  return res.json();
}