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


def load_document(file_path, drive_metadata=None):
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

    if drive_metadata:
        doc_id = drive_metadata["doc_id"]
        file_name = drive_metadata["file_name"]
    else:
        doc_id = file_path.stem
        file_name = file_path.name

    return {
        "doc_id": doc_id,
        "file_name": file_name,
        "text": content,
        "source": "gdrive"
    }


def load_all_documents(directory="data/documents", drive_metadata=None):
    directory = Path(directory)
    documents = []

    metadata_by_path = {}

    for item in drive_metadata or []:
        local_path = Path(item["local_path"]).resolve()
        metadata_by_path[local_path] = item

    for file_path in directory.iterdir():
        if not file_path.is_file():
            continue

        metadata = metadata_by_path.get(file_path.resolve())
        document = load_document(file_path, metadata)

        if document:
            documents.append(document)

    print(f"\nSuccessfully loaded {len(documents)} documents.")
    return documents
