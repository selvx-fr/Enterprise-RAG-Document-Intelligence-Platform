import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.logging import logger
from app.db.database import init_db, SessionLocal
from app.db.models import Document, DocumentChunk
from app.services.hybrid_search import hybrid_search_service
from app.services.retrieval_service import retrieval_service
from app.services.embedding_service import embedding_service
from app.api import auth, documents, search, chat, models, evaluation, admin

def sync_search_indices():
    """Load existing chunks from database into BM25 and Vector search indexes."""
    db = SessionLocal()
    try:
        chunks = db.query(DocumentChunk).join(Document, DocumentChunk.document_id == Document.id).all()
        if chunks:
            chunk_dicts = []
            texts = []
            for c in chunks:
                doc = c.document
                cd = {
                    "id": c.id,
                    "document_id": c.document_id,
                    "chunk_text": c.chunk_text,
                    "document_title": doc.title if doc else "Document",
                    "page_number": c.page_number,
                    "section": c.section,
                    "category": doc.category if doc else "General",
                    "department": doc.department if doc else "General"
                }
                chunk_dicts.append(cd)
                texts.append(c.chunk_text)
            
            hybrid_search_service.update_bm25_index(chunk_dicts)
            embeddings = embedding_service.embed_batch(texts)
            retrieval_service.upsert_chunks(chunk_dicts, embeddings)
            logger.info(f"Successfully loaded and indexed {len(chunks)} document chunks into BM25 & Vector store.")
    except Exception as e:
        logger.warning(f"Search index warm-up warning: {e}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.PROJECT_NAME} (v{settings.PROJECT_VERSION}) in {settings.ENVIRONMENT} mode...")
    init_db()
    logger.info("Database tables verified and initialized.")
    sync_search_indices()
    yield
    logger.info("Shutting down Enterprise AI Document Intelligence Platform...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Enterprise AI Document Intelligence Platform using Hybrid RAG, Machine Learning, Deep Learning, Transformer-based Retrieval, Reranking, Explainable AI and LLM Evaluation",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global unhandled exception on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal enterprise platform error occurred. Please contact the system administrator."}
    )

# Register Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(documents.router, prefix=settings.API_V1_STR)
app.include_router(search.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(models.router, prefix=settings.API_V1_STR)
app.include_router(evaluation.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "operational",
        "docs_url": "/docs",
        "api_v1": settings.API_V1_STR,
        "web_ui": "/ui"
    }

@app.get("/ui")
@app.get("/app")
def serve_web_ui():
    index_path = os.path.join(settings.BASE_DIR, "index.html")
    if os.path.exists(index_path):
        from fastapi.responses import FileResponse
        return FileResponse(index_path, media_type="text/html")
    return JSONResponse(status_code=404, content={"detail": "index.html not found"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
