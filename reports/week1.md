# Week 1 Report: Saharsh Goenka (saharshgoenka0812)

> ⚠️ Lines marked **[FILL]** need results from runs with my own API key / laptop
> (`scripts/week1_llm_runs.py`, `scripts/compare_baseline.py`, `scripts/week1_experiments.py`).

## Setup
- LLM provider and model: **[FILL]** (e.g. Groq, `llama-3.3-70b-versatile`)
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2` (and `BAAI/bge-small-en-v1.5` for the comparison)
- Levels completed per task: T0: 1-2-3, T1: 1-2-3, T2: 1-2-3, T3: 1-2-3, T4: 1-2-3, T5: 1-2-3
- All tests pass: `pytest tests/week1` → **40 passed**

## Task 0: First LLM call
`chat()` calls the OpenAI-compatible API and returns the reply text. Level 3: it retries with exponential backoff (5s, 10s, 20s) and re-raises after the last attempt. Every call is logged in `llm.LOG` (model, latency, prompt/completion tokens), and `llm.summary()` prints the totals.

- Best hallucination caught: **[FILL]** from `outputs/week1_llm_runs.md`. The best candidates are usually:
  - *Building a heap from n elements.* Models often say O(n log n), but bottom-up heapify is O(n): most nodes sit near the bottom of the heap and only sift down a few levels. **Why the model gets it wrong:** "insert n items × O(log n)" appears very often in text, so it is the most likely-sounding continuation, even though it describes a different algorithm.
  - *DSU with path compression only.* Models often say O(α(n)), but path compression alone gives O(log n) amortised; α(n) needs union by rank/size too. The two ideas almost always appear together in text, so the model merges them.
- What changing the system prompt did: **[FILL]** (the "first-year tutor, max 5 sentences" prompt gives a short answer with one example; the pirate prompt keeps the content but changes the whole style. The system prompt controls *how* the model answers, which is exactly what Task 5 uses to force citations.)
- *(Level 3)* average latency **[FILL]** s, **[FILL]** tokens per call. Temperature: at 0 the three answers are (almost) identical; at 1.0 the wording changes each time. We use 0 for experiments so that differences come from what we changed, not from random sampling.

## Task 1: Corpus and chunking
| | fixed-size (1000 / 100 overlap) | heading-based (+ merge/split) |
|---|---|---|
| chunks | 1858 | 1124 |
| min / median / max size | 108 / 1000 / 1000 | 62 / 1193 / 7061 |

- **Badly cut fixed-size chunk:** `algebra/big-integer.md#f3` starts in the middle of a line of C++ (`= a[i] < 0;`), contains the end of the *subtraction* code plus a sentence about leading zeros, and ends halfway through the next section's heading text (*"Multiplication by short integer… Multiply long integer $"*). It mixes two topics and cuts code in half, so a search for "big integer multiplication" might return it even though it holds no multiplication code. Another one: `graph/dijkstra.md#f0` ends mid-word (*"whether it's m"*), so the definition of the "marked" array is split across two chunks.
- **Design decisions:**
  1. Lines inside ``` blocks are never treated as headings, so `#include` and C++ comments don't start fake sections.
  2. Code blocks are never split, even if long. That is why the max size is 7,061: one huge code block stays whole. Half a code block is useless to a student; a long chunk is just less precise.
  3. "Practice Problems" / "References" sections are dropped (they are only link lists), along with every `###` under them.
  4. The min of 300 characters merges one-line intros into the next section, so no chunk is too small to be useful. The max of 2,500 keeps a chunk to about one idea. Only 16 chunks are under 300 (whole articles that are short) and 16 are over 2,500 (single code blocks).

## Task 2: BM25
- **Worked example** (`score(["negative", "weights"])` on the 3 documents from Retrieval 101): **[0.963, 1.039, 0.0]**, exactly as the hand calculation. idf(negative) = idf(weights) = ln(1.6) = 0.470. D2 wins only slightly: saying "negative" twice gives 1.317, not 2 × 1.024, because of saturation (k1), and it is longer, so b pulls it down.
- **Worked well:**
  - "fenwick tree prefix sum" → top 3 all from `fenwick.md`. The rare word "fenwick" has a huge idf, and it is in the article title, which we index with every chunk.
  - "shortest path with negative edges" → `bellman_ford.md` #1. The exact words appear in its intro.
