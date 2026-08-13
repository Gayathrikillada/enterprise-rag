import os

from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


# Load environment variables
load_dotenv()


# -----------------------------
# 1. Connect to Groq
# -----------------------------

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# -----------------------------
# 2. Load embedding model
# -----------------------------

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# -----------------------------
# 3. Connect to Qdrant
# -----------------------------

qdrant_client = QdrantClient(
    path="qdrant_data"
)

collection_name = "company_documents"


# -----------------------------
# 4. Ask the user
# -----------------------------

question = input("Ask a question: ")


# -----------------------------
# 5. Convert question to vector
# -----------------------------

question_vector = embedding_model.encode(
    question
).tolist()


# -----------------------------
# 6. Search Qdrant
# -----------------------------

results = qdrant_client.query_points(
    collection_name=collection_name,
    query=question_vector,
    limit=2
).points


# -----------------------------
# 7. Extract relevant text
# -----------------------------

context = "\n\n".join(
    result.payload["text"]
    for result in results
)


# -----------------------------
# 8. Create prompt
# -----------------------------

prompt = f"""
You are a company internal assistant.

Answer the question using ONLY the information
provided in the context.

If the answer cannot be found in the context,
say:

"I don't have that information in the company documents."

Context:
{context}

Question:
{question}
"""


# -----------------------------
# 9. Ask Llama
# -----------------------------

response = groq_client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0
)


# -----------------------------
# 10. Display answer
# -----------------------------

print("\nAI:", response.choices[0].message.content)