from hybrid_rag import HybridRAG

rag = HybridRAG()

query = "List all schemes for Karnataka"

schemes = [
    "Rashtriya Krishi Vikas Yojana",
    "National Agricultural Insurance Scheme",
    "Minikit Programme for Rice",
    "Promotion of Integrated Pest Management",
    "Gramin Bhandaran Yoj",
    "Pledge Loan Scheme"
]

for k in [4, 10, 15, 20, 30]:

    results = rag.retrieve_vector(query, k=k)

    combined_text = "\n".join(
        item["content"] for item in results
    ).lower()

    print(f"\n{'=' * 40}")
    print(f"TOP {k} RETRIEVED CHUNKS")
    print(f"{'=' * 40}")

    found_count = 0

    for scheme in schemes:

        if scheme.lower() in combined_text:
            print(f"FOUND: {scheme}")
            found_count += 1
        else:
            print(f"MISSING: {scheme}")

    print(f"\nTotal schemes found: {found_count}/6")