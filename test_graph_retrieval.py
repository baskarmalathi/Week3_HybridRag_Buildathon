from hybrid_rag import HybridRAG


rag = HybridRAG()

query = input(
    "Enter an entity or question: "
).strip()

results = rag.retrieve_graph(query)

print(
    f"\nRelationships found: {len(results)}"
)

for index, item in enumerate(
    results,
    start=1
):

    print(f"\nRelationship {index}")

    print(
        item["source"],
        "--",
        item["relationship"],
        "-->",
        item["target"]
    )

    print(
        "Source Chunk:",
        item.get("source_chunk")
    )

    print(
        "Section:",
        item.get("section")
    )   