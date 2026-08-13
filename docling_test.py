from docling.document_converter import DocumentConverter

# PDF we want to read
file_path = "data/hr/leave_policy.pdf"

# Create Docling converter
converter = DocumentConverter()

# Read the PDF
result = converter.convert(file_path)

# Convert the document into Markdown/text
text = result.document.export_to_markdown()

print("===== DOCUMENT CONTENT =====")
print(text)