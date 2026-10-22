import os
import time

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Google's embeddings page lists gemini-embedding-2 as the latest model and
# gemini-embedding-001 as another option. Change it in .env if you like.
EMBED_MODEL = os.environ.get("EMBED_MODEL", "gemini-embedding-001")
DIM = 768


def embed(texts: list[str], task_type: str) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 50):
        res = _client.models.embed_content(
            model=EMBED_MODEL,
            contents=texts[i : i + 50],
            config=types.EmbedContentConfig(
                task_type=task_type, output_dimensionality=DIM
            ),
        )
        vectors += [e.values for e in res.embeddings]
        if len(texts) > 50:
            time.sleep(1)  # be gentle with rate limits
    arr = np.array(vectors, dtype=np.float32)
    arr /= np.linalg.norm(arr, axis=1, keepdims=True)  # normalise for cosine
    return arr