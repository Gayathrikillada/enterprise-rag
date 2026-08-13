from docling.document_converter import DocumentConverter
from langchain_text_splitters import RecursiveCharacterTextSplitter

file_path = "data/hr/leave_policy.pdf"

# 1. Convert PDF using Docling
converter = DocumentConverter()

result = converter.convert(file_path)

text = result.document.export_to_markdown()

# 2. Split text into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = text_splitter.split_text(text)

print("Number of chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\n--- CHUNK {i + 1} ---")
    print(chunk)