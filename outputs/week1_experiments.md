# Week 1 experiments

20 benchmark questions, 1124 chunks (heading-based corpus).

## 1. Chunking: heading-based vs fixed-size (BM25, k1=1.5, b=0.75)

| setup | R@1 | R@3 | R@5 | R@10 | MRR |
|---|---|---|---|---|---|
| heading-based (1124 chunks) | 0.44 | 0.71 | 0.80 | 0.87 | 0.67 |
| fixed-size 1000/100 (1858 chunks) | 0.44 | 0.63 | 0.73 | 0.80 | 0.67 |

## 2. BM25 speed (per query)

| version | ms / query |
|---|---|
| plain Python loop over all docs | 2.56 |
| numpy + inverted index | 0.043 |

Speed-up: **59x**. Same scores as the slow version: **True**.

## 3. Our BM25 vs the rank-bm25 library

Average top-5 overlap on 10 questions: **4.7 / 5**.

Why they differ: rank-bm25 uses idf = ln((N - df + 0.5)/(df + 0.5)), which goes **negative** for words in more than half the chunks, and then replaces those with a small floor (epsilon x average idf). Ours uses ln(1 + ...), which is always positive. Example: the most common token `1` is in 826/1124 chunks: our idf = 0.308, the library's raw idf = -1.018. The `+1` version is more sensible: a common word should count for little, never *against* a chunk.

## 4. BM25 tuning: Recall@5 (MRR in brackets)

| k1 \ b | 0.3 | 0.5 | 0.75 | 1.0 |
|---|---|---|---|---|
| 0.9 | 0.72 (0.68) | 0.72 (0.67) | 0.78 (0.66) | 0.78 (0.62) |
| 1.2 | 0.72 (0.72) | 0.72 (0.71) | 0.80 (0.70) | 0.85 (0.60) |
| 1.5 | 0.72 (0.72) | 0.72 (0.72) | 0.80 (0.67) | 0.85 (0.60) |
| 2.0 | 0.71 (0.74) | 0.75 (0.73) | 0.85 (0.67) | 0.80 (0.61) |

Best: k1=2.0, b=0.75 (Recall@5 0.85). With only 20 questions, one question = 0.05 of recall, so small differences in this grid are noise.

## 5. Embedding models and hybrid

| setup | R@1 | R@3 | R@5 | R@10 | MRR |
|---|---|---|---|---|---|
| bm25 | 0.44 | 0.71 | 0.80 | 0.87 | 0.67 |
| dense (MiniLM) | 0.55 | 0.67 | 0.78 | 0.83 | 0.73 |
| hybrid (bm25 + MiniLM) | 0.53 | 0.66 | 0.70 | 0.90 | 0.72 |
| dense (bge-small) | 0.42 | 0.72 | 0.78 | 0.86 | 0.66 |
| hybrid (bm25 + bge-small) | 0.57 | 0.73 | 0.76 | 0.90 | 0.75 |

## 6. Head-to-head at Recall@5 (is the difference real?)

| A vs B | only A finds it | only B finds it |
|---|---|---|
| bm25 vs dense (MiniLM) | 1 | 1 |
| bm25 vs hybrid (bm25 + MiniLM) | 3 | 1 |
| bm25 vs dense (bge-small) | 1 | 1 |
| bm25 vs hybrid (bm25 + bge-small) | 2 | 2 |

## 7. Misses of the best retriever (bm25), for categorising

| id | question | wanted | got (top 3) |
|---|---|---|---|
| mentors-01 | My shortest-path code gives wrong answers when some roads have a negative cost. Why does t | graph/bellman_ford.md, graph/dijkstra.md | graph/bellman_ford.md, graph/min_cost_flow.md, graph/all-pair-shortest-path-floyd-warshall.md |
| mentors-06 | How do I order a list of tasks so that every task comes after all the tasks it depends on? | graph/topological-sort.md | dynamic_programming/knapsack.md, graph/bellman_ford.md, dynamic_programming/longest_increasing_subsequence.md |
| mentors-07 | How can I find every place where a short pattern appears inside a long text in linear time | string/prefix-function.md, string/z-function.md, string/rabin-karp.md | algebra/fft.md, string/suffix-automaton.md, string/rabin-karp.md |
| mentors-08 | What is the cheapest way to build roads so that every city is connected to every other cit | graph/mst_kruskal.md, graph/mst_prim.md, graph/mst_kruskal_with_dsu.md | graph/mst_prim.md, geometry/convex_hull_trick.md, geometry/manhattan-distance.md |
| mentors-10 | How can I tell if the nodes of a graph can be painted with two colours so that no edge joi | graph/bipartite-check.md | graph/search-for-connected-components.md, data_structures/disjoint_set_union.md, graph/mst_kruskal.md |
| saharshgoenka0812-02 | I need every prime number up to about 10^7, and checking each number one by one is too slo | algebra/sieve-of-eratosthenes.md, algebra/prime-sieve-linear.md | num_methods/binary_search.md, algebra/primality_tests.md, algebra/prime-sieve-linear.md |
