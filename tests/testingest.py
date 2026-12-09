
from app.llm import get_embedding_model
from worker.ingest import parse, chunks


def test_ingestion():

    # Test 1: Text extraction
    content = b"Employees receive 20 paid leaves per year."

    pages = parse(content, ".txt")

    assert len(pages) == 1
    assert pages[0][0] == 1
    assert pages[0][1] == content.decode("utf-8")

    print("Text extraction: PASSED")

    # Test 2: Chunk generation
    text = (
        "Employees must follow company policies "
        "and information security guidelines. "
    ) * 100

    parts = list(chunks(text))

    assert len(parts) > 1

    print("Chunk generation: PASSED")
    print("Total chunks:", len(parts))

    # Test 3: Token limits
    model = get_embedding_model()
    tokenizer = model.tokenizer

    for i, part in enumerate(parts):

        tokens = tokenizer.encode(
            part,
            add_special_tokens=True,
        )

        print(f"Chunk {i + 1}: {len(tokens)} tokens")

        assert len(tokens) <= model.max_seq_length

    print("Token limit validation: PASSED")

    # Test 4: Empty document
    assert list(chunks("")) == []

    print("Empty text handling: PASSED")

    # Test 5: Invalid chunk settings
    try:
        list(chunks(text, size=100, overlap=100))
    except ValueError:
        print("Chunk configuration validation: PASSED")
    else:
        raise AssertionError("Invalid configuration accepted")

    print("\nAll ingestion unit tests passed.")


if __name__ == "__main__":
    test_ingestion()
