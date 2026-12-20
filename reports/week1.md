# Week 1 Report: Saharsh Goenka (saharshgoenka0812)

Full outputs: [`outputs/week1_experiments.md`](../outputs/week1_experiments.md), [`outputs/week1_llm_runs.md`](../outputs/week1_llm_runs.md), [`outputs/baseline_vs_rag.md`](../outputs/baseline_vs_rag.md) (with my verdicts).

## Setup
- LLM provider and model: Google Gemini, `gemini-3.5-flash-lite` (via the OpenAI-compatible endpoint). Groq sign-up was failing, so I switched; `gemini-2.5-flash` returned 404 for new accounts.
- Embedding models: `sentence-transformers/all-MiniLM-L6-v2` (default) and `BAAI/bge-small-en-v1.5` (comparison)
- Ran on a laptop CPU (WSL Ubuntu, Python 3.12)
- Levels completed: T0: 1-2-3, T1: 1-2-3, T2: 1-2-3, T3: 1-2-3, T4: 1-2-3, T5: 1-2-3
- Tests: `pytest tests/week1` → **40 passed**

## Task 0: First LLM call
`chat()` calls the OpenAI-compatible API and returns the reply text (`""` if empty). Level 3: it retries with exponential backoff (5s, 10s, 20s) and re-raises after the last attempt. Every call is logged in `llm.LOG` (model, latency, prompt/completion tokens), and `llm.summary()` prints the totals.

**Hallucination hunt (7 questions: 2 easy, 3 tricky, 2 niche).** `gemini-3.5-flash-lite` got all three tricky questions right: Dijkstra with negative edges, building a heap in O(n), and DSU with only path compression being O(log n), not O(α(n)). Those are the questions older/smaller models usually miss.

**Best hallucination caught.**
- *Question:* "What is Lyndon factorization and how fast can it be computed?"
- *LLM answer:* the definition and the O(n) Duval bound are right. But its worked example says `"babad" = "b" · "ab" · "ad"` with `"b" ≥ "ab" ≥ "ad"`. That is false, because `"ab" < "ad"`, so the example breaks the non-increasing rule the model had stated two lines earlier.
- *Correct answer:* `"babad" = "b" · "abad"` ("abad" is a Lyndon word). I confirmed this by running Duval's algorithm.
- *Why it went wrong:* the model produces text that *looks like* a factorization (short pieces, ≥ signs) without actually checking the comparison. Fluent pattern-matching is not verification. A second line ("Lyndon words … end with their largest characters") is also vague and not true in general.

**A second hallucination**, in the Task 5 baseline (question `saharshgoenka0812-10`): the plain LLM says Edmonds-Karp is **O(V²E)**. That is Dinic's bound; Edmonds-Karp is **O(VE²)** (`edmonds_karp.md`). It swapped the two complexities in an answer about exactly these two algorithms.

**System prompt.** With "first-year tutor, one small example, max 5 sentences", the reply was exactly 5 sentences with one example (pair sum in `[1..5]`). With "You are a pirate", the content was the same (two pointers, O(n) vs O(n²)), but the whole style changed and it was 4× longer. The system prompt controls *how* the model answers, which is what Task 5 uses to force citations.

*(Level 3)*
- **Cost and speed:** 15 calls, average latency **2.61 s**, 302 prompt + 4,757 completion tokens, about **337 tokens per call**. Almost all of that is output: the plain model writes long answers.
- **Temperature:** for "In one sentence, what is a segment tree?", the 3 answers at temperature 0 were near-identical (only "tree data structure" vs "tree-like data structure"). At 1.0 they varied a little more in wording but said the same thing. For a short factual question the model is very confident, so even sampling changes little. We still use 0 for experiments so that differences come from what we changed, not from randomness.

## Task 1: Corpus and chunking
| | fixed-size (1000 / 100 overlap) | heading-based (+ merge/split) |
|---|---|---|
| chunks | 1858 | 1124 |
| min / median / max size | 108 / 1000 / 1000 | 62 / 1193 / 7061 |

