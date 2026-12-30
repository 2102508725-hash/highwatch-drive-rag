# Highwatch Drive RAG

A personal AI assistant that connects to Google Drive, processes documents, and answers questions using retrieved document content.

## Overview

Highwatch Drive RAG is a Retrieval-Augmented Generation (RAG) application built with Python and FastAPI. It allows users to sync supported documents from a specific Google Drive folder and ask natural-language questions about their contents.

The application retrieves relevant document chunks using vector similarity search and generates answers using a locally running LLM.

## Features

- Google Drive OAuth integration.
- Syncs supported PDF, TXT, and Google Docs files from a configured Drive folder.
- Extracts and cleans document text.
- Splits documents into overlapping chunks.
- Generates embeddings using Ollama and Nomic Embed Text.
- Stores and searches vectors using FAISS.
- Generates grounded answers using Llama 3.2.
- Returns document names and chunk-level source metadata.
- Includes basic prompt-injection filtering.
- Provides REST API endpoints through FastAPI.

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| API | FastAPI |
| Drive Integration | Google Drive API |
| Authentication | Google OAuth 2.0 |
| Embeddings | Ollama - nomic-embed-text |
| LLM | Ollama - llama3.2:3b |
| Vector Database | FAISS |
| Document Processing | pypdf |
| API Testing | Swagger UI |

## Architecture

```text
Google Drive
     |
     v
Google Drive Connector
     |
     v
Document Loader
     |
     v
Text Cleaning and Chunking
     |
     v
Embedding Generation
     |
     v
FAISS Vector Store
     |
     v
User Question
     |
     v
Query Embedding and Similarity Search
     |
     v
Retrieved Document Context
     |
     v
LLM Answer Generation
     |
     v
Answer with Sources
