from app.llm import embed, answer
from app.config import settings


def test_embedding():
    text = "Atlas is an enterprise AI knowledge assistant."

    vector = embed(text)

    print("Embedding dimensions:", len(vector))
    print("First 5 values:", vector[:5])

    assert len(vector) == settings().local_embed_dim

    print("Embedding test passed.")


def test_generation():
    question = "How many paid leaves do employees receive?"

    evidence = (
        "[1] Employee Handbook, page 4: "
        "Employees receive 20 paid leaves per year."
    )

    response = answer(
        question=question,
        evidence=evidence,
        history=[],
    )

    print("Question:", question)
    print("Gemini response:", response)

    assert response.strip()

    print("Generation smoke test passed.")


if __name__ == "__main__":
    print("\n--- Testing MiniLM ---")
    test_embedding()

    print("\n--- Testing Gemini ---")
    test_generation()
