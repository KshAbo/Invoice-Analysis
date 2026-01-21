from sentence_transformers import SentenceTransformer
import numpy as np

class Embedder:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed(self, texts):
        """
        texts: list[str]
        returns np.ndarray
        """
        return self.model.encode(texts, normalize_embeddings=True)

    def similarity(self, emb1, emb2):
        return float(np.dot(emb1, emb2))
