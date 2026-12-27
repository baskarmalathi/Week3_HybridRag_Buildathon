import json
import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag


INPUT_FILE = Path("data/source.html")
OUTPUT_FILE = Path("data/dom_content.json")


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def extract_content():

    soup = BeautifulSoup(
        INPUT_FILE.read_bytes(),
        "html.parser"
    )

    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "noscript"
    ]):
        tag.decompose()

    blocks = []
    def get_html_path(element):
        parts = []

        current = element

        while current and isinstance(current, Tag):

            parts.append(current.name)

            current = current.parent

        return "/" + "/".join(reversed(parts))

    def add_block(block_type, text, element=None, **extra):

        text = clean_text(text)

        if not text:
            return

        html_path = None

        if element is not None:
            html_path = get_html_path(element)

        blocks.append({
            "id": len(blocks) + 1,
            "type": block_type,
            "text": text,
            "html_path": html_path,
            **extra
        })

    def is_legacy_heading(tag):

        if tag.name not in ["strong", "b"]:
            return False

        text = clean_text(
            tag.get_text(" ", strip=True)
        )

        if not text or len(text) > 100:
            return False

        # Avoid table column headers
        if tag.find_parent("th"):
            return False

        parent_cell = tag.find_parent("td")

        if parent_cell:

            # Detect heading preceding nested table
            if parent_cell.find("table"):
                return True

        # Detect enlarged legacy font
        font = tag.find_parent("font")

        if font:

            size = font.get("size", "")

            if size.startswith("+"):
                return True

        return False

    def walk(element):

        if not isinstance(element, Tag):
            return

        # Standard headings
        if element.name in [
            "h1", "h2", "h3",
            "h4", "h5", "h6"
        ]:

            add_block(
                "heading",
                element.get_text(" ", strip=True),
                element=element,
                level=int(element.name[1])
            )

            return

        # Legacy headings
        if is_legacy_heading(element):

            # Determine logical heading level
            font = element.find_parent("font")

            heading_level = 2 if font and str(font.get("size", "")).startswith("+") else 3

            add_block(
                "heading",
                element.get_text(" ", strip=True),
                element=element,
                level=heading_level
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

                # Avoid layout rows containing nested tables
                if not element.find("table"):

                    add_block(
                        "table_row",
                        " | ".join(values),
                        element=element,
                        cells=values
                    )

            # Continue traversing for headings
            # and nested tables
            for child in element.children:
                walk(child)

            return

        # Paragraphs
        if element.name == "p":

            # Process nested elements first so
            # headings inside paragraphs are detected.

            has_heading = bool(
                element.find(["strong", "b", "h1", "h2", "h3"])
            )

            if has_heading:

                for child in element.children:
                    walk(child)

                return

            # Avoid duplicate table-row content
            if element.find_parent("tr"):
                return

            add_block(
                "paragraph",
                element.get_text(" ", strip=True)
            )

            return

        # Traverse containers
        for child in element.children:
            walk(child)

    walk(soup.body or soup)

    OUTPUT_FILE.write_text(
        json.dumps(
            blocks,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("Improved DOM extraction completed!")
    print(f"Total blocks: {len(blocks)}")


if __name__ == "__main__":
    extract_content()