
from uuid import uuid4

from app.storage import (
    save_file,
    read_file,
    delete_file,
    resolve_path,
)


def test_storage():

    key = (
        f"tenants/test-workspace/incoming/"
        f"{uuid4().hex}/v1.txt"
    )

    content = b"Atlas is an enterprise AI assistant."

    try:
        # Test 1: Save file
        path = save_file(key, content)

        assert path.exists()

        print("File storage: PASSED")
        print("Saved at:", path)

        # Test 2: Read file
        result = read_file(key)

        assert result == content

        print("File reading: PASSED")
        print("Content:", result.decode("utf-8"))

        # Test 3: Path traversal protection
        try:
            resolve_path("../../.env")
        except ValueError:
            print("Path traversal protection: PASSED")
        else:
            raise AssertionError("Unsafe path accepted")

        # Test 4: Unsupported file type
        try:
            save_file("malicious.exe", b"test")
        except ValueError:
            print("File type validation: PASSED")
        else:
            raise AssertionError("Invalid file accepted")

        # Test 5: Empty file validation
        try:
            save_file("empty.txt", b"")
        except ValueError:
            print("Empty file validation: PASSED")
        else:
            raise AssertionError("Empty file accepted")

        # Test 6: Delete file
        delete_file(key)

        assert not path.exists()

        print("File deletion: PASSED")

        print("\nAll storage tests passed.")

    finally:
        delete_file(key)


if __name__ == "__main__":
    test_storage()
