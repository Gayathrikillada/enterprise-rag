import os

from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

from rbac import can_access


# ==========================================
# LOAD ENVIRONMENT
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")


# ==========================================
# GROQ
# ==========================================

groq_client = Groq(
    api_key=api_key
)


# ==========================================
# EMBEDDING MODEL
# ==========================================

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# ==========================================
# QDRANT
# ==========================================

qdrant_client = QdrantClient(
    path="./qdrant_data"
)

COLLECTION_NAME = "company_documents"


# ==========================================
# RETRIEVE DOCUMENTS
# ==========================================

def retrieve_documents(question, role, limit=3):

    question_vector = embedding_model.encode(
        question
    ).tolist()

    results = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_vector,
        limit=10
    ).points

    authorized_results = []

    for result in results:

        department = result.payload["department"]

        if can_access(role, department):

            authorized_results.append(result)

        if len(authorized_results) >= limit:
            break

    return authorized_results


# ==========================================
# GENERATE ANSWER
# ==========================================

def generate_answer(question, documents):

    if not documents:
        return (
            "I don't have access to information "
            "that can answer this question."
        )

    context = "\n\n".join(
        [
            f"Source: {doc.payload['source']}\n"
            f"Department: {doc.payload['department']}\n"
            f"Content: {doc.payload['text']}"
            for doc in documents
        ]
    )

    prompt = f"""
You are an internal company assistant.

Answer the user's question ONLY using the
company documents provided below.

If the answer is not present in the documents,
say that you do not have enough information.

Do not invent information.

COMPANY DOCUMENTS:

{context}

USER QUESTION:

{question}
"""

    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful internal "
                    "company assistant."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0
    )

    return response.choices[0].message.content