
import hashlib
import logging
from functools import lru_cache

import chromadb

from app.config import settings
from app.observability import trace


log = logging.getLogger(__name__)


# --------------------------------------------------
# 1. Initialize local ChromaDB
# --------------------------------------------------

@lru_cache(maxsize=1)
def index():
    s = settings()

    client = chromadb.PersistentClient(
        path=s.chroma_persist_directory
    )

    log.info(
        "ChromaDB initialized at %s",
        s.chroma_persist_directory,
    )

    return client


# --------------------------------------------------
# 2. Tenant isolation
# --------------------------------------------------

def namespace(tenant):
    if not isinstance(tenant, str) or not tenant.strip():
        raise ValueError("Tenant cannot be empty.")

    tenant_hash = hashlib.sha256(
        tenant.encode("utf-8")
    ).hexdigest()[:40]

    return f"tenant-{tenant_hash}"


def collection(tenant):
    return index().get_or_create_collection(
        name=namespace(tenant),
        metadata={"hnsw:space": "cosine"},
        embedding_function=None,
    )


# --------------------------------------------------
# 3. Access-control metadata
# --------------------------------------------------

def group_key(group):
    group_hash = hashlib.sha256(
        group.encode("utf-8")
    ).hexdigest()

    return f"acl_group_{group_hash}"


def prepare_metadata(metadata):
    metadata = dict(metadata)

    groups = metadata.pop("allowed_groups", []) or []

    for group in groups:
        metadata[group_key(group)] = True

    return metadata


def validate_vector(vector):
    expected_dim = settings().local_embed_dim

    if len(vector) != expected_dim:
        raise ValueError(
            f"Expected {expected_dim} dimensions, "
            f"received {len(vector)}."
        )


# --------------------------------------------------
# 4. Insert or update document vectors
# --------------------------------------------------

@trace("upsert")
def upsert(tenant, records):
    if not records:
        return

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for record in records:
        vector = record["values"]
        validate_vector(vector)

        metadata = prepare_metadata(
            record["metadata"]
        )

        ids.append(record["id"])
        embeddings.append(vector)
        documents.append(metadata.get("text", ""))
        metadatas.append(metadata)

    collection(tenant).upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )

    log.info(
        "Upserted %d vectors for tenant %s",
        len(ids),
        tenant,
    )


# --------------------------------------------------
# 5. Search authorized document chunks
# --------------------------------------------------

@trace("search")
def search(tenant, vector, groups, owner, limit=5):
    validate_vector(vector)

    if limit <= 0:
        return []

    col = collection(tenant)

    if col.count() == 0:
        return []

    conditions = []

    if owner:
        conditions.append(
            {"owner_sub": {"$eq": owner}}
        )

    for group in set(groups or []):
        conditions.append(
            {group_key(group): {"$eq": True}}
        )

    # No identity or group permissions: deny access.
    if not conditions:
        return []

    acl = (
        conditions[0]
        if len(conditions) == 1
        else {"$or": conditions}
    )

    result = col.query(
        query_embeddings=[vector],
        n_results=min(limit, col.count()),
        where=acl,
        include=[
            "metadatas",
            "documents",
            "distances",
        ],
    )

    hits = []

    for record_id, metadata, document, distance in zip(
        result["ids"][0],
        result["metadatas"][0],
        result["documents"][0],
        result["distances"][0],
    ):
        metadata = dict(metadata or {})
        metadata["text"] = document or ""

        # Convert cosine distance into similarity.
        score = 1.0 - float(distance)

        hits.append({
            "id": record_id,
            "score": score,
            "metadata": metadata,
        })

    return hits


# --------------------------------------------------
# 6. Delete document vectors
# --------------------------------------------------

@trace("delete_document")
def delete_document(tenant, ids):
    if ids:
        collection(tenant).delete(ids=ids)

        log.info(
            "Deleted %d vectors for tenant %s",
            len(ids),
            tenant,
        )
