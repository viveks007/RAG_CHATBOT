#!/usr/bin/env python
"""Quick test of the retrieval pipeline with citations."""
from src.utils import load_model, load_faiss, load_metadata, retrieve_with_citations

print('Loading resources...')
model = load_model()
index = load_faiss()
metadata = load_metadata()

# Example 1: Board-relevant query about operational risk
query1 = "Why is a district operationally risky?"
print(f"\n=== EXAMPLE 1 ===\nQuery: {query1}\n")
results = retrieve_with_citations(query1, model, index, metadata, k=3)
for i, r in enumerate(results, 1):
    print(f"{i}. {r['source']} (distance={r['dist']:.3f})")
    print(f"   {r['snippet']}\n")

# Example 2: Budget/schedule impact query
query2 = "What are the schedule impacts and budget pressures?"
print(f"\n=== EXAMPLE 2 ===\nQuery: {query2}\n")
results = retrieve_with_citations(query2, model, index, metadata, k=3)
for i, r in enumerate(results, 1):
    print(f"{i}. {r['source']} (distance={r['dist']:.3f})")
    print(f"   {r['snippet']}\n")

# Example 3: Mitigation actions query
query3 = "What mitigation actions are proposed for staffing issues?"
print(f"\n=== EXAMPLE 3 ===\nQuery: {query3}\n")
results = retrieve_with_citations(query3, model, index, metadata, k=3)
for i, r in enumerate(results, 1):
    print(f"{i}. {r['source']} (distance={r['dist']:.3f})")
    print(f"   {r['snippet']}\n")
