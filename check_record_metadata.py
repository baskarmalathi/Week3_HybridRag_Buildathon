import json
from pathlib import Path

chunks = json.loads(
    Path("data/record_chunks.json").read_text(
        encoding="utf-8"
    )
)

print(f"Total chunks: {len(chunks)}")

for chunk in chunks:

    metadata = chunk["metadata"]

    print(
        f"Chunk {metadata['chunk_id']} | "
        f"Section: {metadata.get('section')} | "
        f"Title: {metadata.get('record_title')}"
    )