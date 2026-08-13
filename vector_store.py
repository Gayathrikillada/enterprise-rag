from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Create local Qdrant database
client = QdrantClient(path="qdrant_data")

collection_name = "company_documents"

# Create collection
client.create_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(
        size=384,
        distance=Distance.COSINE
    )
)

# Example company information
texts = [
    "Employees are entitled to 24 days of annual leave per year.",
    "Employees can take up to 12 consecutive days of annual leave with manager approval.",
    "Sick leave is available for 10 days per year.",
]

# Convert text into embeddings
vectors = model.encode(texts)

# Store them in Qdrant
points = []

for i, (text, vector) in enumerate(zip(texts, vectors)):
    points.append(
        PointStruct(
            id=i,
            vector=vector.tolist(),
            payload={
                "text": text,
                "department": "HR"
            }
        )
    )

client.upsert(
    collection_name=collection_name,
    points=points
)

print("Documents successfully stored in Qdrant!")