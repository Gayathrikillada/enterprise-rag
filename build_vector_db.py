from pathlib import Path

from docling.document_converter import DocumentConverter
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


# ==========================================
# SETTINGS
# ==========================================

DATA_DIR = Path("data")

COLLECTION_NAME = "company_documents"

QDRANT_PATH = "./qdrant_data"


# ==========================================
# 1. Find PDFs
# ==========================================

pdf_files = list(DATA_DIR.rglob("*.pdf"))

print(f"Found {len(pdf_files)} PDF files")


# ==========================================
# 2. Docling
# ==========================================

converter = DocumentConverter()


# ==========================================
# 3. Chunking
# ==========================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)


# ==========================================
# 4. Embedding model
# ==========================================

print("\nLoading embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Embedding model loaded!")


# ==========================================
# 5. Qdrant
# ==========================================

client = QdrantClient(
    path=QDRANT_PATH
)


# ==========================================
# 6. Create collection
# ==========================================

vector_size = embedding_model.get_sentence_embedding_dimension()

print("Embedding size:", vector_size)


if client.collection_exists(COLLECTION_NAME):

    print("Collection already exists.")

else:

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=vector_size,
            distance=Distance.COSINE
        )
    )

    print("Qdrant collection created!")


# ==========================================
# 7. Process documents
# ==========================================

points = []

point_id = 0


for pdf_file in pdf_files:

    print(f"\nProcessing: {pdf_file}")

    result = converter.convert(str(pdf_file))

    text = result.document.export_to_markdown()

    chunks = splitter.split_text(text)

    department = pdf_file.parent.name

    for chunk in chunks:

        # Create embedding
        vector = embedding_model.encode(
            chunk
        ).tolist()

        points.append(
            PointStruct(
                id=point_id,

                vector=vector,

                payload={
                    "text": chunk,
                    "department": department,
                    "source": pdf_file.name
                }
            )
        )

        point_id += 1

    print(f"Created {len(chunks)} chunks")


# ==========================================
# 8. Insert into Qdrant
# ==========================================

print("\nUploading vectors to Qdrant...")

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)


print("\n================================")
print("VECTOR DATABASE READY")
print("================================")
print("Documents:", len(pdf_files))
print("Vectors:", len(points))
print("Collection:", COLLECTION_NAME)