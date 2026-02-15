"""Evidence-grounded evaluation script.

Loads `data/gold_questions.json` (which contains examples with `expected_answer` and `evidence` hints),
performs retrieval and returns Recall@k, coverage, and failure modes. Also prints example Q&As
with file+snippet citations.
"""
import json
import os
from collections import defaultdict, Counter
from typing import List

from src.utils import load_model, load_faiss, load_metadata, retrieve_with_citations, get_snippet


def load_gold(path: str = "data/gold_questions.json") -> List[dict]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate(sample_n: int = 10, k_values=(1, 5, 10)):
    gold = load_gold()
    total = min(sample_n, len(gold))
    if total == 0:
        print("No gold questions found.")
        return

    model = load_model()
    index = load_faiss()
    metadata = load_metadata()

    # results counters
    hits = {k: 0 for k in k_values}
    coverage = {k: 0 for k in k_values}
    failure_reasons = Counter()

    examples = []

    to_eval = gold[:total]

    for q in to_eval:
        qid = q.get('id') or q.get('question')
        question = q.get('question', '')
        expected = q.get('expected_answer', '')
        evidence_hints = q.get('evidence', [])

        results = retrieve_with_citations(question, model, index, metadata, k=max(k_values))

        for k in k_values:
            top_k = results[:k]
            found = False
            cited = None
            for r in top_k:
                text = r.get('text', '')
                if expected and expected.lower() in text.lower():
                    found = True
                    cited = r
                    break
            if found:
                hits[k] += 1
                coverage[k] += 1
            else:
                # if any top_k has non-empty text at least count as covered (evidence present but mismatch)
                any_text = any((r.get('text') for r in top_k))
                if any_text:
                    coverage[k] += 1
                    failure_reasons['mismatch_present_but_answer_not_found'] += 1
                else:
                    failure_reasons['no_evidence_retrieved'] += 1

        # collect example Q&As (first three)
        if len(examples) < 3:
            ex = {"id": qid, "question": question, "expected": expected, "results": []}
            for r in results[:5]:
                ex['results'].append({"source": r.get('source'), "dist": r.get('dist'), "snippet": r.get('snippet')})
            examples.append(ex)

    # Reporting
    print(f"Evaluated {total} questions")
    for k in k_values:
        recall = hits[k] / total if total > 0 else 0.0
        cov = coverage[k] / total if total > 0 else 0.0
        print(f"Recall@{k}: {recall:.3f} ({hits[k]}/{total})   Coverage@{k}: {cov:.3f} ({coverage[k]}/{total})")

    print("\nFailure mode counts:")
    for k, v in failure_reasons.items():
        print(f"- {k}: {v}")

    print("\nExample Q&As with citations (file + quoted snippet):")
    for ex in examples:
        print(f"\nQ ({ex['id']}): {ex['question']}")
        print(f"Expected: {ex['expected']}")
        print("Top retrieved:")
        for r in ex['results']:
            src = r.get('source') or '-' 
            snippet = r.get('snippet') or ''
            print(f" - {src}  |  {snippet}")


if __name__ == '__main__':
    # default: evaluate first 10 gold questions
    evaluate(sample_n=10, k_values=(1, 5, 10))
