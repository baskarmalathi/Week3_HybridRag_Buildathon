import json
import os
from pathlib import Path

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS


load_dotenv()

INPUT_FILE = Path("data/record_chunks.json")
VECTORSTORE_DIR = Path("vectorstore/faiss_index")


def build_vectorstore():

    records = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    documents = []

    for record in records:

        content = record["page_content"]
        metadata = record["metadata"]

        # Add section and title to embedding text
        section = metadata.get("section", "")
        title = metadata.get("record_title") or ""

        text = (
            f"Section: {section}\n"
            f"Record: {title}\n\n"
            f"{content}"
        )

        documents.append(
            Document(
                page_content=text,
                metadata=metadata
            )
        )

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vectorstore = FAISS.from_documents(
        documents,
        embeddings
    )

    VECTORSTORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vectorstore.save_local(
        str(VECTORSTORE_DIR)
    )

    print("FAISS rebuilt successfully!")
    print(f"Total indexed records: {len(documents)}")


if __name__ == "__main__":
    build_vectorstore()