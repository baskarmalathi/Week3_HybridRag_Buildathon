import argparse
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup, NavigableString, Tag


OUTPUT_FILE = Path("data/schemes.md")


def clean_text(text):
    """Normalize whitespace without merging unrelated blocks."""
    return re.sub(r"\s+", " ", text).strip()


def escape_markdown(text):
    """Escape characters that break Markdown tables."""
    return text.replace("|", r"\|")


def extract_table(table):
    """Convert an HTML table into Markdown rows."""

    rows = []

    for tr in table.find_all("tr"):

        # Only process rows belonging to this table.
        if tr.find_parent("table") is not table:
            continue

        cells = tr.find_all(
            ["th", "td"],
            recursive=False
        )

        if not cells:
            continue

        values = [
            escape_markdown(
                clean_text(
                    cell.get_text(" ", strip=True)
                )
            )
            for cell in cells
        ]

        if any(values):
            rows.append(values)

    if not rows:
        return ""

    # Normalize column count
    column_count = max(len(row) for row in rows)

    rows = [
        row + [""] * (column_count - len(row))
        for row in rows
    ]

    markdown_rows = []

    for index, row in enumerate(rows):

        markdown_rows.append(
            "| " + " | ".join(row) + " |"
        )

        if index == 0:
            markdown_rows.append(
                "| " +
                " | ".join(["---"] * column_count) +
                " |"
            )

    return "\n".join(markdown_rows)


def extract_content(soup):
    """
    Extract readable content while avoiding
    flattening nested HTML layout tables.
    """

    content = []

    body = soup.body or soup

    # Remove unwanted elements
    for tag in body.find_all([
        "script",
        "style",
        "nav",
        "footer",
        "noscript"
    ]):
        tag.decompose()

    def process_element(element):

        if not isinstance(element, Tag):
            return

        # Headings
        if element.name in [
            "h1", "h2", "h3",
            "h4", "h5", "h6"
        ]:

            text = clean_text(
                element.get_text(" ", strip=True)
            )

            if text:
                level = int(element.name[1])
                content.append(
                    f"{'#' * level} {text}"
                )

            return

        # Paragraphs
        if element.name == "p":

            text = clean_text(
                element.get_text(" ", strip=True)
            )

            if text:
                content.append(text)

            return

        # Lists
        if element.name == "li":

            text = clean_text(
                element.get_text(" ", strip=True)
            )

            if text:
                content.append(f"- {text}")

            return

        # Tables
        if element.name == "table":

            # Detect nested tables
            nested_tables = element.find_all("table")

            if nested_tables:

                # Process child elements individually
                for child in element.children:
                    process_element(child)

            else:

                table_markdown = extract_table(element)

                if table_markdown:
                    content.append(table_markdown)

            return

        # Process other containers recursively
        for child in element.children:
            process_element(child)

    process_element(body)

    return "\n\n".join(content)

def scrape_website(url):

    print(f"Scraping: {url}")

    response = requests.get(
        url,
        timeout=30,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    response.raise_for_status()
    # Preserve original HTML for structural extraction
    raw_html_file = Path("data/source.html")

    raw_html_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    raw_html_file.write_bytes(
        response.content
    )

    print(f"Raw HTML saved to: {raw_html_file}")
    
    if response.encoding is None:
        response.encoding = response.apparent_encoding

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    markdown = extract_content(soup)

    if not markdown.strip():
        raise ValueError(
            "No meaningful content extracted."
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        f"# Extracted Website Content\n\n"
        f"Source: {url}\n\n"
        f"{markdown}",
        encoding="utf-8"
    )

    print("Scraping completed successfully!")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--url",
        required=True,
        help="Website URL to scrape"
    )

    args = parser.parse_args()

    scrape_website(args.url)