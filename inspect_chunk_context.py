import json
from pathlib import Path

chunks = json.loads(
    Path("data/record_chunks.json").read_text(
        encoding="utf-8"
    )
)

for chunk in chunks:

    metadata = chunk["metadata"]

    if metadata.get("chunk_id") in [30, 31, 32, 33]:

        print("\n" + "=" * 60)

        print("CHUNK:", metadata["chunk_id"])

        print("SECTION:", metadata.get("section"))

        print("TITLE:", metadata.get("record_title"))

        print("BLOCK IDS:", metadata.get("block_ids"))

        print(
            "CONTENT:",
            chunk["page_content"][:500]
        )