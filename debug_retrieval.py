from hybrid_rag import HybridRAG

rag = HybridRAG()

query = "List all schemes for Karnataka"

# Retrieve all available FAISS chunks
total_chunks = rag.vectorstore.index.ntotal

print(f"\nTotal vectors in FAISS: {total_chunks}")

results = rag.retrieve_vector(
    query,
    k=total_chunks
)

schemes = [
    "Rashtriya Krishi Vikas Yojana",
    "National Agricultural Insurance Scheme",
    "Minikit Programme for Rice",
    "Promotion of Integrated Pest Management",
    "Gramin Bhandaran Yoj",
    "Pledge Loan Scheme"
]

print("\nChecking Karnataka schemes in retrieved chunks:\n")

combined_text = "\n".join(
    item["content"] for item in results
).lower()

for scheme in schemes:

    if scheme.lower() in combined_text:
        print(f"FOUND: {scheme}")
    else:
        print(f"MISSING: {scheme}")