- **Badly cut fixed-size chunk:** `algebra/big-integer.md#f3` starts in the middle of a line of C++ (`= a[i] < 0;`), contains the end of the *subtraction* code and a sentence about leading zeros, then runs into the next section and stops at *"Multiply long integer $"*. It mixes two topics and cuts code in half, so a search for "big integer multiplication" could return it even though it contains no multiplication code. Also, `graph/dijkstra.md#f0` ends mid-word (*"whether it's m"*), so the definition of the "marked" array is split across two chunks.
- **Design decisions:**
  1. Lines inside ``` blocks are never headings, so `#include` and C++ comments don't start fake sections.
  2. Code blocks are never split, even when long. That's why the max is 7,061 characters: half a code block is useless to a student, while a long chunk is only less precise.
  3. "Practice Problems" / "References" sections are dropped (they are only link lists), along with every `###` under them.
  4. A min of 300 characters merges one-line intros into the next section; a max of 2,500 keeps a chunk to about one idea. Only 16 chunks are under 300 (short articles) and 16 are over 2,500 (single code blocks).

## Task 2: BM25
- **Worked example:** `score(["negative", "weights"])` on the 3 documents from Retrieval 101 gives **[0.963, 1.039, 0.0]**, exactly as the hand calculation. idf(negative) = idf(weights) = ln(1.6) = 0.470. D2 wins only slightly: saying "negative" twice gives 1.317, not 2 × 1.024 (saturation, k1), and it is longer, so b pulls it down.
- **Worked well:**
  - "fenwick tree prefix sum" → top 3 all from `fenwick.md`. "fenwick" is rare (high idf) and in the title, which is indexed with every chunk.
  - "shortest path with negative edges" → `bellman_ford.md` #1. The exact words are in its intro.
- **Failed:**
  - "how do I order tasks so each comes after the ones it depends on" → `knapsack.md`, `suffix-array.md`. It never says "topological"/"sort", so BM25 matches common words like "order" in unrelated articles (vocabulary mismatch).
  - "can I paint a graph with two colours" → `tree_painting.md` (wrong). "paint" is rare and is in that title, while the right article (`bipartite-check.md`) says "bipartite"/"color".
- *(Level 3)*
  - **Speed:** the plain loop takes 2.56 ms/query; numpy + an inverted index takes 0.043 ms/query. That is **59× faster**, with identical scores (checked with `np.allclose`).
  - **rank-bm25 library:** average top-5 overlap is 4.7/5. The difference is idf. The library uses ln((N−df+0.5)/(df+0.5)), which goes *negative* for words in more than half of the chunks (the token `1` is in 826/1124 chunks: library −1.02, ours +0.31), and then patches those with a small floor. Ours (`ln(1 + …)`) is always positive, which is more sensible: a common word should count for little, never *against* a chunk.
  - **Best k1/b:** k1 = 2.0, b = 0.75 (and k1 = 1.2–1.5 with b = 1.0) give Recall@5 = 0.85 vs 0.80 for the default. With 20 questions that is **one question**, i.e. noise, so I keep the defaults. Lowering b raises MRR (0.67 → 0.72) but lowers Recall@5 (0.80 → 0.72): a trade-off, not a winner.

## Task 3: Embeddings
`cosine_similarity` and `normalize_rows` are done. `DenseRetriever` embeds each chunk's `index_text()` once, normalises the rows, and answers a query with one matrix–vector product. Level 3: embeddings are cached in `data/embeddings/<hash>.npy`. The hash changes if the model or any chunk changes, so stale vectors are never reused by mistake. `reciprocal_rank_fusion` is implemented, so `HybridRetriever` works.

| retriever (all 20 questions) | R@1 | R@5 | MRR |
|---|---|---|---|
| bm25 | 0.44 | **0.80** | 0.67 |
| dense (MiniLM) | 0.55 | 0.78 | 0.73 |
| dense (bge-small) | 0.42 | 0.78 | 0.66 |

- **When each wins:** BM25 wins when the question contains a rare, exact name (fenwick, manacher, dinic). Embeddings win when the student *describes* the problem in everyday words ("order tasks with dependencies", "paint with two colours"), because they compare meaning, not spelling. The numbers show this: MiniLM puts the right article **first** much more often (R@1 0.55 vs 0.44, MRR 0.73 vs 0.67), but by top 5 BM25 has caught up (0.80 vs 0.78).
- **Why combine ranks (RRF), not raw scores:** BM25 scores here run from 0 to about 20 and grow with query length, while cosine similarities sit roughly between 0.2 and 0.8. Adding them would let BM25 dominate; ranks put both on the same scale.
- *(Level 3)*
  - **Cache:** the second run loads the `.npy` instantly instead of re-embedding 1,124 chunks.
  - **Model comparison:** `bge-small` scores higher than MiniLM on the MTEB leaderboard but was **not** better on our questions (R@1 0.42 vs 0.55, R@5 tied at 0.78). A leaderboard score is an average over other people's tasks; it doesn't transfer automatically to DSA doubts.

