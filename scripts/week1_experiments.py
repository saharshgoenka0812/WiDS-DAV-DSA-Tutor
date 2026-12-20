"""Run every Week 1 Level 3 retrieval experiment and write outputs/week1_experiments.md.

Usage:  python scripts/week1_experiments.py            # all experiments
        python scripts/week1_experiments.py --no-dense  # skip the embedding parts

Experiments:
  1. Chunking: heading-based vs fixed-size (BM25)
  2. BM25 speed: plain-Python loop vs numpy + inverted index
  3. BM25 vs the rank-bm25 library (top-5 overlap, and why they differ)
  4. BM25 tuning: k1 x b grid
  5. Embedding models: MiniLM vs bge-small, and hybrid (RRF)
  6. Head-to-head: questions one retriever gets that the other misses
  7. Every miss of the best retriever, listed for categorising
"""
import _path  # noqa: F401
import argparse
import json
import time
from pathlib import Path

import numpy as np

from tutor import config
from tutor.eval.retrieval_metrics import evaluate_retriever
from tutor.retrieval.bm25 import BM25Retriever, tokenize
from tutor.retrieval.chunker import Chunk

KS = (1, 3, 5, 10)


def load_chunks(path):
    with open(path) as f:
        return [Chunk(**json.loads(line)) for line in f if line.strip()]


def load_questions():
    qs = []
    for p in sorted((config.BENCHMARK_DIR / "concept_set").glob("*.jsonl")):
        with open(p) as f:
            qs += [json.loads(line) for line in f if line.strip()]
    return qs


def row(name, summary):
    cells = [f"{summary[f'recall@{k}']:.2f}" for k in KS]
    cells.append(f"{summary['mrr']:.2f}" if "mrr" in summary else "-")
    return f"| {name} | " + " | ".join(cells) + " |"


HEADER = "| setup | R@1 | R@3 | R@5 | R@10 | MRR |\n|---|---|---|---|---|---|"


