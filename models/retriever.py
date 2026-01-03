import chromadb
import yaml
from models.embedding import EmbeddingModel

with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

class Retriever:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=config['chroma_db_dir'])
        self.embedder = EmbeddingModel(model_name=config['embedding_model'])

    def query(self, contact_name: str, query_text: str, k: int = 5):
        # Sanitize name to match collection
        collection_name = "".join(x for x in contact_name if x.isalnum() or x in "_-").lower()
        
        try:
            collection = self.client.get_collection(name=collection_name)
        except ValueError:
            print(f"Collection {collection_name} not found.")
            return []

        query_emb = self.embedder.get_embedding(query_text)
        
        results = collection.query(
            query_embeddings=[query_emb],
            n_results=k
        )
        
        # Flatten results
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]
        
        return list(zip(documents, metadatas))
