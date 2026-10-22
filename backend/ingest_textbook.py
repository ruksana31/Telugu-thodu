import httpx
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from google.genai.errors import ClientError
from pymongo import MongoClient
from pypdf import PdfReader

from app.embeddings import embed

load_dotenv()
col = MongoClient(os.environ["MONGO_URI"])["telugu_thodu"]["chunks"]
BOOKS = Path(__file__).parent / "books"
BATCH = 10


def split_text(text: str, max_len: int = 900) -> list[str]:
    pieces, cur = [], ""
    for line in text.split("\n"):
        if cur and len(cur) + len(line) > max_len:
            pieces.append(cur.strip())
            cur = ""
        cur += line + "\n"
    if cur.strip():
        pieces.append(cur.strip())
    return [p for p in pieces if len(p) >= 30]


def embed_with_retry(texts: list[str]):
    for attempt in range(8):
        try:
            return embed(texts, "RETRIEVAL_DOCUMENT")
        except ClientError as e:
            if e.code != 429:
                raise
            wait = 30 * (attempt + 1)
            print(f"  rate limited, waiting {wait}s...", flush=True)
            time.sleep(wait)
        except httpx.ConnectError:
            print("  no internet, waiting 20s...", flush=True)
            time.sleep(20)
    raise RuntimeError("Still failing. Check your internet and your quota at ai.dev/rate-limit")


files = sorted(BOOKS.glob("class*_*.pdf")) + sorted(BOOKS.glob("class*_*.txt"))
for f in files:
    grade = int(re.match(r"class(\d+)_", f.name).group(1))
    if f.suffix == ".pdf":
        pages = [p.extract_text() or "" for p in PdfReader(str(f)).pages]
    else:
        pages = [f.read_text(encoding="utf-8")]

    docs = []
    for page_no, page_text in enumerate(pages, start=1):
        for j, piece in enumerate(split_text(page_text), start=1):
            docs.append(
                {
                    "grade": grade,
                    "lesson_name": f.stem,
                    "chapter_id": f"class{grade}_p{page_no}_{j}",
                    "page": page_no,
                    "text": piece,
                }
            )
    if not docs:
        print(f"{f.name}: no text found, skipped")
        continue

    done = set(col.distinct("chapter_id", {"grade": grade, "lesson_name": f.stem}))
    todo = [d for d in docs if d["chapter_id"] not in done]
    print(f"{f.name}: {len(docs)} passages, {len(done)} stored, {len(todo)} to do", flush=True)

    for i in range(0, len(todo), BATCH):
        batch = todo[i : i + BATCH]
        vectors = embed_with_retry([d["text"] for d in batch])
        for d, v in zip(batch, vectors):
            d["embedding"] = v.tolist()
        col.insert_many(batch)
        print(f"  stored {min(i + BATCH, len(todo))}/{len(todo)}", flush=True)
        time.sleep(3)

print("done")