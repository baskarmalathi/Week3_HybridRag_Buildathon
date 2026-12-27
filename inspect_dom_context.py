import json
from pathlib import Path


INPUT_FILE = Path("data/cleaned_dom_content.json")


def inspect_context():

    blocks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    print(f"Total blocks: {len(blocks)}")

    # Display blocks that appear to be headings
    for index, block in enumerate(blocks):

        if block.get("type") == "heading":

            print("\n" + "=" * 60)

            print("HEADING:")
            print(block.get("text"))

            print("HTML PATH:")
            print(block.get("html_path", "Not recorded"))

            print("\nNEXT BLOCKS:")

            for next_block in blocks[
                index + 1:index + 6
            ]:

                print(
                    next_block.get("type"),
                    ":",
                    next_block.get("text", "")[:200]
                )


if __name__ == "__main__":
    inspect_context()