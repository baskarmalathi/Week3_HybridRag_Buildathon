import os
import json
import networkx as nx

from pathlib import Path
from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_openai import ChatOpenAI
from langchain_experimental.graph_transformers import LLMGraphTransformer
from networkx.readwrite import json_graph


# -----------------------------------------
# Configuration
# -----------------------------------------

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise ValueError(
        "OPENAI_API_KEY not found in .env file"
    )

INPUT_FILE = Path("data/record_chunks.json")

GRAPH_FILE = Path(
    "graph/tnau_knowledge_graph.json"
)


# -----------------------------------------
# Load Record-Aware Documents
# -----------------------------------------

def load_documents():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    records = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    documents = []

    for index, record in enumerate(records, start=1):

        metadata = record.get("metadata", {}).copy()

        section = metadata.get("section", "")

        title = metadata.get("record_title") or ""

        content = record.get(
            "page_content", ""
        ).strip()

        if not content:
            continue

        # Include source context for entity extraction
        document_text = (
            f"Section: {section}\n"
            f"Record Title: {title}\n\n"
            f"{content}"
        )

        metadata["chunk_id"] = metadata.get(
            "chunk_id", index
        )

        documents.append(
            Document(
                page_content=document_text,
                metadata=metadata
            )
        )

    print(
        f"Total documents loaded: {len(documents)}"
    )

    return documents


# -----------------------------------------
# Initialize LLM Graph Transformer
# -----------------------------------------

def initialize_graph_transformer():

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=API_KEY
    )

    transformer = LLMGraphTransformer(
        llm=llm,

        allowed_nodes=[
            "Scheme",
            "State",
            "Department",
            "Official",
            "Benefit",
            "Subsidy",
            "Eligibility",
            "Farmer",
            "Crop",
            "Organization"
        ],

        allowed_relationships=[
            "AVAILABLE_IN",
            "IMPLEMENTED_BY",
            "PROVIDES",
            "HAS_SUBSIDY",
            "HAS_ELIGIBILITY",
            "BENEFITS",
            "APPLIES_TO",
            "RELATED_TO"
        ],

        strict_mode=True
    )

    return transformer


# -----------------------------------------
# Build NetworkX Knowledge Graph
# -----------------------------------------

def build_knowledge_graph():

    print("\nStarting Knowledge Graph Creation...")

    documents = load_documents()

    if not documents:
        raise ValueError(
            "No valid documents found"
        )

    transformer = initialize_graph_transformer()

    print(
        "\nExtracting entities and relationships..."
    )

    graph_documents = (
        transformer.convert_to_graph_documents(
            documents
        )
    )

    # MultiDiGraph supports multiple relationships
    # between the same two entities.
    graph = nx.MultiDiGraph()

    for graph_doc in graph_documents:

        source_metadata = (
            graph_doc.source.metadata
            if graph_doc.source
            else {}
        )

        chunk_id = source_metadata.get(
            "chunk_id"
        )

        section = source_metadata.get(
            "section", ""
        )

        # ---------------------------------
        # Add Entities
        # ---------------------------------

        for node in graph_doc.nodes:

            # Include entity type in identifier
            # to avoid merging different node types.
            node_key = (
                node.type,
                node.id
            )

            properties = (
                node.properties or {}
            ).copy()

            graph.add_node(
                node_key,
                label=node.type,
                name=node.id,
                **properties
            )

            # Track source chunks
            existing_chunks = graph.nodes[
                node_key
            ].get("source_chunks", [])

            if chunk_id not in existing_chunks:
                existing_chunks.append(chunk_id)

            graph.nodes[node_key][
                "source_chunks"
            ] = existing_chunks

        # ---------------------------------
        # Add Relationships
        # ---------------------------------

        for relationship in graph_doc.relationships:

            source_key = (
                relationship.source.type,
                relationship.source.id
            )

            target_key = (
                relationship.target.type,
                relationship.target.id
            )

            graph.add_edge(
                source_key,
                target_key,
                relationship=relationship.type,
                source_chunk=chunk_id,
                section=section
            )

    print(
        f"\nTotal Nodes: {graph.number_of_nodes()}"
    )

    print(
        f"Total Relationships: {graph.number_of_edges()}"
    )

    # ---------------------------------
    # Save Graph as JSON
    # ---------------------------------

    GRAPH_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    graph_data = json_graph.node_link_data(
        graph,
        edges="links"
    )

    GRAPH_FILE.write_text(
        json.dumps(
            graph_data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        "\nKnowledge Graph saved successfully!"
    )

    print(
        f"Graph location: {GRAPH_FILE}"
    )


# -----------------------------------------
# Main
# -----------------------------------------

if __name__ == "__main__":
    build_knowledge_graph()