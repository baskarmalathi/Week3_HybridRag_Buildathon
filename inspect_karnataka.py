from pathlib import Path

file_path = Path("data/schemes.md")

text = file_path.read_text(encoding="utf-8")

lines = text.splitlines()

print("\nSearching for Karnataka...\n")

found = False

for i, line in enumerate(lines):

    if "karnataka" in line.lower():

        found = True

        print(f"\nKarnataka found at line {i + 1}")

        start = max(0, i - 5)
        end = min(len(lines), i + 25)

        for j in range(start, end):
            print(f"{j + 1}: {lines[j]}")

        print("\n" + "=" * 50)

if not found:
    print("Karnataka not found in schemes.md")
