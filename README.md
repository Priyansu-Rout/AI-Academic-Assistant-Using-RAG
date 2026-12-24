# AI Academic Assistant

An AI-powered academic assistant for students, built using Retrieval-Augmented Generation (RAG). The application allows students to upload academic PDFs, ask questions about their documents, generate study materials, and receive answers grounded in their uploaded resources.

The project uses a modular monolith architecture with a React frontend, FastAPI backend, LangChain, Qdrant, and multiple LLM providers.

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [RAG Pipeline](#rag-pipeline)
- [LLM Providers](#llm-providers)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Running with Docker](#running-with-docker)
- [Running Locally](#running-locally)
- [API Endpoints](#api-endpoints)
- [Data Storage](#data-storage)
- [Security](#security)
- [Testing](#testing)
- [Implementation Roadmap](#implementation-roadmap)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)
- [License](#license)

## Project Overview

Students often use multiple tools to read textbooks, summarize research papers, prepare for examinations, and revise important concepts. AI Academic Assistant aims to combine these activities into a single application.

The assistant retrieves relevant passages from uploaded documents before generating an answer. This approach helps ground responses in academic material and enables page-level source references.

### Target Users

- B.Tech and university students
- Students preparing for examinations
- Students preparing for campus placements
- Learners working with textbooks, research papers, and technical documentation

### Project Scope

- Single-user application without login
- One global document library
- Local embedding generation
- Local or cloud-based LLM inference
- Persistent document and conversation storage
- Modular backend and separate frontend
- Docker-based deployment and local development

## Features

### 1. Dashboard

- Total uploaded documents
- Recent document uploads
- Recent conversations
- Quick access to academic tools
- LLM provider status

### 2. Document Management

- Upload academic PDF files
- View and manage the document library
- Detect duplicate documents
- Extract text with page metadata
- Track document processing status
- Delete documents and their associated vectors
- View document details and source pages

### 3. AI Chat

- Ask questions about uploaded documents
- Retrieve relevant document passages
- Stream generated responses
- Maintain persistent conversation history
- Display document names and page references
- Copy generated answers
- Render Markdown, tables, code blocks, and mathematical formulas
- Provide a fallback when the documents contain insufficient evidence

### 4. Academic Study Tools

- Document summarization
- Chapter and topic outlines
- Multiple-choice question generation
- Topic-based quizzes
- Flashcard generation
- Spaced repetition with Again, Hard, Good, and Easy ratings
- Flashcard review due counter
- Research paper reading and citation generation

### 5. LLM Provider Management

- Select Ollama, Groq, or Google Gemini
- Configure a model for the selected provider
- Test provider connections
- Store cloud API keys in encrypted form
- Use local embeddings regardless of the selected LLM provider

### 6. Placement Preparation

Planned supplementary tools include:

- Daily DSA practice tracking
- Aptitude preparation
- Placement preparation to-do list

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS, shadcn/ui |
| Routing | React Router |
| State Management | Zustand |
| Icons | Lucide React |
| Backend | Python 3.12, FastAPI |
| Package Management | uv |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Relational Database | SQLite |
| RAG Framework | LangChain |
| Vector Database | Qdrant |
| Embedding Model | all-MiniLM-L6-v2 |
| PDF Processing | PyPDF |
| Local LLM | Ollama |
| Cloud LLM | Groq, Google Gemini |
| Deployment | Docker, Docker Compose, Nginx |
| Testing | Pytest |

## System Architecture

The application follows a modular monolith architecture. Backend modules are separated by responsibility while running within a single FastAPI application.

```mermaid
flowchart TB
    U[User] --> UI[React + TypeScript Frontend]
    UI --> API[FastAPI REST API]

    subgraph Backend[Application Services]
        API --> DS[Document Service]
        API --> CS[Chat Service]
        API --> AS[Academic Tools]
        API --> PM[Provider Manager]
    end

    subgraph RAG[RAG Pipeline]
        DS --> PDF[PDF Loader]
        PDF --> CH[Text Cleaning and Chunking]
        CH --> EM[Local Embedding Service]
        EM --> QD[(Qdrant)]
        CS --> RET[Retriever]
        RET --> QD
        RET --> PB[Prompt Builder]
        PB --> PM
        AS --> RET
    end

    PM --> OL[Ollama]
    PM --> GR[Groq]
    PM --> GE[Gemini]

    DS --> FS[(PDF Storage)]
    DS --> DB[(SQLite)]
    CS --> DB
    PM --> DB
```

### Architectural Principles

- Separation of concerns
- Reusable services
- Provider-independent LLM integration
- Persistent local storage
- Page-aware document retrieval
- API-first communication
- Independent frontend and backend development

## Project Structure

The following is the intended project structure. Modules will be added as implementation progresses.

```text
AI-Academic-Assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── health.py
│   │   │   ├── documents.py
│   │   │   ├── chat.py
│   │   │   ├── providers.py
│   │   │   └── academic_tools.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── logging.py
│   │   │
│   │   ├── database/
│   │   │   ├── session.py
│   │   │   └── models/
│   │   │
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── providers/
│   │   ├── rag/
│   │   │   ├── loader.py
│   │   │   ├── chunker.py
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   ├── retriever.py
│   │   │   └── prompts.py
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   │   └── ui/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── stores/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── main.tsx
│   │
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
│
├── infrastructure/
│   └── nginx/
│       └── default.conf
│
├── storage/
│   ├── documents/
│   └── database/
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
├── docker-compose.yml
└── README.md
```

## RAG Pipeline

### Document Ingestion

1. Upload a PDF document.
2. Validate the file and check for duplicates.
3. Extract text page by page using PyPDF.
4. Clean unnecessary whitespace and extraction artifacts.
5. Split text into overlapping chunks.
6. Generate embeddings locally.
7. Store vectors and metadata in Qdrant.
8. Save document information in SQLite.
9. Mark the document as ready after successful processing.

### Chunking Configuration

| Parameter | Default |
|---|---|
| Chunk size | 800 characters |
| Chunk overlap | 150 characters |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimensions | 384 |
| Vector database | Qdrant |
| Retrieval | Similarity search |

### Chunk Metadata

Each stored chunk should include metadata similar to the following:

```json
{
  "document_id": "document-uuid",
  "chunk_id": "chunk-uuid",
  "filename": "machine_learning.pdf",
  "page_number": 12,
  "chunk_index": 4,
  "text": "Machine learning is a method..."
}
```

### Question Answering

1. Receive the user's question.
2. Generate the question embedding.
3. Retrieve relevant chunks from Qdrant.
4. Build a prompt using the retrieved context.
5. Send the prompt to the selected LLM provider.
6. Stream the generated response.
7. Return source references with document and page information.
8. Save the conversation in SQLite.

If the retrieved context does not contain enough evidence, the assistant should clearly state that the answer cannot be found in the uploaded documents.

## LLM Providers

| Provider | Deployment | API Key Required |
|---|---|---|
| Ollama | Local | No |
| Groq | Cloud | Yes |
| Google Gemini | Cloud | Yes |

### Provider Configuration

On first launch, the application is intended to allow the user to:

1. Select an LLM provider.
2. Enter an API key if a cloud provider is selected.
3. Test the connection.
4. Select an available model.
5. Save the configuration.

The backend uses a common provider interface so that the chat and academic services do not depend on a specific LLM vendor.

### Local Embeddings

The project uses the following sentence-transformers model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Embeddings are generated locally, even when Groq or Gemini is selected. The embedding model is downloaded on first use and cached for subsequent runs.

## Prerequisites

### Docker Deployment

- Docker Desktop
- Docker Compose
- Ollama, if using local LLM inference

### Local Development

- Python 3.12
- uv
- Node.js and npm
- Qdrant server
- Ollama, if using local LLM inference
- Git

Check the installed versions:

```powershell
python --version
uv --version
node --version
npm --version
docker --version
docker compose version
```

## Installation

### 1. Clone the Repository

Replace the URL with the actual repository URL.

```bash
git clone <repository-url>
cd AI-Academic-Assistant
```

### 2. Configure Environment Variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Update `.env` according to your environment. Do not commit this file to Git.

### 3. Install Backend Dependencies

From the project root:

```powershell
uv sync
```

### 4. Install Frontend Dependencies

```powershell
cd frontend
npm install
cd ..
```

### 5. Configure an LLM Provider

For Ollama, install and start Ollama, then pull a model:

```powershell
ollama pull llama3.2
ollama list
```

For Groq or Gemini, obtain a personal API key from the respective provider and configure it through the application once provider settings are implemented.

## Environment Configuration

Use `.env.example` as the template for the actual environment variables supported by the backend.

Example configuration values:

```env
APP_NAME=AI Academic Assistant
APP_ENV=development
API_PREFIX=/api/v1

DATABASE_URL=sqlite:///./storage/database/academic_assistant.db
DOCUMENT_STORAGE_PATH=./storage/documents

QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=academic_documents

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=800
CHUNK_OVERLAP=150
RETRIEVAL_TOP_K=5

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

These are proposed settings for the complete application. Keep variable names synchronized with the backend configuration as modules are implemented.

### Docker Networking

When the backend runs inside Docker, use the internal Qdrant service address:

```env
QDRANT_URL=http://qdrant:6333
```

To access Ollama running on the host machine:

```env
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

Ensure that the host Ollama service is reachable from the container. Avoid exposing Ollama publicly.

## Running with Docker

From the project root:

```powershell
docker compose up --build -d
```

Check container status:

```powershell
docker compose ps
```

View logs:

```powershell
docker compose logs -f
```

The frontend is served through Nginx. Open the host port configured in `docker-compose.yml`.

The backend API is available through the Nginx `/api/` reverse proxy.

### Stop the Application

```powershell
docker compose down
```

### Rebuild After Code Changes

```powershell
docker compose up --build -d
```

Do not use `docker compose down -v` unless you intend to delete persistent volumes, including stored documents, database data, and vectors.

## Running Locally

### Start Qdrant

If Docker is installed, a local Qdrant instance can be started using the project Compose configuration or a separate local instance.

Keep the Qdrant API restricted to the local development environment.

### Start the Backend

From the project root:

```powershell
uv run uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

```text
API:         http://127.0.0.1:8000
Swagger:     http://127.0.0.1:8000/docs
ReDoc:       http://127.0.0.1:8000/redoc
Health:      http://127.0.0.1:8000/api/v1/health
```

### Start the Frontend

Open a second terminal:

```powershell
cd frontend
npm run dev
```

Open the local URL displayed by Vite, normally:

```text
http://localhost:5173
```

Configure the Vite development proxy or backend CORS settings for local API requests.

## API Endpoints

All application endpoints use the `/api/v1` prefix.

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Check backend health |

### Document Management — Planned

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents` | Upload a PDF |
| GET | `/api/v1/documents` | List documents |
| GET | `/api/v1/documents/{id}` | Get document details |
| DELETE | `/api/v1/documents/{id}` | Delete a document |
| GET | `/api/v1/documents/{id}/pages/{page}` | Access a document page |

### Chat — Planned

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/chat` | Ask a question |
| POST | `/api/v1/chat/stream` | Stream an answer |
| GET | `/api/v1/conversations` | List conversations |
| GET | `/api/v1/conversations/{id}` | Get conversation history |
| DELETE | `/api/v1/conversations/{id}` | Delete a conversation |

### Providers — Planned

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/providers` | List supported providers |
| POST | `/api/v1/providers/test` | Test a connection |
| GET | `/api/v1/providers/{provider}/models` | List available models |
| PUT | `/api/v1/providers/settings` | Save provider settings |

### Academic Tools — Planned

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/study/summary` | Generate a summary |
| POST | `/api/v1/study/outline` | Generate an outline |
| POST | `/api/v1/study/quiz` | Generate MCQs |
| POST | `/api/v1/study/flashcards` | Generate flashcards |
| POST | `/api/v1/study/flashcards/review` | Record a review |
| POST | `/api/v1/study/citation` | Generate a paper citation |

The actual available endpoints are listed in the running application's Swagger documentation.

## Data Storage

| Data | Storage |
|---|---|
| Uploaded PDFs | Local filesystem or persistent volume |
| Document metadata | SQLite |
| Conversation history | SQLite |
| Study materials | SQLite |
| Provider settings | SQLite |
| Cloud API credentials | Encrypted storage |
| Embeddings and chunk metadata | Qdrant |
| Embedding model files | Local model cache |

### Persistent Docker Volumes

- `app_storage`: Application files and database
- `qdrant_data`: Vector database
- `embedding_cache`: Downloaded embedding model files

Document deletion must remove the corresponding PDF, database records, and Qdrant vectors.

## Security

The application is designed for single-user deployment.

Security requirements include:

- Never hardcode API keys.
- Never commit `.env` or private storage files.
- Encrypt cloud API keys before persistence.
- Never return full API keys in API responses.
- Avoid logging credentials.
- Validate uploaded file types and sizes.
- Restrict file paths to the application storage directory.
- Keep Qdrant internal to the Docker network.
- Treat uploaded document content as untrusted data.
- Avoid exposing the application publicly without adding authentication and appropriate network controls.

## Testing

### Backend Tests

From the project root:

```powershell
uv run pytest -v
```

Run a specific test:

```powershell
uv run pytest backend/tests/test_health.py -v
```

### Backend Linting

```powershell
uv run ruff check backend
```

### Frontend Build

```powershell
cd frontend
npm run build
```

### Testing Scope

- API health checks
- PDF validation and text extraction
- Duplicate document detection
- Chunking and metadata preservation
- Embedding generation
- Qdrant insertion and retrieval
- Document deletion
- Provider configuration
- Chat persistence and citations
- Academic tool output validation

## Implementation Roadmap

The project is being developed milestone by milestone.

| Milestone | Scope | Status |
|---|---|---|
| 1 | Project scaffold, basic frontend, FastAPI health endpoint, deployment setup | Scaffold created; verification pending |
| 2 | SQLite models and document management | Planned |
| 3 | PDF ingestion, chunking, embeddings, Qdrant | Planned |
| 4 | Ollama, Groq, Gemini provider abstraction | Planned |
| 5 | Streaming RAG chat, citations, conversation history | Planned |
| 6 | Summaries, outlines, quizzes, flashcards | Planned |
| 7 | Paper reader, placement tools, UI improvements | Planned |
| 8 | Integration testing, deployment verification, documentation | Planned |

A milestone is considered complete only after its functionality has been implemented and tested.

## Troubleshooting

### Python Version Mismatch

The backend targets Python 3.12.

```powershell
uv python install 3.12
uv sync --python 3.12
```

### Frontend TypeScript Error: ImportMeta.env

Ensure `frontend/src/vite-env.d.ts` contains:

```typescript
/// <reference types="vite/client" />
```

### ModuleNotFoundError: backend

Run the backend command from the project root:

```powershell
uv run uvicorn backend.app.main:app --reload
```

### Qdrant Connection Error

- Check whether Qdrant is running.
- Verify the configured URL.
- Use `localhost` when connecting from the host.
- Use the Compose service name when connecting from another container.

### Ollama Connection Error

```powershell
ollama list
```

Verify that Ollama is running and the selected model is installed. For Docker deployments, check the host address and network accessibility.

### PDF Contains No Extractable Text

Scanned PDFs may contain images instead of selectable text. OCR support is a future enhancement.

### Frontend Cannot Reach Backend

- Check the backend health endpoint.
- Verify the Vite proxy or Nginx configuration.
- Check the configured API base URL.
- Review backend and frontend logs.

## Future Enhancements

- OCR for scanned academic PDFs
- Hybrid retrieval using dense and sparse vectors
- Reranking for improved retrieval quality
- Support for DOCX, Markdown, and web resources
- Advanced spaced repetition
- Personalized learning progress analytics
- Export study materials to PDF
- Multi-user authentication and authorization
- Agent-based academic workflows

## License

The project is intended for academic and educational purposes. A formal open-source license can be selected before public distribution.
