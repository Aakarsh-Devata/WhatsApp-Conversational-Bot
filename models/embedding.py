import ollama
from typing import List

class EmbeddingModel:
    def __init__(self, model_name: str = "nomic-embed-text"):
        self.model_name = model_name

    def get_embedding(self, text: str) -> List[float]:
        """
        Get embedding for a single string.
        """
        response = ollama.embeddings(model=self.model_name, prompt=text)
        return response['embedding']

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Get embeddings for a list of strings.
        """
        # Ollama python client might process one by one or batch depending on version.
        # Simple loop for now to be safe.
        return [self.get_embedding(t) for t in texts]
