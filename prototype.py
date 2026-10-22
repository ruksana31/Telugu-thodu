import os
import json
from sentence_transformers import SentenceTransformer, util
from google import genai

# 1. Load sample textbook data
with open("data/sample_chapter.json", "r", encoding="utf-8") as f:
    passages = json.load(f)

texts = [p["text"] for p in passages]

# 2. Embed textbook passages using Hugging Face
print("Loading Hugging Face embedding model...")
embedder = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
passage_embeddings = embedder.encode(texts, convert_to_tensor=True)

# 3. User Query & Retrieval
query = "కిరణజన్య సంయోగ క్రియకు ఏమేమి అవసరం?"
print(f"\nUser Query: {query}")

query_embedding = embedder.encode(query, convert_to_tensor=True)
scores = util.cos_sim(query_embedding, passage_embeddings)[0]

# Pick top 2 most relevant passages instead of just 1
top_k = scores.topk(2)
retrieved_context = "\n".join([passages[idx]["text"] for idx in top_k.indices])

print("\n--- Retrieved Context from Textbook ---")
print(retrieved_context)

# 4. Generate Telugu Explanation using LLM
# Ensure GEMINI_API_KEY environment variable is set
client = genai.Client()

prompt = f"""
You are "Telugu Thodu", an encouraging Telugu learning companion for school students.
Answer the student's question clearly and simply in Telugu, strictly based on the provided textbook context.

Textbook Context:
{retrieved_context}

Student Question:
{query}

Format your output in Telugu as follows:
1. Explanation (simple and clear)
2. Follow-up quick check question to test understanding
"""

print("\n--- Generating Telugu Thodu Response ---")
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
)

print(response.text)