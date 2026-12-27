from hybrid_rag import HybridRAG

rag = HybridRAG()

query = "List all schemes for Karnataka"

results = rag.retrieve_adaptive(query)

print("\nRELEVANT CHUNKS:\n")

for item in results:

    print(
        f"Chunk ID: {item['chunk_id']}"
    )

    print(
        f"Source: {item['source']}"
    )

    print(
        item["content"][:300]
    )

    print("-" * 50)