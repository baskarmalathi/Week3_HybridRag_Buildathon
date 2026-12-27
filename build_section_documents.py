import json
from pathlib import Path

from langchain_core.documents import Document


INPUT_FILE = Path("data/cleaned_dom_content.json")
OUTPUT_FILE = Path("data/section_documents.json")


def build_documents():

    blocks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    documents = []

    heading_stack = []

    for block in blocks:

        block_type = block.get("type")
        text = block.get("text", "").strip()

        if not text:
            continue

        if block_type == "heading":

            level = block.get("level", 2)

            # Remove headings at the same or deeper level
            heading_stack = [
                item
                for item in heading_stack
                if item["level"] < level
            ]

            heading_stack.append({
                "level": level,
                "text": text
            })

            continue

        if block_type == "table_row":

            if block.get("duplicate_of") is not None:
                continue

            section_path = " > ".join(
                item["text"]
                for item in heading_stack
            )

            doc = Document(
                page_content=text,
                metadata={
                    "section": section_path,
                    "source": "data/schemes.md",
                    "block_id": block.get("id")
                }
            )

            documents.append(doc)

    output = [
        {
            "page_content": doc.page_content,
            "metadata": doc.metadata
        }
        for doc in documents
    ]

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"Hierarchical section documents: "
        f"{len(documents)}"
    )

    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_documents()