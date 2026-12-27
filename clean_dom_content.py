import json
import re
from pathlib import Path


INPUT_FILE = Path("data/dom_content.json")
OUTPUT_FILE = Path("data/cleaned_dom_content.json")
REPORT_FILE = Path("data/cleaning_report.json")


def normalize_text(text):
    return re.sub(r"\s+", " ", text).strip()


def clean_blocks():

    blocks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    cleaned = []
    seen = {}

    duplicate_count = 0
    oversized_count = 0

    for block in blocks:

        text = normalize_text(
            block.get("text", "")
        )

        if not text:
            continue

        is_oversized = len(text) > 3000

        if is_oversized:
            oversized_count += 1

        # Identify duplicates using type and content
        key = (
            block.get("type"),
            text.lower()
        )

        duplicate_of = seen.get(key)

        if duplicate_of is not None:
            duplicate_count += 1
        else:
            seen[key] = block.get("id")

        # Preserve every block
        cleaned.append({
            **block,
            "text": text,
            "duplicate_of": duplicate_of,
            "oversized": is_oversized
        })

    OUTPUT_FILE.write_text(
        json.dumps(
            cleaned,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    report = {
        "original_blocks": len(blocks),
        "cleaned_blocks": len(cleaned),
        "duplicates_detected": duplicate_count,
        "oversized_blocks": oversized_count
    }

    REPORT_FILE.write_text(
        json.dumps(
            report,
            indent=2
        ),
        encoding="utf-8"
    )

    print("Lossless DOM cleaning completed!")

    for key, value in report.items():
        print(f"{key}: {value}")

    print(f"Saved to: {OUTPUT_FILE}")
    print(f"Report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    clean_blocks()