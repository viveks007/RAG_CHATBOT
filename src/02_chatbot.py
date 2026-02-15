"""Simple REPL that loads the FAISS index and returns nearest field notes for a query.

Outputs file name + a short quoted snippet for each retrieved item.
"""
from src.utils import load_model, load_faiss, load_metadata, retrieve_with_citations


def main():
    model = load_model()
    index = load_faiss()
    metadata = load_metadata()

    print("Loaded index and metadata. Type a query (or 'exit').")
    while True:
        q = input("Query> ").strip()
        if not q or q.lower() in ("exit", "quit"):
            break
        results = retrieve_with_citations(q, model, index, metadata, k=5)

        print("Top results (file + quoted snippet):")
        for rank, r in enumerate(results, start=1):
            src = r.get('source') or '-'
            dist = r.get('dist')
            snippet = r.get('snippet', '')
            print(f"{rank}. {src}  (dist={dist:.4f})")
            print(f"   {snippet}\n")


if __name__ == '__main__':
    main()
