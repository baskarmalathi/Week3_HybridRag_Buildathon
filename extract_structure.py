import json
import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag, NavigableString


INPUT_FILE = Path("data/source.html")
OUTPUT_FILE = Path("data/structured_content.json")


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def extract_structure():

    html = INPUT_FILE.read_bytes()

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "noscript"
    ]):
        tag.decompose()

    blocks = []

    def add_block(block_type, text, **extra):

        text = clean_text(text)

        if not text:
            return

        blocks.append({
            "id": len(blocks) + 1,
            "type": block_type,
            "text": text,
            **extra
        })

    def walk(element):

        if isinstance(element, NavigableString):
            text = clean_text(str(element))

            if text:
                add_block("text", text)

            return

        if not isinstance(element, Tag):
            return

        # HTML headings
        if element.name in [
            "h1", "h2", "h3",
            "h4", "h5", "h6"
        ]:

            add_block(
                "heading",
                element.get_text(" ", strip=True),
                level=int(element.name[1])
            )

            return

        # Table rows
        if element.name == "tr":

            cells = element.find_all(
                ["td", "th"],
                recursive=False
            )

            if cells:

                values = [
                    clean_text(
                        cell.get_text(" ", strip=True)
                    )
                    for cell in cells
                ]

                add_block(
                    "table_row",
                    " | ".join(values),
                    cells=values
                )

            # Continue into nested tables
            for child in element.children:

                if isinstance(child, Tag):

                    if child.name in ["td", "th"]:

                        for nested in child.children:

                            if isinstance(nested, Tag):
                                if nested.name == "table":
                                    walk(nested)

            return

        # Paragraphs
        if element.name == "p":

            add_block(
                "paragraph",
                element.get_text(" ", strip=True)
            )

            return

        # Lists
        if element.name == "li":

            add_block(
                "list_item",
                element.get_text(" ", strip=True)
            )

            return

        # Traverse other elements
        for child in element.children:
            walk(child)

    walk(soup.body or soup)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            blocks,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("Structure extraction completed!")
    print(f"Total blocks: {len(blocks)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    extract_structure() 