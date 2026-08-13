from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


# ==========================================
# SETTINGS
# ==========================================

COLLECTION_NAME = "company_documents"

QDRANT_PATH = "./qdrant_data"


# ==========================================
# Load embedding model
# ==========================================

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded!")


# ==========================================
# Connect to Qdrant
# ==========================================

client = QdrantClient(
    path=QDRANT_PATH
)


# ==========================================
# Search function
# ==========================================

def search_documents(question, limit=3):

    # Convert question into vector
    question_vector = model.encode(
        question
    ).tolist()

    # Search Qdrant
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_vector,
        limit=limit
    ).points

    return results


# ==========================================
# Ask a question
# ==========================================

question = input("\nAsk a question: ")

results = search_documents(question)


print("\n==============================")
print("SEARCH RESULTS")
print("==============================")


for i, result in enumerate(results):

    print(f"\n--- RESULT {i + 1} ---")

    print("Department:", result.payload["department"])

    print("Source:", result.payload["source"])

    print("\nText:")

    print(result.payload["text"])