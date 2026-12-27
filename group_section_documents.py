import json
import re
from pathlib import Path


INPUT_FILE = Path("data/section_documents.json")
OUTPUT_FILE = Path("data/grouped_documents.json")


def is_noise(text):

    text = text.strip()

    if not text:
        return True

    if text.lower() in ["top", "|", "||"]:
        return True

    if len(text) < 3:
        return True

    return False


def group_documents():

    records = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    grouped = {}

    for record in records:

        content = record["page_content"].strip()

        if is_noise(content):
            continue

        metadata = record["metadata"]

        section = metadata.get(
            "section", "General"
        )

        if section not in grouped:
            grouped[section] = {
                "section": section,
                "contents": [],
                "block_ids": []
            }

        grouped[section]["contents"].append(content)

        grouped[section]["block_ids"].append(
            metadata.get("block_id")
        )

    output = []

    for section, data in grouped.items():

        combined_content = "\n".join(
            data["contents"]
        )

        output.append({
            "page_content": (
                f"Section: {section}\n\n"
                f"{combined_content}"
            ),
            "metadata": {
                "section": section,
                "source": "data/schemes.md",
                "block_ids": data["block_ids"]
            }
        })

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"Grouped documents created: {len(output)}"
    )

    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    group_documents()