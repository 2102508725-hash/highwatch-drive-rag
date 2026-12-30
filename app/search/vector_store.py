import json
from pathlib import Path

import faiss
import numpy as np


INDEX_DIR = Path("data/index")
INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "chunks.json"


def build_vector_store(embedded_chunks):
    """Build and persist a FAISS cosine-similarity index."""

    if not embedded_chunks:
        raise ValueError("No embedded chunks provided.")

    vectors = np.array(
        [chunk["embedding"] for chunk in embedded_chunks],
        dtype="float32"
    )

    # Normalize vectors so inner product becomes cosine similarity.
    faiss.normalize_L2(vectors)

    dimension = vectors.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(vectors)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(INDEX_PATH))

    # Store text and metadata separately from the vectors.
    stored_chunks = [
        {
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        }
        for chunk in embedded_chunks
    ]

    with METADATA_PATH.open("w", encoding="utf-8") as file:
        json.dump(stored_chunks, file, ensure_ascii=False, indent=2)

    print(f"FAISS index created with {index.ntotal} vectors.")

    return index


def load_vector_store():
    """Load the saved FAISS index and chunk metadata."""

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Vector database not found. Run sync first."
        )

    index = faiss.read_index(str(INDEX_PATH))

    with METADATA_PATH.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    return index, chunks


def search_vectors(query_embedding, top_k=5):
    """Retrieve the most relevant document chunks."""

    index, chunks = load_vector_store()

    query_vector = np.array(
        [query_embedding],
        dtype="float32"
    )

    faiss.normalize_L2(query_vector)

    k = min(top_k, index.ntotal)

    if k == 0:
        return []

    scores, indices = index.search(query_vector, k)

    results = []

    for score, position in zip(scores[0], indices[0]):
        if position == -1:
            continue

        results.append({
            "text": chunks[position]["text"],
            "metadata": chunks[position]["metadata"],
            "score": float(score)
        })

    return results
