import requests

OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text:latest"


def get_embedding(text):
    """Convert text into a numerical embedding using Ollama."""
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBEDDING_MODEL,
            "prompt": text
        },
        timeout=120
    )

    response.raise_for_status()

    embedding = response.json()["embedding"]

    return embedding


def embed_documents(chunks):
    """Generate embeddings for all document chunks."""
    embedded_chunks = []

    for index, chunk in enumerate(chunks):
        try:
            vector = get_embedding(chunk["text"])

            embedded_chunks.append({
                "text": chunk["text"],
                "metadata": chunk["metadata"],
                "embedding": vector
            })

            print(f"Embedded {index + 1}/{len(chunks)}")

        except Exception as error:
            print(f"Embedding failed for chunk {index}: {error}")

    print(f"\nSuccessfully embedded {len(embedded_chunks)} chunks.")

    return embedded_chunks
