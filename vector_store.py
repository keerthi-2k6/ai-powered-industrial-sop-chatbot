import os
import json
import numpy as np
import faiss
import logging
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional

# Configure logging
logger = logging.getLogger(__name__)

INDEX_DIR = 'index_data'

class VectorStore:
    def __init__(self, index_dir=INDEX_DIR, model_name='all-MiniLM-L6-v2'):
        self.index_dir = index_dir
        self.model_name = model_name
        self.model = None
        self.index = None
        self.texts = []
        self.metadatas = []
        self._initialize_model()
        self._load()

    def _initialize_model(self):
        """Initialize the sentence transformer model"""
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Sentence transformer model '{self.model_name}' loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load sentence transformer model: {e}")
            self.model = None

    def _load(self):
        """Load the FAISS index and metadata"""
        meta_path = os.path.join(self.index_dir, 'meta.json')
        index_path = os.path.join(self.index_dir, 'faiss.index')

        # Check if files exist
        if not os.path.exists(meta_path) or not os.path.exists(index_path):
            logger.warning("VectorStore load warning: meta.json or faiss.index missing.")
            return

        try:
            # Load metadata
            with open(meta_path, 'r', encoding='utf-8') as fh:
                meta = json.load(fh)
            self.texts = meta.get('texts', [])
            self.metadatas = meta.get('metadatas', [])
            logger.info(f"Loaded {len(self.texts)} text chunks from metadata")

            # Load FAISS index
            self.index = faiss.read_index(index_path)
            logger.info("FAISS index loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
            self.index = None
            self.texts = []
            self.metadatas = []

    def is_ready(self) -> bool:
        """Return True when embeddings and FAISS index are ready for querying."""
        return self.model is not None and self.index is not None and len(self.texts) > 0

    def query(self, query: str, topk: int = 5) -> List[Dict]:
        """Query the vector store for similar documents"""
        try:
            if not self.is_ready():
                logger.warning("Vector store not ready for querying")
                return []

            # Generate query embedding
            qvec = self.model.encode([query], convert_to_numpy=True)
            faiss.normalize_L2(qvec)

            # Search FAISS index
            D, I = self.index.search(qvec, topk)
            results = []
            
            for score, idx in zip(D[0], I[0]):
                if idx < 0 or idx >= len(self.texts):
                    continue
                results.append({
                    'score': float(score),
                    'text': self.texts[idx],
                    'meta': self.metadatas[idx]
                })
            
            logger.info(f"Query returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error during vector store query: {e}")
            return [{"text": f"Query failed: {str(e)}", "meta": {"source": "error"}, "score": 0}]
