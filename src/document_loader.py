import PyPDF2
import docx

def read_pdf(file_obj) -> str:
    reader = PyPDF2.PdfReader(file_obj)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)

def read_docx(file_obj) -> str:
    document = docx.Document(file_obj)
    return "\n".join([p.text for p in document.paragraphs])

def read_uploaded_file(uploaded_file) -> str:
    if uploaded_file is None:
        return ""

    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        return read_pdf(uploaded_file)
    if name.endswith(".docx"):
        return read_docx(uploaded_file)

    try:
        return uploaded_file.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""
