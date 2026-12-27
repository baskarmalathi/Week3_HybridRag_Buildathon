import os
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

INPUT_FILE = Path("data/schemes.md")
OUTPUT_FILE = Path("data/schemes_normalized.md")


llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


def split_into_blocks(text):

    blocks = re.split(
        r"\n\s*\n",
        text
    )

    return [
        block.strip()
        for block in blocks
        if block.strip()
    ]


def normalize_block(block):

    # Preserve Markdown tables exactly
    if block.startswith("|"):
        return block

    # Preserve existing headings
    if block.startswith("#"):
        return block

    prompt = f"""
    You are a Markdown structure analyzer.

    Your task is to identify whether the following
    text represents a document heading, section
    heading, scheme heading, or ordinary content.

    Rules:

    1. Preserve all original information.
    2. Do not summarize.
    3. Do not invent facts.
    4. Do not change numerical values.
    5. If the text is a heading, convert it into
       an appropriate Markdown heading.
    6. If it is ordinary content, return it unchanged.
    7. Return only Markdown.

    TEXT:
    {block}
    """

    response = llm.invoke(prompt)

    return response.content.strip()


def normalize_markdown():

    text = INPUT_FILE.read_text(
        encoding="utf-8"
    )

    blocks = split_into_blocks(text)

    print(f"Total blocks: {len(blocks)}")

    normalized_blocks = []

    for index, block in enumerate(
        blocks,
        start=1
    ):

        print(
            f"Processing block {index}/{len(blocks)}"
        )

        normalized = normalize_block(block)

        normalized_blocks.append(normalized)

    OUTPUT_FILE.write_text(
        "\n\n".join(normalized_blocks),
        encoding="utf-8"
    )

    print(
        f"Normalized Markdown saved to: "
        f"{OUTPUT_FILE}"
    )


if __name__ == "__main__":
    normalize_markdown()