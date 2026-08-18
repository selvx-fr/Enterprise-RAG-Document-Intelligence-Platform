import sys
import os
import glob

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.database import init_db, SessionLocal
from app.db.repositories import UserRepository, DocumentRepository, ChunkRepository, MetadataRepository, AuditRepository
from app.services.document_processor import DocumentProcessor
from app.services.chunking_service import ChunkingService
from app.services.ner_service import ner_service
from app.services.pii_detector import pii_detector
from app.services.retrieval_service import dense_retriever
from app.services.hybrid_search import hybrid_search_service
from app.ml.inference.classifier import doc_classifier

def ingest_all():
    print("==================================================")
    print("   Enterprise Document Ingestion & Indexing Pipeline")
    print("==================================================")

    init_db()
    db = SessionLocal()

    # Get admin user as default owner
    admin = UserRepository.get_by_email(db, "admin@enterprise.ai")
    owner_id = admin.id if admin else 1

    raw_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "raw"))
    raw_files = [f for f in glob.glob(os.path.join(raw_dir, "*")) if not f.endswith(".gitkeep")]

    if not raw_files:
        print(f"No documents found in {raw_dir}. Generating sample dataset first...")
        from ml.datasets.generate_synthetic_data import generate_datasets
        generate_datasets()
        raw_files = [f for f in glob.glob(os.path.join(raw_dir, "*")) if not f.endswith(".gitkeep")]

    print(f"Found {len(raw_files)} documents to ingest...")

    all_indexed_chunks = []

    for file_path in raw_files:
        filename = os.path.basename(file_path)
        ext = filename.split(".")[-1].lower()
        title = filename.rsplit(".", 1)[0].replace("_", " ").title()
        file_size = os.path.getsize(file_path)

        print(f"\nProcessing: [{filename}] ({round(file_size/1024, 2)} KB)...")

        # 1. Check if document exists in DB
        existing_docs = DocumentRepository.get_all(db, limit=500)
        matching = [d for d in existing_docs if d.filename == filename]
        if matching:
            print(f"   --> Document {filename} already indexed (ID: {matching[0].id}). Skipping duplicate.")
            continue

        # 2. Extract Text
        pages, num_pages, detected_lang = DocumentProcessor.process_file(file_path, ext)
        full_text = " ".join([p["text"] for p in pages])

        # 3. Classify
        clf_result = doc_classifier.predict(full_text)
        category = clf_result["category"]
        conf = clf_result["confidence"]

        # 4. NER & PII
        entities = ner_service.extract_entities(full_text)
        masked_text, detected_pii = pii_detector.scan_and_mask(full_text)

        # 5. Create Document Record
        db_doc = DocumentRepository.create(
            db,
            title=title,
            filename=filename,
            file_type=ext,
            file_size=file_size,
            file_path=file_path,
            owner_id=owner_id,
            department="General",
            category=category,
            status="PROCESSING",
            embedding_status="PENDING",
            num_pages=num_pages
        )

        # 6. Chunking
        chunk_dicts = ChunkingService.process_document_pages(pages, strategy="recursive", chunk_size=500, overlap=80)
        
        # 7. Save Chunks
        db_chunk_records = []
        for c in chunk_dicts:
            db_chunk_records.append({
                "document_id": db_doc.id,
                "chunk_index": c["chunk_index"],
                "chunk_text": c["chunk_text"],
                "page_number": c["page_number"],
                "section": c["section"],
                "chunk_strategy": c["chunk_strategy"],
                "token_count": c["token_count"]
            })
        saved_chunks = ChunkRepository.bulk_create(db, db_chunk_records)

        # 8. Index into Qdrant
        qdrant_chunks = []
        for idx, c in enumerate(db_chunk_records):
            qdrant_chunks.append({
                "id": saved_chunks[idx].id,
                "document_id": db_doc.id,
                "chunk_index": c["chunk_index"],
                "chunk_text": c["chunk_text"],
                "page_number": c["page_number"],
                "section": c["section"],
                "document_title": db_doc.title,
                "category": category,
                "department": db_doc.department,
                "file_type": ext
            })
        dense_retriever.insert_chunks(qdrant_chunks)
        all_indexed_chunks.extend(qdrant_chunks)

        # 9. Save Metadata
        MetadataRepository.create_or_update(
            db,
            document_id=db_doc.id,
            entities_json=entities,
            pii_detected_json=detected_pii,
            language=detected_lang,
            classification_confidence=conf
        )

        # 10. Update Status
        db_doc.status = "PROCESSED"
        db_doc.num_chunks = len(saved_chunks)
        db_doc.embedding_status = "COMPLETED"
        db.commit()

        print(f"   [OK] Ingested {len(saved_chunks)} chunks | Category: {category} (Conf: {conf}) | Language: {detected_lang}")

    # 11. Rebuild BM25 Index
    all_chunks_in_db = ChunkRepository.get_all(db)
    hybrid_search_service.update_bm25_index([
        {
            "id": ch.id,
            "document_id": ch.document_id,
            "document_title": ch.document.title if ch.document else "",
            "page_number": ch.page_number,
            "section": ch.section,
            "chunk_text": ch.chunk_text,
            "category": ch.document.category if ch.document else "General",
            "department": ch.document.department if ch.document else "General"
        } for ch in all_chunks_in_db
    ])

    db.close()
    print(f"\nDocument ingestion and BM25 + Qdrant indexing complete. Total indexed chunks: {len(all_chunks_in_db)}")

if __name__ == "__main__":
    ingest_all()
