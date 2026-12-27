import json
from pathlib import Path

file_path = Path("data/cleaned_dom_content.json")

blocks = json.loads(
    file_path.read_text(encoding="utf-8")
)

print("\nExtracted Heading Levels:\n")

for block in blocks:

    if block.get("type") == "heading":

        print(
            f"Level {block.get('level')} : "
            f"{block.get('text')}"
        )