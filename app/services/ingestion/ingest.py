from pypdf import PdfReader

def extract_text(file_path: str):
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() for page in reader.pages)
    else:
        with open(file_path) as f:
            return f.read()