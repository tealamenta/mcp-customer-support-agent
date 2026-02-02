import chromadb
from chromadb.utils import embedding_functions
from pathlib import Path
from typing import List, Dict


class KnowledgeBase:
    def __init__(self, knowledge_dir: str = "data/knowledge", chroma_path: str = "data/chroma"):
        self.knowledge_dir = Path(knowledge_dir)
        self.chroma_path = Path(chroma_path)
        self.chroma_path.mkdir(parents=True, exist_ok=True)
        
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.client = chromadb.PersistentClient(path=str(self.chroma_path))
        self.collection = None
    
    def load(self):
        """Load or create collection"""
        self.collection = self.client.get_or_create_collection(
            name="support_knowledge",
            embedding_function=self.embedding_fn
        )
        return self
    
    def index_documents(self):
        """Index all markdown files"""
        documents = []
        metadatas = []
        ids = []
        
        for md_file in self.knowledge_dir.glob("*.md"):
            content = md_file.read_text()
            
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
            try:
                self.collection.delete(ids=self.collection.get()["ids"])
            except:
                pass
            
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
        
        print(f"Indexed {len(documents)} sections from {len(list(self.knowledge_dir.glob('*.md')))} files")
        return len(documents)
    
    def search(self, query: str, n_results: int = 3) -> List[Dict]:
        """Search knowledge base"""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        documents = []
        for i, doc in enumerate(results["documents"][0]):
            documents.append({
                "content": doc,
                "source": results["metadatas"][0][i]["source"],
                "distance": results["distances"][0][i] if results["distances"] else None
            })
        
        return documents


def init_knowledge_base():
    kb = KnowledgeBase()
    kb.load()
    kb.index_documents()
    return kb


if __name__ == "__main__":
    kb = init_knowledge_base()
    results = kb.search("How do I get a refund?")
    for r in results:
        print(f"\n[{r['source']}] (distance: {r['distance']:.3f})")
        print(r['content'][:200])
