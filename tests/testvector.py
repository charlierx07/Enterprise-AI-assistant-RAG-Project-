
from uuid import uuid4

from app.llm import embed
from app.vector import upsert, search, delete_document


def test_vector():
    tenant = f"test-{uuid4().hex}"
    record_id = "doc-001"

    text = "Employees receive 20 paid leaves per year."

    records = [
        {
            "id": record_id,
            "values": embed(text),
            "metadata": {
                "document_id": "employee-handbook",
                "title": "Employee Handbook",
                "page": 1,
                "text": text,
                "owner_sub": "admin",
                "allowed_groups": ["hr"],
            },
        }
    ]

    try:
        # Test 1: Insert document
        upsert(tenant, records)
        print("Upsert: PASSED")

        query = embed(
            "How many paid leaves do employees receive?"
        )

        # Test 2: Authorized group retrieval
        hits = search(
            tenant=tenant,
            vector=query,
            groups=["hr"],
            owner="employee",
        )

        assert len(hits) == 1
        assert hits[0]["id"] == record_id

        print("Authorized search: PASSED")
        print("Similarity score:", hits[0]["score"])
        print("Retrieved text:", hits[0]["metadata"]["text"])

        # Test 3: Unauthorized access
        hits = search(
            tenant=tenant,
            vector=query,
            groups=["finance"],
            owner="employee",
        )

        assert len(hits) == 0
        print("Access control: PASSED")

        # Test 4: Owner access
        hits = search(
            tenant=tenant,
            vector=query,
            groups=[],
            owner="admin",
        )

        assert len(hits) == 1
        print("Owner access: PASSED")

        # Test 5: Tenant isolation
        hits = search(
            tenant=tenant + "-other",
            vector=query,
            groups=["hr"],
            owner="admin",
        )

        assert len(hits) == 0
        print("Tenant isolation: PASSED")

        # Test 6: Delete document
        delete_document(tenant, [record_id])

        hits = search(
            tenant=tenant,
            vector=query,
            groups=["hr"],
            owner="admin",
        )

        assert len(hits) == 0
        print("Deletion: PASSED")

        print("\nAll vector database tests passed.")

    finally:
        delete_document(tenant, [record_id])


if __name__ == "__main__":
    test_vector()
