import json
import os
import time

import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel
from pymongo import MongoClient

from app.embeddings import embed
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

load_dotenv()
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=45000),  # milliseconds
)
MODEL = os.environ["GEMINI_MODEL"]
col = MongoClient(os.environ["MONGO_URI"])["telugu_thodu"]["chunks"]

# Load all passages + vectors into memory once, grouped by class.
INDEX: dict[int, tuple[list[dict], np.ndarray]] = {}


def load_index():
    by_grade: dict[int, list[dict]] = {}
    for d in col.find({}, {"_id": 0}):
        by_grade.setdefault(d["grade"], []).append(d)
    for g, docs in by_grade.items():
        INDEX[g] = (docs, np.array([d["embedding"] for d in docs], dtype=np.float32))
    print("Loaded passages per class:", {g: len(v[0]) for g, v in INDEX.items()}, flush=True)


load_index()


def retrieve(grade: int, query: str, k: int = 4) -> list[dict]:
    if grade not in INDEX:
        return []
    docs, matrix = INDEX[grade]
    q = embed([query], "RETRIEVAL_QUERY")[0]
    scores = matrix @ q
    top = np.argsort(scores)[::-1][:k]
    return [docs[i] for i in top]


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExplainRequest(BaseModel):
    grade: int
    query: str


class CheckQuestion(BaseModel):
    question: str
    options: list[str]
    correct_index: int


class LLMOut(BaseModel):
    explanation: str
    used_chapter_ids: list[str]
    from_textbook: bool
    check_question: CheckQuestion


SYSTEM = """You are Telugu Thodu, a friendly Telugu teacher for school students.
Explain in simple, student-friendly Telugu suited to the student's class.
Keep the explanation short: at most 4 simple sentences.

You are given textbook context. Follow these rules:
1. If the context contains the answer, use it. Set from_textbook=true and list the
   chapter ids you used in used_chapter_ids.
2. If the context does NOT contain the answer, still help the student using your own
   knowledge of Telugu language, literature and grammar. Set from_textbook=false and
   used_chapter_ids=[].
3. Never invent textbook quotes or chapter references. If you are not sure about a
   poem's exact wording or meaning, say so honestly in simple Telugu instead of guessing.
4. Always add one multiple-choice check question (3 options) about your explanation.
Keep the check question and its options very short."""


@app.post("/api/v1/explain")
def explain(req: ExplainRequest):
    t0 = time.time()
    chunks = retrieve(req.grade, req.query)
    print(f"Retrieval took {time.time() - t0:.1f}s", flush=True)

    context = "\n\n".join(
        f'[{c["chapter_id"]}] ({c["lesson_name"]}, page {c["page"]})\n{c["text"]}'
        for c in chunks
    ) or "(no textbook content available for this class yet)"

    prompt = (
        f"Student's class: {req.grade}\n\n"
        f"Textbook context:\n{context}\n\n"
        f"Student question: {req.query}"
    )

    t1 = time.time()
    resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
            response_schema=LLMOut,
            max_output_tokens=2000,
            temperature=0.3,
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        ),
    )
    u = resp.usage_metadata
    print(
        f"Gemini took {time.time() - t1:.1f}s | tokens in={u.prompt_token_count} "
        f"out={u.candidates_token_count} thinking={u.thoughts_token_count}",
        flush=True,
    ) 
    out: LLMOut = resp.parsed

    # Sources come from OUR data, so the AI can't invent citations.
    sources = [
        {"lesson_name": c["lesson_name"], "chapter_id": c["chapter_id"]}
        for c in chunks
        if c["chapter_id"] in out.used_chapter_ids
    ]

    return {
        "explanation": out.explanation,
        "sources": sources,
        "from_textbook": out.from_textbook,
        "check_question": out.check_question.model_dump(),
    }

class VocabItem(BaseModel):
    word: str
    meaning: str


class SummaryOut(BaseModel):
    summary: str
    key_points: list[str]
    vocabulary_list: list[VocabItem]


SUMMARY_SYSTEM = """You are Telugu Thodu, a friendly Telugu teacher.
The student uploaded a page from a Telugu textbook. Read the page and answer in simple
Telugu suited to the student's class.
- summary: 2-3 simple sentences.
- key_points: 3-5 short points.
- vocabulary_list: up to 5 harder words from the page, each with a simple meaning.
Use only what is on the page. If the page is unreadable or has no Telugu text, say so in
simple Telugu in the summary and leave the lists empty."""

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_BYTES = 10 * 1024 * 1024  # 10 MB


@app.post("/api/v1/summarize")
def summarize(file: UploadFile = File(...), grade: int = Form(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Upload a JPG, PNG or PDF file.")
    data = file.file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is too large. Maximum 10 MB.")

    t0 = time.time()
    resp = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Part.from_bytes(data=data, mime_type=file.content_type),
            f"Student's class: {grade}. Summarise this textbook page.",
        ],
        config=types.GenerateContentConfig(
            system_instruction=SUMMARY_SYSTEM,
            response_mime_type="application/json",
            response_schema=SummaryOut,
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        ),
    )
    print(f"Summarize took {time.time() - t0:.1f}s", flush=True)
    return resp.parsed.model_dump()