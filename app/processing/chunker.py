def chunk_text(text, chunk_size=800, overlap=120):
    """Split text into overlapping chunks."""
    text = " ".join(text.split())

    if not text:
        return []

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Prefer ending at a word boundary.
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def chunk_documents(documents, chunk_size=800, overlap=120):
    """Chunk documents while preserving source metadata."""
    all_chunks = []

    for document in documents:
        chunks = chunk_text(
            document["text"],
            chunk_size=chunk_size,
            overlap=overlap
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "text": chunk,
                "metadata": {
                    "doc_id": document["doc_id"],
                    "file_name": document["file_name"],
                    "source": document["source"],
                    "chunk_id": index
                }
            })

    print(f"Created {len(all_chunks)} chunks from {len(documents)} documents.")

    return all_chunks
