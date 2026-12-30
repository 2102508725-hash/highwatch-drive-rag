from fastapi import FastAPI
from app.api.routes import router


app = FastAPI(
    title="Highwatch Drive RAG",
    description="A personal AI assistant that answers questions using Google Drive documents.",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Highwatch Drive RAG API",
        "docs": "/docs",
        "health": "/health"
    }