## Task 4: Benchmark and evaluation
My 10 questions: `benchmark/concept_set/saharshgoenka0812.jsonl`. They cover 5 topics (math, graphs, strings, data structures, others), with 3 easy, 4 medium and 3 hard; 4 describe the problem without naming the algorithm. Validator: 0 errors, 0 warnings.

**All 20 questions (mentors + mine):**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.44 | 0.71 | **0.80** | 0.87 | 0.67 |
| dense (MiniLM) | 0.55 | 0.67 | 0.78 | 0.83 | 0.73 |
| hybrid (bm25 + MiniLM) | 0.53 | 0.66 | 0.70 | **0.90** | 0.72 |
| dense (bge-small) | 0.42 | 0.72 | 0.78 | 0.86 | 0.66 |
| hybrid (bm25 + bge-small) | **0.57** | **0.73** | 0.76 | **0.90** | **0.75** |

**My 10 questions (BM25):**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.50 | 0.80 | 0.95 | 0.95 | 0.70 |

My questions are easier for BM25 than the mentors' (R@5 0.95 vs 0.80 overall), because 6 of my 10 name the algorithm or its key word (Manacher, Dinic, LCA…). One (`-09`, CRT) even reuses the numbers of the article's own example, which makes it too easy. Lesson: write more "describe the problem" questions.

**Failures analysed (BM25, Recall@5 < 1):**
1. `mentors-06` (order tasks with dependencies): got knapsack / bellman_ford. **Vocabulary mismatch**: it never says "topological" or "sort".
2. `mentors-10` (paint graph with two colours): got connected-components / DSU / MST. **Vocabulary mismatch**: "colours" ≠ "color", "paint" ≠ "bipartite".
3. `saharshgoenka0812-02` (every prime up to 10^7): found `prime-sieve-linear.md` but missed `sieve-of-eratosthenes.md`, and `binary_search.md` came #1. **No stemming**: "primes" ≠ "prime", and I never used the key word "sieve".
4. `mentors-08` (cheapest roads connecting all cities): found `mst_prim.md`, missed both Kruskal articles. **Several gold articles, only one found**, plus vocabulary mismatch ("cheapest roads" vs "minimum spanning tree").
5. `mentors-07` (find a pattern in text in linear time): `fft.md` and `suffix-automaton.md` ranked above `rabin-karp.md`; prefix-function and z-function were missed. **Several gold articles**, and generic words ("linear", "text") match many articles.

(`mentors-01` is also partial: Bellman-Ford found, Dijkstra missed. Same category as 4.)

*(Level 3)*
- **Chunking:** heading-based gets R@5 **0.80** vs **0.73** for fixed-size, with the same MRR (0.67). Heading chunks keep one idea together, so the right article is found more often.
- **k1/b:** best setting is one question better than the default, which is noise (see Task 2).
- **Models:** MiniLM ≥ bge-small on our questions, despite bge's higher leaderboard score.
- **Hybrid:** bm25 + bge-small has the best R@1 (0.57), R@3 (0.73) and MRR (0.75), and R@10 0.90. But it does **not** beat BM25 on R@5 (0.76 vs 0.80). Hybrid gets the right article to the very top more often, yet loses a couple at rank 4–5.
- **Recall@5 vs MRR disagree:** BM25 wins R@5 and hybrid wins MRR. This means BM25 usually *finds* the article but often ranks it 2nd–5th, while hybrid more often puts it 1st. For RAG with k = 5 both are usable; for a tutor that shows one answer, MRR matters more.
- **Failure categories (BM25):** vocabulary mismatch / no stemming: **3** (06, 10, 02); several gold articles, only one found: **3** (01, 07, 08). Vocabulary mismatch is what embeddings fix, so a hybrid is the right direction. For multi-article questions, a reranker or larger k would help.
- **Is the difference real?** No. Head-to-head at Recall@5, BM25 vs MiniLM is **1 vs 1** question, BM25 vs hybrid (bge) is **2 vs 2**, and BM25 vs hybrid (MiniLM) is **3 vs 1**. With 20 questions none of these gaps is convincing. We need the full class benchmark (~100+ questions) before choosing a retriever.

## Task 5: RAG with citations
`extract_citations`, `format_sources`, `build_messages` and `check_citations` are done. The checker flags made-up source numbers and detects the "I couldn't find this in my notes" refusal.

