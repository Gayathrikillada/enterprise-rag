from pathlib import Path

from docling.document_converter import DocumentConverter
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. Find all PDFs
# ==========================================

DATA_DIR = Path("data")

pdf_files = list(DATA_DIR.rglob("*.pdf"))

print(f"Found {len(pdf_files)} PDF files")


# ==========================================
# 2. Create Docling converter
# ==========================================

converter = DocumentConverter()


# ==========================================
# 3. Create text splitter
# ==========================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)


# ==========================================
# 4. Process PDFs
# ==========================================

all_chunks = []

for pdf_file in pdf_files:

    print(f"\nProcessing: {pdf_file}")

    # Read PDF
    result = converter.convert(str(pdf_file))

    # Convert to Markdown
    text = result.document.export_to_markdown()

    # Split text
    chunks = splitter.split_text(text)

    # Get department from folder name
    department = pdf_file.parent.name

    # Save chunks
    for chunk in chunks:

        all_chunks.append({
            "text": chunk,
            "department": department,
            "source": pdf_file.name
        })

    print(f"Created {len(chunks)} chunks")


# ==========================================
# 5. Summary
# ==========================================

print("\n================================")
print("INGESTION COMPLETE")
print("================================")

print("PDF files:", len(pdf_files))
print("Total chunks:", len(all_chunks))


# ==========================================
# 6. Display sample chunks
# ==========================================

for i, chunk in enumerate(all_chunks[:5]):

    print(f"\n--- CHUNK {i + 1} ---")

    print("Department:", chunk["department"])
    print("Source:", chunk["source"])

    print("Text:")
    print(chunk["text"][:300])