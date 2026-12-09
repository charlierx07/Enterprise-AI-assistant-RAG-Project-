
import io
import logging
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from app.llm import embed, get_embedding_model
from app.vector import upsert, delete_document
from app.storage import read_file
from app.db import connection, audit
from app.observability import trace, initialize


initialize()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

log = logging.getLogger("atlas.worker")


# --------------------------------------------------
# 1. Extract text from documents
# --------------------------------------------------

def parse(blob: bytes, suffix: str):

    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(blob))

        return [
            (i + 1, page.extract_text() or "")
            for i, page in enumerate(reader.pages)
        ]

    if suffix == ".docx":
        doc = Document(io.BytesIO(blob))

        return [
            (1, "\n".join(
                p.text for p in doc.paragraphs
            ))
        ]

    if suffix in {".txt", ".md"}:
        return [(1, blob.decode("utf-8-sig"))]

    raise ValueError(
        f"Unsupported file type: {suffix}"
    )


# --------------------------------------------------
# 2. Token-aware text chunking
# --------------------------------------------------

def chunks(text, size=220, overlap=40):

    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Invalid chunk configuration.")

    text = " ".join(text.split())

    if not text:
        return

    tokenizer = get_embedding_model().tokenizer

    tokens = tokenizer.encode(
        text,
        add_special_tokens=False,
        truncation=False,
    )

    pos = 0

    while pos < len(tokens):

        token_chunk = tokens[pos:pos + size]

        chunk = tokenizer.decode(
            token_chunk,
            skip_special_tokens=True,
        ).strip()

        if chunk:
            yield chunk

        if pos + size >= len(tokens):
            break

        pos += size - overlap


# --------------------------------------------------
# 3. Process locally stored document
# --------------------------------------------------

@trace("process_document")
def process_document(key):

    # Claim the document for processing.
    with connection() as conn:

        doc = conn.execute(
            """
            SELECT * FROM documents
            WHERE s3_key = %s
            FOR UPDATE
            """,
            (key,),
        ).fetchone()

        if not doc:
            raise ValueError("Document record not found.")

        if doc["status"] == "ready":
            return

        if doc["status"] not in ("pending", "failed"):
            raise RuntimeError(
                "Document is not available for processing."
            )

        conn.execute(
            """
            UPDATE documents
            SET status = 'processing'
            WHERE id = %s
            """,
            (doc["id"],),
        )

    vector_ids = []

    try:

        # Read from local storage.
        blob = read_file(key)

        suffix = Path(key).suffix.lower()

        # Extract document text.
        pages = parse(blob, suffix)

        # Split text into chunks.
        parts = [
            (page, part)
            for page, text in pages
            for part in chunks(text)
        ]

        if not parts:
            raise ValueError(
                "No extractable text. "
                "Scanned PDFs may require OCR."
            )

        log.info(
            "Processing document %s: %d chunks",
            doc["id"],
            len(parts),
        )

        # Generate embeddings.
        vectors = []

        for i, (page, part) in enumerate(parts):

            record_id = (
                f'{doc["id"]}:'
                f'{doc["current_version"]}:{i}'
            )

            vectors.append({
                "id": record_id,
                "values": embed(part),
                "metadata": {
                    "document_id": str(doc["id"]),
                    "title": doc["title"],
                    "page": page,
                    "text": part,
                    "owner_sub": doc["owner_sub"],
                    "allowed_groups": doc["allowed_groups"],
                },
            })

            vector_ids.append(record_id)

        # Store vectors in ChromaDB.
        for i in range(0, len(vectors), 50):

            upsert(
                doc["tenant_id"],
                vectors[i:i + 50],
            )

        # Update PostgreSQL status and audit log.
        with connection() as conn:

            conn.execute(
                """
                UPDATE documents
                SET status = 'ready'
                WHERE id = %s
                """,
                (doc["id"],),
            )

            audit(
                conn,
                doc["owner_sub"],
                doc["tenant_id"],
                "ingest_ready",
                {
                    "document_id": str(doc["id"]),
                    "chunks": len(parts),
                },
            )

        log.info(
            "Ingested document %s, chunks=%d",
            doc["id"],
            len(parts),
        )

    except Exception:

        log.exception(
            "Ingestion failed for key %s",
            key,
        )

        # Attempt to remove partially inserted vectors.
        try:
            delete_document(
                doc["tenant_id"],
                vector_ids,
            )
        except Exception:
            log.exception("Vector cleanup failed.")

        with connection() as conn:

            conn.execute(
                """
                UPDATE documents
                SET status = 'failed'
                WHERE id = %s
                """,
                (doc["id"],),
            )

        raise


