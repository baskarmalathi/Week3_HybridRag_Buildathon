import json
from pathlib import Path

file_path = Path("data/section_documents.json")

documents = json.loads(
    file_path.read_text(encoding="utf-8")
)

print(f"\nTotal Documents: {len(documents)}")

# Display unique section paths
sections = set()

for doc in documents:
    section = doc["metadata"].get("section", "")
    sections.add(section)

print("\nUNIQUE SECTION PATHS:\n")

for section in sorted(sections):
    print(section)

print("\nSAMPLE DOCUMENTS:\n")

for doc in documents:

    section = doc["metadata"].get("section", "")

    if section:
        print("SECTION:", section)
        print("CONTENT:", doc["page_content"][:120])
        print("-" * 50)