# RAGX - Production-Ready Retrieval-Augmented Generation Service

A production-ready RAG (Retrieval-Augmented Generation) service with document ingestion, vector search, and LLM integration. Built with FastAPI, Next.js, Chroma, and Google Gemini API.

## Features

- **Document Processing**: Support for PDF, TXT, MD, and HTML files
- **Vector Search**: Chroma-based vector database for semantic search
- **Embeddings**: Hugging Face sentence-transformers for free, open-source embeddings
- **LLM Integration**: Google Gemini API for answer generation
- **Caching**: In-memory caching to reduce latency and API costs
- **Evaluators**: Relevance and faithfulness evaluation for retrieved documents
- **Observability**: Metrics for latency, cache hit rates, and token usage
- **Modern UI**: shadcn/ui-based chat interface
- **CI/CD**: GitHub Actions workflow for automated testing and building

## Architecture

- **Backend**: FastAPI microservice with RAG pipeline
- **Frontend**: Next.js app with shadcn/ui components
- **Vector DB**: Chroma (free, open-source)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **LLM**: Google Gemini API

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker and Docker Compose (optional)
- Google Gemini API key

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ragx
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

4. **Start Backend**
   ```bash
   uvicorn main:app --reload
   ```
   Backend will be available at `http://localhost:8000`

5. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

6. **Configure Frontend Environment**
   ```bash
   cp .env.local.example .env.local
   # Edit .env.local if needed (default: http://localhost:8000)
   ```

7. **Start Frontend**
   ```bash
   npm run dev
   ```
   Frontend will be available at `http://localhost:3000`

### Docker Setup

1. **Create `.env` file in root directory**
   ```bash
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

2. **Start services**
   
   Option 1: Use the start script (recommended)
   ```bash
   ./start.sh --build
   ```
   
   Option 2: Manual start
   ```bash
   export DOCKER_HOST=unix:///run/docker.sock
   docker compose up --build
   ```
   
   Note: If you get Docker connection errors, make sure to set `DOCKER_HOST=unix:///run/docker.sock`

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## API Endpoints

### Document Upload
```
POST /api/upload
Content-Type: multipart/form-data

Body: file (PDF, TXT, MD, HTML)
```

### Query
```
POST /api/query
Content-Type: application/json

Body: {
  "query": "Your question here",
  "top_k": 5  // optional
}
```

### Metrics
```
GET /api/metrics
```

### Health Check
```
GET /api/health
```

## Environment Variables

### Backend (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | **Required** |
| `EMBEDDING_MODEL` | Hugging Face model name | `sentence-transformers/all-MiniLM-L6-v2` |
| `CHROMA_PERSIST_DIRECTORY` | Chroma DB directory | `./chroma_db` |
| `CHUNK_SIZE` | Text chunk size | `1000` |
| `CHUNK_OVERLAP` | Chunk overlap | `200` |
| `TOP_K` | Default retrieval count | `5` |
| `CACHE_ENABLED` | Enable caching | `true` |
| `CACHE_TTL` | Cache TTL in seconds | `3600` |

### Frontend (.env.local)

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

## Project Structure

```
ragx/
├── backend/
│   ├── api/
│   │   └── routes.py          # API endpoints
│   ├── models/
│   │   └── schemas.py         # Pydantic models
│   ├── services/
│   │   ├── document_processor.py
│   │   ├── chunker.py
│   │   ├── embedder.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   ├── llm_service.py
│   │   ├── evaluator.py
│   │   ├── cache.py
│   │   └── metrics.py
│   ├── main.py                # FastAPI app
│   ├── config.py              # Configuration
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   └── page.tsx           # Main page
│   ├── components/
│   │   ├── chat/              # Chat components
│   │   └── upload/            # Upload components
│   ├── lib/
│   │   └── api.ts             # API client
│   └── package.json
├── docker-compose.yml
├── Dockerfile                  # Backend Dockerfile
└── README.md
```

## Development

### Running Tests

```bash
# Backend (when tests are added)
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Linting

```bash
# Backend
cd backend
flake8 .
black --check .

# Frontend
cd frontend
npm run lint
```

## CI/CD

GitHub Actions workflow runs on push/PR:
- Backend linting (flake8, black)
- Frontend linting (ESLint, TypeScript)
- Docker image builds

## Tech Stack

- **Backend**: Python, FastAPI, LangChain, Hugging Face, Chroma, Gemini API
- **Frontend**: Next.js, TypeScript, shadcn/ui, Tailwind CSS
- **DevOps**: Docker, GitHub Actions

## License

MIT

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

