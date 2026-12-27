import json
from pathlib import Path

blocks = json.loads(
    Path("data/cleaned_dom_content.json").read_text(
        encoding="utf-8"
    )
)

target_ids = {195, 197, 199, 201, 202, 203, 205}

for block in blocks:

    if block.get("id") in target_ids:

        print("\n" + "=" * 60)
        print("BLOCK ID:", block.get("id"))
        print("TYPE:", block.get("type"))
        print("HTML PATH:", block.get("html_path"))
        print("TEXT:", block.get("text", "")[:1000])