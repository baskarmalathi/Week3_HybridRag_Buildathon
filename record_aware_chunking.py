import json
import re
from pathlib import Path


INPUT_FILE = Path("data/grouped_documents.json")
OUTPUT_FILE = Path("data/record_chunks.json")


def split_records(text):

    lines = text.splitlines()

    records = []
    current = []

    # Detect numbered records such as:
    # 1. | Scheme Name | Details
    # 2. | Scheme Name | Details
    record_pattern = re.compile(
        r"^\s*\d+\s*[.)]\s*(?:\|\s*)?[A-Za-z].+"
    )

    for line in lines:

        if record_pattern.match(line.strip()):

            if current:
                records.append(
                    "\n".join(current).strip()
                )

            current = [line]

        else:
            current.append(line)

    if current:
        records.append(
            "\n".join(current).strip()
        )

    return [
        record
        for record in records
        if record
    ]


def create_record_chunks():

    documents = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    output = []
    chunk_id = 1

    for doc in documents:

        content = doc["page_content"]
        metadata = doc["metadata"]

        records = split_records(content)

        for record in records:

            lines = record.splitlines()

            first_line = (
                lines[0].strip()
                if lines
                else ""
            )

            title_match = re.match(
                r"^\s*\d+\s*[.)]\s*(?:\|\s*)?(.+)",
                first_line
            )

            record_title = None

            if title_match:

                extracted_title = title_match.group(1).strip()

                # If the record is a table row,
                # use only the first column as the title.
                if "|" in extracted_title:

                    record_title = extracted_title.split(
                        "|", 1
                    )[0].strip()

                else:

                    # For paragraph-based records, preserve
                    # the text until the first sentence.
                    record_title = extracted_title.split(
                        ".", 1
                    )[0].strip()

            section = metadata.get(
                "section", "General"
            )

            parent_section = section

            output.append({
                "page_content": record,
                "metadata": {
                    **metadata,
                    "section": parent_section,
                    "record_title": record_title,
                    "chunk_id": chunk_id
                }
            })

            chunk_id += 1

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"Record-aware chunks created: "
        f"{len(output)}"
    )

    print(f"Saved to: {OUTPUT_FILE}")
    
if __name__ == "__main__":
    create_record_chunks()