def hits_at5(result):
    return {r["id"]: r["recall@5"] > 0 for r in result["rows"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-dense", action="store_true")
    ap.add_argument("--out", default=str(config.OUTPUT_DIR / "week1_experiments.md"))
    args = ap.parse_args()

    questions = load_questions()
    chunks = load_chunks(config.CORPUS_PATH)
    out = [f"# Week 1 experiments\n\n{len(questions)} benchmark questions, {len(chunks)} chunks "
           f"(heading-based corpus).\n"]
    results = {}

    # 1. Chunking
    out.append("## 1. Chunking: heading-based vs fixed-size (BM25, k1=1.5, b=0.75)\n\n" + HEADER)
    bm25 = BM25Retriever(chunks)
    results["bm25"] = evaluate_retriever(bm25, questions, KS)
    out.append(row(f"heading-based ({len(chunks)} chunks)", results["bm25"]["summary"]))
    fixed_path = config.DATA_DIR / "corpus_fixed.jsonl"
    if fixed_path.exists():
        fixed = load_chunks(fixed_path)
        r = evaluate_retriever(BM25Retriever(fixed), questions, KS)
        out.append(row(f"fixed-size 1000/100 ({len(fixed)} chunks)", r["summary"]))
    else:
        out.append("| fixed-size | run `python scripts/build_corpus.py --fixed --out data/corpus_fixed.jsonl` first |||||| ")
    out.append("")

    # 2. Speed
    qtok = [tokenize(q["question"]) for q in questions]
    t0 = time.perf_counter()
    for q in qtok:
        bm25.bm25.score_slow(q)
    slow = (time.perf_counter() - t0) / len(qtok) * 1000
    t0 = time.perf_counter()
    for _ in range(20):
        for q in qtok:
            bm25.bm25.score(q)
    fast = (time.perf_counter() - t0) / (20 * len(qtok)) * 1000
    same = all(np.allclose(bm25.bm25.score(q), bm25.bm25.score_slow(q)) for q in qtok)
    out.append("## 2. BM25 speed (per query)\n")
    out.append(f"| version | ms / query |\n|---|---|\n| plain Python loop over all docs | {slow:.2f} |\n"
               f"| numpy + inverted index | {fast:.3f} |\n")
    out.append(f"Speed-up: **{slow / fast:.0f}x**. Same scores as the slow version: **{same}**.\n")

    # 3. rank-bm25
    out.append("## 3. Our BM25 vs the rank-bm25 library\n")
    try:
        from rank_bm25 import BM25Okapi
        docs = [tokenize(c.index_text()) for c in chunks]
        lib = BM25Okapi(docs, k1=1.5, b=0.75)
        overlaps = []
        for q in qtok[:10]:
            ours = [i for i, _ in bm25.bm25.top_k(q, 5)]
            theirs = list(np.argsort(-lib.get_scores(q), kind="stable")[:5])
            overlaps.append(len(set(ours) & set(int(t) for t in theirs)))
        common = max(bm25.bm25.df, key=bm25.bm25.df.get)
        n, df = bm25.bm25.N, bm25.bm25.df[common]
        lib_idf = np.log((n - df + 0.5) / (df + 0.5))
        out.append(f"Average top-5 overlap on 10 questions: **{np.mean(overlaps):.1f} / 5**.\n\n"
                   f"Why they differ: rank-bm25 uses idf = ln((N - df + 0.5)/(df + 0.5)), which goes "
                   f"**negative** for words in more than half the chunks, and then replaces those with a small "
                   f"floor (epsilon x average idf). Ours uses ln(1 + ...), which is always positive. "
                   f"Example: the most common token `{common}` is in {df}/{n} chunks: our idf = "
                   f"{bm25.bm25.idf[common]:.3f}, the library's raw idf = {lib_idf:.3f}. The `+1` version is "
                   f"more sensible: a common word should count for little, never *against* a chunk.\n")
    except ImportError:
        out.append("rank-bm25 not installed (`pip install rank-bm25`).\n")

    # 4. Tuning
    out.append("## 4. BM25 tuning: Recall@5 (MRR in brackets)\n")
    k1s, bs = [0.9, 1.2, 1.5, 2.0], [0.3, 0.5, 0.75, 1.0]
    docs_tokens = [tokenize(c.index_text()) for c in chunks]
    out.append("| k1 \\ b | " + " | ".join(map(str, bs)) + " |\n|---|" + "---|" * len(bs))
    best = (-1, None)
    for k1 in k1s:
        cells = []
        for b in bs:
            r = BM25Retriever.__new__(BM25Retriever)
            r.chunks = chunks
            from tutor.retrieval.bm25 import BM25
            r.bm25 = BM25(k1, b).fit(docs_tokens)
            s = evaluate_retriever(r, questions, KS)["summary"]
            cells.append(f"{s['recall@5']:.2f} ({s['mrr']:.2f})")
            if (s["recall@5"], s["mrr"]) > (best[0], best[1][2] if best[1] else -1):
                best = (s["recall@5"], (k1, b, s["mrr"]))
        out.append(f"| {k1} | " + " | ".join(cells) + " |")
    out.append(f"\nBest: k1={best[1][0]}, b={best[1][1]} (Recall@5 {best[0]:.2f}). With only "
               f"{len(questions)} questions, one question = {1 / len(questions):.2f} of recall, so small "
               f"differences in this grid are noise.\n")

    # 5. Dense + hybrid
    if not args.no_dense:
        out.append("## 5. Embedding models and hybrid\n\n" + HEADER)
        out.append(row("bm25", results["bm25"]["summary"]))
        try:
            from tutor.retrieval.dense import DenseRetriever, HybridRetriever, SentenceTransformerEncoder
            for name, model, prefix in [
                ("dense (MiniLM)", "sentence-transformers/all-MiniLM-L6-v2", ""),
                ("dense (bge-small)", "BAAI/bge-small-en-v1.5",
                 "Represent this sentence for searching relevant passages: "),
            ]:
                d = DenseRetriever(chunks, SentenceTransformerEncoder(model), config.EMB_CACHE_DIR, prefix)
                results[name] = evaluate_retriever(d, questions, KS)
                out.append(row(name, results[name]["summary"]))
                h = HybridRetriever(bm25, d)
                results[f"hybrid (bm25 + {name[7:-1]})"] = evaluate_retriever(h, questions, KS)
                out.append(row(f"hybrid (bm25 + {name[7:-1]})", results[f"hybrid (bm25 + {name[7:-1]})"]["summary"]))
        except Exception as e:  # e.g. no internet to download the model
            out.append(f"\n(Embedding experiments skipped: {type(e).__name__}: {str(e)[:150]})")
        out.append("")

    # 6. Head-to-head
    names = list(results)
    if len(names) > 1:
        out.append("## 6. Head-to-head at Recall@5 (is the difference real?)\n")
        out.append("| A vs B | only A finds it | only B finds it |\n|---|---|---|")
        base = hits_at5(results["bm25"])
        for n in names[1:]:
            other = hits_at5(results[n])
            a = sum(base[i] and not other[i] for i in base)
            b = sum(other[i] and not base[i] for i in base)
            out.append(f"| bm25 vs {n} | {a} | {b} |")
        out.append("")

    # 7. Misses of the best retriever
    best_name = max(results, key=lambda n: (results[n]["summary"]["recall@5"], results[n]["summary"].get("mrr", 0)))
    out.append(f"## 7. Misses of the best retriever ({best_name}), for categorising\n")
    out.append("| id | question | wanted | got (top 3) |\n|---|---|---|---|")
    for r in results[best_name]["rows"]:
        if r["recall@5"] < 1:
            out.append(f"| {r['id']} | {r['question'][:90]} | {', '.join(r['gold_docs'])} | "
                       f"{', '.join(r['retrieved'][:3])} |")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(out) + "\n")
    print("\n".join(out))
    print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
