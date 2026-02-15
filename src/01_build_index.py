"""Build a FAISS index from text files in data/field_notes.

Saves:
- index/faiss.index
- index/metadata.json
"""
import os
import glob
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss


def load_texts(folder="data/field_notes"):
    paths = sorted(glob.glob(os.path.join(folder, "*.txt")))
    texts = []
    sources = []
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            texts.append(f.read())
            sources.append(os.path.basename(p))
    return texts, sources


def build_and_save_index(texts, sources, model_name="all-MiniLM-L6-v2", index_path="index/faiss.index", metadata_path="index/metadata.json"):
    model = SentenceTransformer(model_name)
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(np.asarray(embeddings).astype('float32'))

    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    faiss.write_index(index, index_path)

    metadata = []
    for i, (src, txt) in enumerate(zip(sources, texts)):
        metadata.append({"id": i, "source": src, "text": txt})

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"Saved index -> {index_path}")
    print(f"Saved metadata -> {metadata_path}")


def main():
    texts, sources = load_texts()
    if not texts:
        print("No text files found in data/field_notes. Add files and try again.")
        return
    build_and_save_index(texts, sources)


if __name__ == '__main__':
    main()