- **Failed:**
  - "how do I order tasks so each comes after the ones it depends on" → `knapsack.md`, `suffix-array.md`… The question never says "topological" or "sort", so BM25 matches common words like "order" in unrelated articles (vocabulary mismatch).
  - "can I paint a graph with two colours" → `tree_painting.md` (wrong). The word "paint" is rare and appears in that title, while the right article (`bipartite-check.md`) says "bipartite" / "color", not "paint" / "colours".
- *(Level 3)*
  - **Speed:** the plain loop takes 2.65 ms/query; numpy + an inverted index takes 0.029 ms/query. That is about **90× faster**, with identical scores (checked with `np.allclose`).
  - **rank-bm25:** average top-5 overlap is 4.7/5. The difference is idf. The library uses ln((N−df+0.5)/(df+0.5)), which goes *negative* for words in more than half of the chunks (e.g. the token `1` is in 826/1124 chunks: library idf −1.02, ours +0.31), and then patches those with a small floor. Ours (`ln(1 + …)`) is always positive, which is more sensible: a common word should count for little, never *against* a chunk.
  - **Best k1/b:** k1 = 2.0, b = 0.75 or k1 = 1.2–1.5, b = 1.0 give Recall@5 = 0.85 vs 0.80 for the default (1.5, 0.75). With 20 questions that is **one question**, so it's noise, and I keep the defaults. Lower b raises MRR but lowers Recall@5: there is a trade-off, not a clear winner.

## Task 3: Embeddings
`cosine_similarity` and `normalize_rows` are done. `DenseRetriever` embeds every chunk's `index_text()` once, normalises the rows, and answers a query with one matrix–vector product. Level 3: embeddings are cached in `data/embeddings/<hash>.npy`. The hash changes if the model or any chunk changes, so we never use stale vectors by mistake. `reciprocal_rank_fusion` is implemented, so `HybridRetriever` works.

