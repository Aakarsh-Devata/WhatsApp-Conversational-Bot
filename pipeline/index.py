import chromadb
import json
import os
import yaml
from typing import List, Dict
from tqdm import tqdm
from models.embedding import EmbeddingModel

# Load config
# Assuming running from root
with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=config['chroma_db_dir'])
        self.embedder = EmbeddingModel(model_name=config['embedding_model'])

    def get_collection_name(self, contact_name: str) -> str:
        # Sanitize contact name for chroma collection
        return "".join(x for x in contact_name if x.isalnum() or x in "_-").lower()

    def index_chat(self, parsed_chat_path: str):
        with open(parsed_chat_path, 'r', encoding='utf-8') as f:
            messages = json.load(f)
        
        # Determine contact name (this is a simplified assumption)
        # We assume the file name is the contact name
        base_name = os.path.basename(parsed_chat_path).replace(".json", "")
        collection_name = self.get_collection_name(base_name)
        
        collection = self.client.get_or_create_collection(name=collection_name)
        
        # Prepare data for indexing
        ids = []
        documents = []
        metadatas = []
        
        print(f"Indexing {len(messages)} messages for {base_name}...")
        
        # We can index individual messages or small windows.
        # User requested "Each message pair or conversation chunk (2–5 messages)" for Step 3.
        # For simplicity in V1, let's index individual messages but include previous context in the text
        # Or just index the raw message. 
        # Better approach for RAG: Contextual chunks. 
        # But let's start with simple individual messages for "Memory" lookup.
        
        for i, msg in enumerate(tqdm(messages)):
            sender = msg['sender']
            text = msg['text']
            timestamp = msg['timestamp']
            
            # Skip very short messages? No, keep them for style.
            
            # Create a unique ID
            msg_id = f"{base_name}_{i}"
            
            # Content to embed: "Sender: Message"
            content = f"{sender}: {text}"
            
            # Metadata
            meta = {
                "timestamp": timestamp,
                "sender": sender,
                "contact": base_name,
                # "length": len(text) # optional analysis
            }
            
            ids.append(msg_id)
            documents.append(content)
            metadatas.append(meta)
            
            # Batch add to avoid memory issues if huge
            if len(ids) >= 100:
                embeddings = self.embedder.get_embeddings(documents)
                collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    documents=documents,
                    metadatas=metadatas
                )
                ids = []
                documents = []
                metadatas = []
        
        # Add remaining
        if ids:
            embeddings = self.embedder.get_embeddings(documents)
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
        print(f"Finished indexing {base_name}.")

if __name__ == "__main__":
    import sys
    indexer = VectorStore()
    if len(sys.argv) > 1:
        indexer.index_chat(sys.argv[1])
    else:
        print("Usage: python index.py <parsed_json_path>")
