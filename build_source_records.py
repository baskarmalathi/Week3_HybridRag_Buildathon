import json
import re
from pathlib import Path


INPUT_FILE = Path("data/cleaned_dom_content.json")
OUTPUT_FILE = Path("data/source_records.json")


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def build_source_records():

    blocks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    records = []
    current_headings = []

    for block in blocks:

        block_type = block.get("type")

        text = clean_text(
            block.get("text", "")
        )

        if not text:
            continue

        # ---------------------------------
        # Process headings
        # ---------------------------------

        if block_type == "heading":

            level = block.get("level", 2)

            current_headings = [
                h for h in current_headings
                if h["level"] < level
            ]

            current_headings.append({
                "level": level,
                "text": text
            })

            continue

        # ---------------------------------
        # Process table rows
        # ---------------------------------

        if block_type == "table_row":

            # Skip duplicate blocks
            if block.get("duplicate_of") is not None:
                continue

            # Skip navigation-only rows
            if text.lower() in ["top", "|"]:
                continue

            # Detect numbered records
            record_match = re.match(
                r"^\s*\d+\s*[.)]\s*(?:\|\s*)?(.+)",
                text
            )

            # Copy headings for this record.
            # Do not modify the global heading stack.
            record_headings = current_headings.copy()

            if record_match and record_headings:

                last_heading = record_headings[-1]["text"]

                numbered_heading = re.match(
                    r"^\s*\d+\s*[.)]",
                    last_heading
                )

                if numbered_heading:
                    record_headings.pop()

            # Build section path
            section_path = " > ".join(
                h["text"]
                for h in record_headings
            )

            # Save every valid table row
            records.append({
                "record_id": block.get("id"),
                "section": section_path,
                "content": text,
                "source_block_id": block.get("id"),
                "html_path": block.get("html_path")
            })

    # ---------------------------------
    # Save records
    # ---------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            records,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"Source-aligned records created: "
        f"{len(records)}"
    )

    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_source_records()