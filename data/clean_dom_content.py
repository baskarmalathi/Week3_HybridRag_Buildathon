import json
import re
from pathlib import Path


INPUT_FILE = Path("data/dom_content.json")
OUTPUT_FILE = Path("data/cleaned_dom_content.json")


def normalize_text(text):
    return re.sub(r"\s+", " ", text).strip()


def clean_blocks():

    blocks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    cleaned = []
    seen = set()

    duplicate_count = 0
    oversized_count = 0

    for block in blocks:

        text = normalize_text(
            block.get("text", "")
        )

        if not text:
            continue

        # Detect oversized blocks
        if len(text) > 3000:
            oversized_count += 1

            # Skip oversized blocks because
            # they usually come from layout tables
            continue

        # Exact duplicate detection
        key = (
            block.get("type"),
            text.lower()
        )

        if key in seen:
            duplicate_count += 1
            continue

        seen.add(key)

        cleaned.append({
            **block,
            "text": text
        })

    OUTPUT_FILE.write_text(
        json.dumps(
            cleaned,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("DOM cleaning completed!")

    print(f"Original blocks: {len(blocks)}")
    print(f"Cleaned blocks: {len(cleaned)}")
    print(f"Duplicates removed: {duplicate_count}")
    print(f"Oversized blocks skipped: {oversized_count}")

    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    clean_blocks()