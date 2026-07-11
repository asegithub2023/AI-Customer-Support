# AI Customer Support

AI Customer Support is a FastAPI + React application that lets organizations upload documents, build a vector search index, and ask natural-language questions grounded in their own knowledge base.

## What it does

- User registration and login with organization-level scoping
- Upload of PDF and TXT documents
- Text extraction and chunking for retrieval-augmented generation
- Vector search with FAISS and LangChain
- Chat-based question answering with source snippets
- A polished React dashboard for support workflows

## Architecture overview

- Backend: FastAPI with SQLAlchemy and JWT auth
- AI layer: LangChain, OpenAI embeddings, and FAISS vector search
- Frontend: React, TypeScript, Vite, and Tailwind
- Data flow: document upload -> text extraction -> chunking -> vector indexing -> retrieval + LLM answer generation

## Quick start

1. Create and activate a virtual environment

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

2. Start the backend

```bash
uvicorn app.main:app --reload
```

3. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

4. Open the app at http://localhost:5173

## Environment variables

Create a .env file with at least:

```env
OPENAI_API_KEY=your-openai-key
JWT_SECRET=change-me
DATABASE_URL=sqlite:///./app.db
```

## Screenshots

Add screenshots of the login page, dashboard, and document upload flow here as the project evolves.

## Contribution guide

1. Create a feature branch from main
2. Make focused changes with meaningful commits
3. Open a pull request with a clear summary and testing notes
4. Keep the branch small and reviewable

## Roadmap

- Persistent conversation history
- Source citations and stronger retrieval grounding
- Background ingestion and document management
- Docker, CI/CD, and production deployment
