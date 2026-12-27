import json
import networkx as nx

from pathlib import Path
from networkx.readwrite import json_graph


GRAPH_FILE = Path(
    "graph/tnau_knowledge_graph.json"
)

graph_data = json.loads(
    GRAPH_FILE.read_text(encoding="utf-8")
)

graph = json_graph.node_link_graph(
    graph_data,
    edges="links"
)

print("\nKnowledge Graph Loaded Successfully!")

print("Total Nodes:", graph.number_of_nodes())
print("Total Relationships:", graph.number_of_edges())

print("\nSample Nodes:")

for node, attributes in list(
    graph.nodes(data=True)
)[:10]:

    print(
        attributes.get("name"),
        "| Type:",
        attributes.get("label")
    )

print("\nSample Relationships:")

for source, target, attributes in list(
    graph.edges(data=True)
)[:10]:

    print(
        graph.nodes[source].get("name"),
        "--",
        attributes.get("relationship"),
        "-->",
        graph.nodes[target].get("name")
    )