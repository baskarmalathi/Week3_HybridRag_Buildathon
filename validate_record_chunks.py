import json
from pathlib import Path

INPUT_FILE = Path("data/record_chunks.json")

chunks = json.loads(
    INPUT_FILE.read_text(encoding="utf-8")
)

print(f"\nTotal Record Chunks: {len(chunks)}")

print("\nCHUNK DETAILS:\n")

for chunk in chunks:

    metadata = chunk.get("metadata", {})

    print("=" * 60)

    print(
        "Chunk ID:",
        metadata.get("chunk_id")
    )

    print(
        "Section:",
        metadata.get("section")
    )

    print(
        "Content:",
        chunk.get("page_content", "")[:300]
    )