- **Summary line from `compare_baseline.py`** (BM25, my 10 + 5 unanswerable): 15 questions. RAG answers with at least one citation: **4/15**. Answers citing a source that doesn't exist: **0/15**. Answers saying "not in my notes": **11/15**.
- **RAG clearly better:** `-05` (LCA). It gave three methods with complexities (Tarjan offline O(n+m), Farach-Colton-Bender O(1), binary lifting O(log N)), each with a citation that I checked against the article. Every claim is verifiable, which the plain answer isn't.
- **Plain LLM better or equal:** `-01` (fast power), `-03` (BFS vs DFS), `-06` (substring hashing), `-08` (Manacher). The plain LLM gave full, correct explanations; RAG refused. `-07` (Floyd cycle detection) was equal: both correct, and RAG's steps were all cited.
- **RAG failed:** `-10` (Dinic vs Edmonds-Karp). The plain LLM swapped the two complexities (said EK is O(V²E)), and RAG had both `dinic.md` and `edmonds_karp.md` in its sources, which state the correct bounds. But it refused, so it missed the one chance to fix a real hallucination.

**The main finding: over-refusal.** RAG refused **6 of my 10** answerable questions. In **5 of those 6** the right article was among the 5 sources (`binary-exp.md`, `breadth-first-search.md` ×3, `string-hashing.md`, `manacher.md`, `dinic.md` + `edmonds_karp.md`). So the problem is **not search, it's the model + prompt**. The rule "if the sources do not contain the answer, reply exactly …" makes `gemini-3.5-flash-lite` refuse whenever the sources don't state the answer in exactly the form asked (e.g. the BFS article explains BFS but never contrasts it with DFS). Only `-02` (primes) was partly a search problem.

*(Level 3)*
- **Refusal rate on unanswerable questions:** **5/5** (center a div, Raft, capital of Australia, backpropagation, Timsort galloping). Refusing what isn't in the notes works perfectly; the problem is refusing too much of what *is*.
- **Citation faithfulness:** **10/10**. I checked 10 cited sentences (`-04` ×2, `-05` ×3, `-07` ×5) against the source articles; every one is supported. One small note: the Farach-Colton-Bender sentence cites `rmq_linear.md` rather than `lca_farachcoltonbender.md`, but `rmq_linear.md` does state the O(N)/O(1) claim, so it is still faithful. When this model *does* answer, it is trustworthy.
- **Prompt experiments (from `week1_llm_runs.md`):**
  - **k = 2 / 5 / 10:** for "Why does Dijkstra fail with negative edges?", "longest palindromic substring in linear time" and "center a div", the answer was "not in my notes" at **every** k. More sources did not help, which confirms the refusals come from the prompt, not missing sources.
  - **Refusal rule removed (k = 5):** Manacher was answered correctly with a citation to [S1]. Dijkstra was answered but thinly ("designed for non-negative weights" [S3]), without the actual reason. "Center a div" was still declined, in the model's own words, with no citation. So removing the rule fixes over-refusal without causing made-up answers on this small test.
  - **Recommendation for Week 3:** soften the rule to "if the sources answer only part of the question, answer that part with citations and say what is missing", and/or use a stronger model (e.g. `gemini-3.8-flash`). Then re-measure both refusal rates.
- **Retriever choice:** I ran the comparison with BM25 (the best R@5). Since 5/6 refusals happened with the right article already retrieved, switching to dense or hybrid would not fix them. The bottleneck right now is generation, not retrieval.

## Reflection
- **Most surprising:** the strict "only use the sources" prompt made RAG *worse* than the plain LLM on most of my questions. It refused even when the exact article was in front of it. Also, the model got all the "classic trap" questions right but made an error in a simple worked example (Lyndon) and swapped two complexities (Dinic/EK).
- **What still feels fuzzy:** how to compare retrievers honestly with only 20 questions, when one question moves recall by 0.05 and every head-to-head was 1–3 questions apart.
- **3 questions for my mentor:**
  1. How should we balance refusing unanswerable questions (5/5 here) against over-refusing answerable ones (6/10)? Is there a standard way to measure both together?
  2. For questions with several gold articles (e.g. the MST ones), is recall the right metric, or should finding *any* gold article count as a hit?
  3. Should we add stemming ("primes" → "prime") to BM25, or leave that gap for embeddings/hybrid to cover?
