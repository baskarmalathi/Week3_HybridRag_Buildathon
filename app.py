import streamlit as st

from hybrid_rag import HybridRAG


# -----------------------------------------
# Page Configuration
# -----------------------------------------

st.set_page_config(
    page_title="TNAU Hybrid RAG Chatbot",
    page_icon="🌾",
    layout="wide"
)


# -----------------------------------------
# Load Hybrid RAG
# -----------------------------------------

@st.cache_resource
def load_rag():
    return HybridRAG()


# -----------------------------------------
# Sidebar
# -----------------------------------------

with st.sidebar:

    st.title("⚙️ Retrieval Settings")

    st.markdown("### Hybrid RAG Controls")

    use_vector = st.toggle(
        "🔍 Enable Vector Retrieval (FAISS)",
        value=True
    )

    use_graph = st.toggle(
        "🕸️ Enable Knowledge Graph (NetworkX)",
        value=True
    )

    show_sources = st.toggle(
        "📚 Show Retrieved Sources",
        value=True
    )

    st.divider()

    st.markdown("### Retrieval Mode")

    if use_vector and use_graph:
        st.success("Hybrid RAG Enabled")

    elif use_vector:
        st.info("Vector RAG Only")

    elif use_graph:
        st.info("Knowledge Graph RAG Only")

    else:
        st.warning("Enable at least one retrieval method.")

    st.divider()

    if st.button(
        "🧹 Clear Chat History",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.caption(
        "Powered by Streamlit, LangChain, "
        "OpenAI, FAISS and NetworkX"
    )


# -----------------------------------------
# Main Interface
# -----------------------------------------

st.title("🌾 TNAU Agricultural Schemes Chatbot")

st.markdown(
    """
    Ask questions about **Tamil Nadu agricultural schemes**
    using Hybrid Retrieval-Augmented Generation.

    This chatbot combines:

    - **FAISS:** Semantic document retrieval
    - **NetworkX:** Knowledge Graph retrieval
    - **OpenAI:** Answer generation
    """
)

st.divider()


# -----------------------------------------
# Initialize Chat History
# -----------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# -----------------------------------------
# Display Chat History
# -----------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display retrieved sources
        if message["role"] == "assistant":

            if show_sources:

                vector_results = message.get(
                    "vector_results", []
                )

                graph_results = message.get(
                    "graph_results", []
                )

                if vector_results:

                    with st.expander(
                        "📚 Vector Retrieval Sources"
                    ):

                        for item in vector_results:

                            st.markdown(
                                f"**Chunk ID:** "
                                f"{item['chunk_id']}"
                            )

                            st.markdown(
                                f"**Source:** "
                                f"{item['source']}"
                            )

                            st.write(item["content"])

                            st.divider()

                if graph_results:

                    with st.expander(
                        "🕸️ Knowledge Graph Relationships"
                    ):

                        for item in graph_results:

                            st.write(
                                f"{item['source']} "
                                f"→ {item['relationship']} "
                                f"→ {item['target']}"
                            )


# -----------------------------------------
# Chat Input
# -----------------------------------------

question = st.chat_input(
    "Ask about Tamil Nadu agricultural schemes..."
)


if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner(
            "Searching TNAU schemes knowledge base..."
        ):

            try:

                rag = load_rag()

                result = rag.ask(
                    query=question,
                    use_vector=use_vector,
                    use_graph=use_graph
                )

                answer = result["answer"]

                st.markdown(answer)

                # Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "vector_results": result[
                        "vector_results"
                    ],
                    "graph_results": result[
                        "graph_results"
                    ]
                })

                # Display sources immediately
                if show_sources:

                    if result["vector_results"]:

                        with st.expander(
                            "📚 Vector Retrieval Sources"
                        ):

                            for item in result[
                                "vector_results"
                            ]:

                                st.markdown(
                                    f"**Chunk:** "
                                    f"{item['chunk_id']}"
                                )

                                st.markdown(
                                    f"**Source:** "
                                    f"{item['source']}"
                                )

                                st.write(
                                    item["content"]
                                )

                                st.divider()

                    if result["graph_results"]:

                        with st.expander(
                            "🕸️ Knowledge Graph Relationships"
                        ):

                            for item in result[
                                "graph_results"
                            ]:

                                st.write(
                                    f"{item['source']} "
                                    f"→ "
                                    f"{item['relationship']} "
                                    f"→ "
                                    f"{item['target']}"
                                )

            except Exception as e:

                st.error(
                    f"Error generating response: {e}"
                )