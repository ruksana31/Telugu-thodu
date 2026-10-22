import { useEffect, useRef, useState } from "react";
import GradeSelector from "./components/GradeSelector";
import AnswerCard from "./components/AnswerCard";
import SummarizePanel from "./components/SummarizePanel";
import { explain } from "./services/api";
import type { Message } from "./types";

const STARTERS = [
  "రాణి శంకరమ్మ ఎవరు?",
  "సంధి అంటే ఏమిటి?",
  "ఈ పద్యం భావం చెప్పు",
];

export default function App() {
  const [tab, setTab] = useState<"ask" | "summarize">("ask");
  const [grade, setGrade] = useState(7);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function send(text?: string) {
    const q = (text ?? input).trim();
    if (!q || loading) return;
    setInput("");
    setLoading(true);
    setMessages((m) => [...m, { id: Date.now(), role: "student", text: q }]);
    try {
      const res = await explain(grade, q);
      setMessages((m) => [...m, { id: Date.now() + 1, role: "bot", response: res }]);
    } catch {
      setMessages((m) => [
        ...m,
        { id: Date.now() + 1, role: "bot", text: "ఏదో తప్పు జరిగింది. మళ్ళీ ప్రయత్నించు." },
      ]);
    }
    setLoading(false);
  }

  return (
    <div className="app">
      <header>
        <h1>తెలుగు తోడు</h1>
        <p className="tagline">నీ తెలుగు పాఠాలకు తోడు</p>
        <GradeSelector grade={grade} onChange={setGrade} />
      </header>

      <div className="tabs">
        <button
          className={tab === "ask" ? "tab active" : "tab"}
          onClick={() => setTab("ask")}
        >
          ప్రశ్న అడుగు
        </button>
        <button
          className={tab === "summarize" ? "tab active" : "tab"}
          onClick={() => setTab("summarize")}
        >
          సారాంశం
        </button>
      </div>

      {tab === "summarize" ? (
        <SummarizePanel grade={grade} />
      ) : (
        <>
          <main className="chat">
            {messages.length === 0 && (
              <div className="welcome">
                <h2>ఏ పాఠం గురించి తెలుసుకోవాలి?</h2>
                <div className="chips">
                  {STARTERS.map((s) => (
                    <button key={s} className="chip" onClick={() => send(s)}>
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m) =>
              m.role === "student" ? (
                <div key={m.id} className="bubble student">{m.text}</div>
              ) : m.response ? (
                <AnswerCard key={m.id} data={m.response} />
              ) : (
                <div key={m.id} className="bubble bot">{m.text}</div>
              )
            )}
            {loading && <div className="bubble bot">ఆలోచిస్తున్నాను…</div>}
            <div ref={bottomRef} />
          </main>

          <footer>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder="ఇక్కడ ప్రశ్న రాయి…"
            />
            <button onClick={() => send()}>పంపు</button>
          </footer>
        </>
      )}
    </div>
  );
}
