"""Retrieval over the markdown policy files, backed by a persistent ChromaDB collection.

``chromadb`` and ``sentence-transformers`` are imported optionally so that the rest of the
package (and the unit tests, which mock this module) can be used without them installed.
"""

from pathlib import Path

from mcp_agent.config.settings import CONFIG

try:
    import chromadb
    from chromadb.utils import embedding_functions
except ImportError:  # pragma: no cover - exercised only when the RAG extras are missing
    chromadb = None
    embedding_functions = None


class KnowledgeBase:
    def __init__(
        self,
        knowledge_dir: str | Path | None = None,
        chroma_path: str | Path | None = None,
        embedding_model: str | None = None,
    ):
        if chromadb is None or embedding_functions is None:
            raise ImportError(
                "chromadb and sentence-transformers are required for the knowledge base: "
                "pip install -e . (or pip install chromadb sentence-transformers)"
            )

        self.knowledge_dir = Path(knowledge_dir or CONFIG.knowledge_dir)
        self.chroma_path = Path(chroma_path or CONFIG.chroma_path)
        self.chroma_path.mkdir(parents=True, exist_ok=True)

        # Downloads the sentence-transformers model from the Hugging Face Hub on first use.
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embedding_model or CONFIG.embedding_model
        )
        self.client = chromadb.PersistentClient(path=str(self.chroma_path))
        self.collection = None

    def load(self):
        """Load or create collection"""
        self.collection = self.client.get_or_create_collection(
            name="support_knowledge", embedding_function=self.embedding_fn
        )
        return self

    def index_documents(self) -> int:
        """Index all markdown files, one chunk per ``##`` section."""
        documents = []
        metadatas = []
        ids = []

        md_files = sorted(self.knowledge_dir.glob("*.md"))
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")

            # Split by sections
            sections = content.split("\n## ")
            for i, section in enumerate(sections):
                if section.strip():
                    doc_id = f"{md_file.stem}_{i}"
                    documents.append(section.strip())
                    metadatas.append({"source": md_file.stem, "section": i})
                    ids.append(doc_id)

        if documents:
            # Clear and re-add
            existing = self.collection.get()["ids"]
            if existing:
                self.collection.delete(ids=existing)

            self.collection.add(documents=documents, metadatas=metadatas, ids=ids)

        print(f"Indexed {len(documents)} sections from {len(md_files)} files")
        return len(documents)

    def search(self, query: str, n_results: int = 3) -> list[dict]:
        """Search knowledge base"""
        results = self.collection.query(query_texts=[query], n_results=n_results)

        documents = []
        for i, doc in enumerate(results["documents"][0]):
            documents.append(
                {
                    "content": doc,
                    "source": results["metadatas"][0][i]["source"],
                    "distance": results["distances"][0][i] if results["distances"] else None,
                }
            )

        return documents


def init_knowledge_base() -> KnowledgeBase:
    kb = KnowledgeBase()
    kb.load()
    kb.index_documents()
    return kb


if __name__ == "__main__":
    kb = init_knowledge_base()
    results = kb.search("How do I get a refund?")
    for r in results:
        print(f"\n[{r['source']}] (distance: {r['distance']:.3f})")
        print(r["content"][:200])
