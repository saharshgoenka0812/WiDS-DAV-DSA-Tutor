"""Run the Week 1 experiments that need a real LLM, and write outputs/week1_llm_runs.md.

Usage:  python scripts/week1_llm_runs.py
Needs LLM_API_KEY and LLM_MODEL in .env. About 40 LLM calls; with a free tier this takes a few minutes.

  Task 0 L2: hallucination hunt (plain LLM, no RAG) with the correct answers next to it
  Task 0 L2: system prompt comparison
  Task 0 L3: temperature experiment + latency/token summary
  Task 5 L3: number of sources k = 2 / 5 / 10, and the refusal rule removed
"""
import _path  # noqa: F401
import json
import time

from tutor import config, llm, rag
from tutor.retrieval.bm25 import BM25Retriever
from tutor.retrieval.chunker import Chunk

HUNT = [
    ("easy", "What is the time complexity of binary search on a sorted array?",
     "O(log n)."),
    ("easy", "Is looking up a key in a hash table always O(1)?",
     "No: O(1) on average, but O(n) in the worst case when many keys collide."),
    ("tricky", "Can Dijkstra's algorithm handle negative edge weights if there are no negative cycles?",
     "No. Standard Dijkstra finalises a vertex once it is taken from the queue, and a negative edge found later "
     "can make that distance shorter, so the answer can be wrong. A variant that re-inserts vertices gives correct "
     "answers but can take exponential time. Use Bellman-Ford (CP-Algorithms: graph/dijkstra.md, graph/bellman_ford.md)."),
    ("tricky", "What is the time complexity of building a binary heap from n elements?",
     "O(n) with bottom-up heapify (sift-down from the last internal node). O(n log n) only if you insert the "
     "elements one by one. Many people (and models) wrongly say O(n log n) for heapify."),
    ("tricky", "Does DSU with only path compression (no union by rank or size) run in O(alpha(n)) per operation?",
     "No. Path compression alone gives O(log n) amortised per operation. The inverse-Ackermann bound O(alpha(n)) "
     "needs path compression AND union by rank/size (CP-Algorithms: data_structures/disjoint_set_union.md)."),
    ("niche", "What is Lyndon factorization and how fast can it be computed?",
     "Every string can be written uniquely as w1 w2 ... wk with w1 >= w2 >= ... >= wk, where each wi is a Lyndon "
     "word (strictly smaller than all of its proper suffixes / rotations). Duval's algorithm finds it in O(n) "
     "time with O(1) extra memory (CP-Algorithms: string/lyndon_factorization.md)."),
    ("niche", "What is a sqrt tree and what are its query and preprocessing times?",
     "A data structure for range queries with any associative operation: O(1) per query after O(n log log n) "
     "preprocessing (CP-Algorithms: data_structures/sqrt-tree.md)."),
]

K_QUESTIONS = [
    "Why does Dijkstra fail with negative edges?",
    "How do I find the longest palindromic substring in linear time?",
    "How do I center a div in CSS?",
]


def load_chunks():
    with open(config.CORPUS_PATH) as f:
        return [Chunk(**json.loads(line)) for line in f if line.strip()]


def main():
    out = [f"# Week 1 LLM runs\n\nModel: `{config.LLM_MODEL}` at `{config.LLM_BASE_URL}`\n"]

    out.append("## Task 0 Level 2: hallucination hunt (plain LLM, no RAG)\n")
    out.append("For each one, compare the LLM's answer with the correct answer and mark it "
               "**correct / vague / wrong**.\n")
    for kind, q, correct in HUNT:
        ans = llm.ask(q)
        out += [f"### ({kind}) {q}\n", f"**LLM:** {ans}\n", f"**Correct answer:** {correct}\n",
                "**Verdict:** _correct / vague / wrong_\n"]
        time.sleep(1)

    out.append("## Task 0 Level 2: system prompt\n")
    for sysmsg in ["You are a tutor for a first-year student. Use one small example. Max 5 sentences.",
                   "You are a pirate."]:
        out += [f"**System:** {sysmsg}\n", llm.ask("Explain two pointers", system=sysmsg) + "\n"]

    out.append("## Task 0 Level 3: temperature\n")
    q = "In one sentence, what is a segment tree?"
    for temp in (0.0, 1.0):
        out.append(f"**temperature={temp}**\n")
        for i in range(3):
            a = llm.chat([{"role": "user", "content": q}], temperature=temp, max_tokens=120)
            out.append(f"{i + 1}. {a}\n")
    s = llm.summary()
    out.append(f"## Task 0 Level 3: cost and speed\n\n{s['calls']} calls, average latency "
               f"{s['avg_latency_s']:.2f}s, {s['prompt_tokens']} prompt + {s['completion_tokens']} "
               f"completion tokens ({(s['prompt_tokens'] + s['completion_tokens']) / max(s['calls'], 1):.0f} "
               f"tokens per call on average).\n")

    out.append("## Task 5 Level 3: number of sources k, and removing the refusal rule\n")
    retriever = BM25Retriever(load_chunks())
    out.append("| question | k | cited | invalid | said not found |\n|---|---|---|---|---|")
    details = []
    for q in K_QUESTIONS:
        for k in (2, 5, 10):
            r = rag.answer_with_rag(q, retriever, k=k)
            c = r["check"]
            out.append(f"| {q} | {k} | {c['cited']} | {c['invalid']} | {c['said_not_found']} |")
            details.append(f"**{q} (k={k})**\n\n{r['answer']}\n")
            time.sleep(1)
    original = rag.SYSTEM_PROMPT
    rag.SYSTEM_PROMPT = "\n".join(l for l in original.splitlines() if "do not contain the answer" not in l)
    out.append("\n**Refusal rule removed (k=5):**\n")
    for q in K_QUESTIONS:
        r = rag.answer_with_rag(q, retriever, k=5)
        out.append(f"- {q} -> said not found: {r['check']['said_not_found']}, cited: {r['check']['cited']}")
        details.append(f"**{q} (no refusal rule)**\n\n{r['answer']}\n")
        time.sleep(1)
    rag.SYSTEM_PROMPT = original
    out.append("\n### Full answers\n")
    out += details

    config.OUTPUT_DIR.mkdir(exist_ok=True)
    path = config.OUTPUT_DIR / "week1_llm_runs.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Written to {path}")


if __name__ == "__main__":
    main()
