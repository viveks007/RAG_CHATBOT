import json
import os
from typing import List, Tuple

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer


def load_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    return SentenceTransformer(model_name)


def load_faiss(index_path: str = "index/faiss.index") -> faiss.Index:
    if not os.path.exists(index_path):
        raise FileNotFoundError(f"FAISS index not found at {index_path}")
    return faiss.read_index(index_path)


def load_metadata(metadata_path: str = "index/metadata.json") -> List[dict]:
    if not os.path.exists(metadata_path):
        return []
    with open(metadata_path, "r", encoding="utf-8") as f:
        return json.load(f)


def embed_texts(model: SentenceTransformer, texts: List[str]) -> np.ndarray:
    return model.encode(texts, convert_to_numpy=True)


def search(index: faiss.Index, query_embedding: np.ndarray, k: int = 5) -> Tuple[List[int], List[float]]:
    if query_embedding.ndim == 1:
        query_embedding = np.expand_dims(query_embedding, axis=0)
    query_embedding = query_embedding.astype('float32')
    distances, indices = index.search(query_embedding, k)
    return indices[0].tolist(), distances[0].tolist()


def get_snippet(text: str, match: str = None, context: int = 120) -> str:
    """Return a short quoted snippet around `match` if found, else a leading excerpt.

    - If `match` is provided, search case-insensitively and extract ~`context` chars around first match.
    - Wrap the matched substring in quotes to make it clear in UIs and reports.
    """
    if not text:
        return ""
    if match:
        low_text = text.lower()
        low_match = match.lower()
        idx = low_text.find(low_match)
        if idx != -1:
            start = max(0, idx - context)
            end = min(len(text), idx + len(match) + context)
            snippet = text[start:end].strip()
            # replace the first occurrence (case-sensitive) of the match with quoted form
            # attempt to find the original-casing substring
            orig_sub = text[idx: idx + len(match)]
            if orig_sub:
                snippet = snippet.replace(orig_sub, f'"{orig_sub}"', 1)
            else:
                snippet = snippet.replace(text[idx: idx + len(match)].strip(), f'"{match}"', 1)
            return snippet.replace('\n', ' ')

    # fallback: return first 2*context chars
    fallback = text[: max(200, context * 2)].strip().replace('\n', ' ')
    return fallback


def retrieve_with_citations(query: str, model: SentenceTransformer, index: faiss.Index, metadata: List[dict], k: int = 5):
    """Embed `query`, search `index`, and return list of results with source and a short snippet.

    Each result: {"id": idx, "source": source, "snippet": snippet, "text": full_text, "dist": distance}
    Requires `metadata` to contain items with keys `source` and `text`.
    """
    emb = embed_texts(model, [query])[0]
    ids, dists = search(index, emb, k=k)
    results = []
    for idx, dist in zip(ids, dists):
        item = metadata[idx] if idx < len(metadata) else None
        if item:
            source = item.get('source') or item.get('file') or ''
            text = item.get('text', '')
            snippet = get_snippet(text, match=query, context=120)
        else:
            source = ''
            text = ''
            snippet = ''
        results.append({"id": idx, "source": source, "snippet": snippet, "text": text, "dist": dist})
    return results
