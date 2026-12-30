from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path):
    try:
        reader = PdfReader(str(file_path))
        pages = []

        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)

        return "\n".join(pages)

    except Exception as error:
        print(f"Could not read PDF {file_path.name}: {error}")
        return ""


def load_txt(file_path):
    for encoding in ("utf-8", "latin-1"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    return ""


def load_document(file_path):
    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        content = load_pdf(file_path)
    elif extension == ".txt":
        content = load_txt(file_path)
    else:
        return None

    content = content.strip()

    if not content:
        print(f"Skipping empty or unreadable file: {file_path.name}")
        return None

    # Our downloaded filenames follow: GoogleDriveID_original_name
    doc_id, separator, original_name = file_path.name.partition("_")

    if separator and len(doc_id) > 20:
        file_name = original_name
    else:
        doc_id = file_path.stem
        file_name = file_path.name

    return {
        "doc_id": doc_id,
        "file_name": file_name,
        "text": content,
        "source": "gdrive"
    }


def load_all_documents(directory="data/documents"):
    directory = Path(directory)
    documents = []

    for file_path in directory.iterdir():
        if not file_path.is_file():
            continue

        document = load_document(file_path)

        if document:
            documents.append(document)

    print(f"\nSuccessfully loaded {len(documents)} documents.")
    return documents
