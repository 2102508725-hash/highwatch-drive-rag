from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.connectors.drive import sync_google_drive
from app.processing.document_loader import load_all_documents
from app.processing.chunker import chunk_documents
from app.embedding.embedder import embed_documents
from app.search.vector_store import build_vector_store
from app.answering import generate_answer


router = APIRouter()


class QuestionRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Highwatch Drive RAG"
    }


@router.post("/sync-drive")
def sync_drive():
    """Download, process, embed and index Drive documents."""

    try:
        downloaded = sync_google_drive()

        documents = load_all_documents(drive_metadata=downloaded)

        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No readable documents were found in Google Drive."
            )

        chunks = chunk_documents(documents)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No document chunks were created."
            )

        embedded_chunks = embed_documents(chunks)

        if not embedded_chunks:
            raise HTTPException(
                status_code=500,
                detail="Could not generate document embeddings."
            )

        build_vector_store(embedded_chunks)

        return {
            "status": "success",
            "drive_files_downloaded": len(downloaded),
            "documents_processed": len(documents),
            "chunks_created": len(chunks),
            "chunks_indexed": len(embedded_chunks)
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/ask")
def ask_question(request: QuestionRequest):
    """Answer a question using indexed Google Drive documents."""

    try:
        result = generate_answer(
            question=request.question,
            top_k=request.top_k
        )

        return {
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except FileNotFoundError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