| query | BM25 good? | embeddings good? |
|---|---|---|
| fenwick tree prefix sum | ✅ (fenwick.md top 3) | **[FILL]** |
| order tasks so each comes after the ones it depends on | ❌ (knapsack.md) | **[FILL]** (expected ✅ topological-sort) |
| paint a graph with two colours | ❌ (tree_painting.md) | **[FILL]** (expected ✅ bipartite-check) |
| dijkstra negative weights | ✅ (dijkstra.md #2) | **[FILL]** |

- **When each wins:** BM25 wins when the question contains a rare, exact name (fenwick, manacher, dinic). Those words have high idf and pin the right article. Embeddings win when the student *describes* the problem in everyday words (tasks with dependencies, painting with two colours), because they compare meaning, not spelling.
- **Why combine ranks (RRF) instead of scores:** BM25 scores here run from 0 to about 20 and depend on query length, while cosine similarities sit roughly between 0.2 and 0.8. Adding them would let BM25 dominate. Ranks put both on the same scale.
- *(Level 3)* model comparison: **[FILL]** from section 5 of `outputs/week1_experiments.md`.

## Task 4: Benchmark and evaluation
My 10 questions: `benchmark/concept_set/saharshgoenka0812.jsonl`. They cover 5 topics (math, graphs, strings, data structures, others), with 3 easy, 4 medium and 3 hard; 4 of them describe the problem without naming the algorithm. The validator reports 0 errors and 0 warnings.

**All questions (20: mentors + mine):**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.44 | 0.71 | 0.80 | 0.87 | 0.67 |
| dense (MiniLM) | **[FILL]** | | | | |
| hybrid | **[FILL]** | | | | |

**My 10 questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.50 | 0.80 | 0.95 | 0.95 | 0.70 |
| dense (MiniLM) | **[FILL]** | | | | |

**Failures analysed (BM25, Recall@5 < 1):**
1. `mentors-06` (order tasks with dependencies): got knapsack / bellman_ford. **Vocabulary mismatch**: the question never uses "topological" or "sort".
2. `mentors-10` (paint graph with two colours): got connected-components / DSU / MST. **Vocabulary mismatch**: "colours" ≠ "color", "paint" ≠ "bipartite".
3. `saharshgoenka0812-02` (every prime up to 10^7): found `prime-sieve-linear.md` but missed `sieve-of-eratosthenes.md`, and `binary_search.md` came #1. **No stemming**: the question says "prime"/"primes" and "checking", but our tokenizer treats "primes" and "prime" as different words, and the main article's key word is "sieve", which I didn't use.
4. `mentors-08` (cheapest roads connecting all cities): found `mst_prim.md` but missed both Kruskal articles. **Several correct articles, only one found**, plus vocabulary mismatch ("cheapest roads" vs "minimum spanning tree").
5. `mentors-07` (find a pattern in a text in linear time): found `rabin-karp.md` but `fft.md` and `suffix-automaton.md` ranked above it, and prefix-function / z-function were missed. **Several correct articles**, and generic words ("linear", "text") match many articles.

(`mentors-01` also counts as partial: Bellman-Ford found, Dijkstra missed. Same category as 4.)

*(Level 3)*
- **Chunking:** heading-based gets R@5 0.80 vs **0.73** for fixed-size, with the same MRR (0.67). Heading chunks keep each idea together, so the right article is found more often.
- **k1/b:** see Task 2. The best setting differs from the default by one question, which is noise.
- **Models and hybrid:** **[FILL]**.
- **Failure categories (BM25):** vocabulary mismatch / no stemming: **3** (06, 10, 02); several gold articles but only one found: **3** (01, 07, 08). **Recommendation:** vocabulary mismatch is what embeddings fix, so hybrid (BM25 + dense) should help most. For "several gold articles", a reranker or larger k would help.
- **Recall@5 vs MRR:** lowering b raised MRR (0.67 → 0.72) but lowered Recall@5 (0.80 → 0.72). It ranks the right article higher when it finds it, but finds it less often.
- **Is the difference real?** Section 6 of `outputs/week1_experiments.md` counts the questions only one retriever gets right. **[FILL]** With 20 questions, a gap of 1–2 questions is not convincing.

## Task 5: RAG with citations
`extract_citations`, `format_sources`, `build_messages` and `check_citations` are done. The checker flags citation numbers that don't exist (invalid) and detects the "I couldn't find this in my notes" refusal.

- Summary line from `compare_baseline.py`: **[FILL]**
- RAG clearly better: **[FILL]** (likely candidates: the Dijkstra / heap / DSU questions, where the plain LLM over-simplifies)
- Plain LLM better or equal: **[FILL]** (likely: easy questions like binary search, which the model already knows)
- RAG failed: **[FILL]** (likely: the prime-sieve question, where BM25 brought binary_search.md in as a source)
- *(Level 3)*
  - **Refusal rate** on 5 unanswerable questions (`--extra` list in the steps): **[FILL]**/5
  - **Citation faithfulness:** **[FILL]**/10 cited sentences actually supported
  - **k = 2 / 5 / 10 and removing the refusal rule:** **[FILL]** from `outputs/week1_llm_runs.md` (expected: without the rule, "center a div" gets answered from general knowledge instead of refused)

## Reflection
- **Most surprising:** how much plain BM25 does with no ML at all (R@5 0.80), and that a one-line change in idf (`ln(1 + …)` vs `ln(…)`) flips common words from slightly helpful to actively penalised.
- **What still feels fuzzy:** how to decide k1/b, or compare retrievers, with only 20 questions when one question moves recall by 0.05.
- **3 questions for my mentor:**
  1. Should we add stemming ("primes" → "prime") to BM25, or leave that gap for embeddings/hybrid to cover?
  2. For questions with several gold articles (e.g. the MST ones), is recall the right metric, or should finding *any* gold article count as a hit?
  3. Code blocks make chunks up to 7,000 characters. Should code be indexed separately from the explanation text?
