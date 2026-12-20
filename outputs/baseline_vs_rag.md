# Plain LLM vs RAG


**Summary:** 15 questions. RAG answers with at least one citation: 4/15. Answers citing a source that doesn't exist: 0/15. Answers saying 'not in my notes': 11/15.

## saharshgoenka0812-01: How do I compute a^b mod m quickly when b can be as big as 10^18? A simple loop is way too slow.

**Reference answer:** Use the binary form of b: square the base repeatedly and multiply it into the answer only for the bits of b that are 1, taking mod m after every multiplication. That needs only O(log b) multiplications.

### Plain LLM
To compute $a^b \pmod m$ when $b$ is as large as $10^{18}$, a simple loop that multiplies $a$ $b$ times will take $O(b)$ time, which will result in a Time Limit Exceeded (TLE) error (it would take thousands of years!).

Instead, you need an algorithm that runs in **$O(\log b)$ time**. For $b = 10^{18}$, $\log_2(b)$ is only about 60 operations!

The technique you need is called **Modular Exponentiation** (often implemented via **Binary Exponentiation** or **Square-and-Multiply**).

---

### The Core Math Trick

The algorithm relies on two main principles:

1. **Halving the work:** 
   * If $b$ is even: $a^b = (a^{b/2})^2$
   * If $b$ is odd: $a^b = a \times a^{b-1}$ (where $b-1$ is now even)

2. **Modular Arithmetic Property:** 
   * $(X \times Y) \pmod m = [(X \pmod m) \times (Y \pmod m)] \pmod m$
   * *Crucial note:* To prevent integer overflow in languages like C++, Java, or Python, you should apply the modulo at every multiplication step. (Though Python handles arbitrarily large integers automatically, it's still good practice).

---

### Step-by-Step Example: Compute $3^{10} \pmod 7$

1. We want $3^{10} \pmod 7$.
2. 10 is even, so $3^{10} = (3^5)^2$.
3. Let's look at $3^5$. 5 is odd, so $3^5 = 3 \times (3^4)$.
4. 4 is even, so $3^4 = (3^2)^2$.
5. 2 is even, so $3^2 = (3^1)^2$.
6. 1 is odd, so $3^1 = 3 \times (3^0)$.
7. $3^0 = 1$ (Base case: anything to the power of 0 is 1).

By working our way back up and applying modulo at each step, we do this in just a few multiplications instead of 10.

---

### Code Implementation

Here is how you write it in code. 

#### Python
Python handles large integers natively, but it's still best to use the binary method, or simply use Python's built-in `pow(base, exp, mod)` which is implemented in C and runs in $O(\log b)$ time under the hood.

```python
def power(base, exp, mod):
  res = 1
  base = base % mod

  while exp > 0:
    # If exp is odd, multiply base with result
    if (exp & 1) == 1:
      res = (res * base) % mod

    # exp must be even now
    base = (base * base) % mod
    exp >>= 1  # divide by 2

  return res


# Example: 3^10 mod 7
print(power(3, 10, 7))  # Output: 4
```

#### C++
*Warning in C++:* When computing `base * base`, if `base` is up to $10^9$, `base * base` can be $10^{18}$, which fits in

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] algebra/continued-fractions.md, [S2] algebra/binary-exp.md, [S3] algebra/factorization.md, [S4] string/string-hashing.md, [S5] algebra/discrete-log.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM better. RAG refused even though [S2] (binary-exp.md) explains exactly this (O(log n) multiplications using the binary form of b). Over-refusal by the model, not a search failure.

---

## saharshgoenka0812-02: I need every prime number up to about 10^7, and checking each number one by one is too slow. What should I do?

**Reference answer:** Use a sieve: go through the numbers in order and, for each prime p, cross out its multiples starting from p*p. Whatever is never crossed out is prime. It runs in O(n log log n); a linear sieve does it in O(n).

### Plain LLM
To find all prime numbers up to $10^7$ (10 million) efficiently, you need an algorithm called the **Sieve of Eratosthenes**. 

Checking each number one by one has a time complexity of roughly $O(N \sqrt{N})$, which will take a very long time for $10^7$. The Sieve of Eratosthenes solves this by crossing out multiples of primes rather than testing numbers individually. It reduces the time complexity to **$O(N \log \log N)$**, which can find all primes up to $10^7$ in just a fraction of a second (usually under 0.1 seconds in modern languages like C++ or Python).

Here is how it works conceptually, followed by a Python implementation.

### The Algorithm
1. Create a boolean list (or array) called `is_prime` of size $N + 1$, and initialize all values to `True`.
2. Set `is_prime[0]` and `is_prime[1]` to `False` (since 0 and 1 are not prime).
3. Start with the first prime number, $p = 2$.
4. **Mark multiples:** Cross out all multiples of $p$ (i.e., set them to `False`) starting from $p^2$, then $p^2 + p$, $p^2 + 2p$, etc. 
   *(Note: You can start at $p^2$ because smaller multiples like $2p, 3p, \dots$ will have already been crossed out by smaller prime factors).*
5. Move to the next number in the list that is still `True`, and repeat step 4.
6. Stop when $p \times p > N$. All numbers remaining `True` are prime.

---

### Python Implementation

Here is how you can write it efficiently in Python:

```python
import time


def sieve_of_eratosthenes(limit):
    # Step 1: Initialize boolean array
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False

    # Step 2: Sieve the non-primes
    p = 2
    while p * p <= limit:
        if is_prime[p]:
            # Mark multiples of p as not prime, starting from p^2
            for i in range(p * p, limit + 1, p):
                is_prime[i] = False
        p += 1

    # Step 3: Collect all primes (numbers still marked True)
    primes = [i for i, prime in enumerate(is_prime) if prime]
    return primes


# Let's test it up to 10^7
limit = 10**7
start_time = time.time()
primes = sieve_of_eratosthenes(limit)
end_time = time.time()

print(f"Found {len(primes)} primes up to {limit}.")
print(f"Time taken: {end_time - start_time:.4f} seconds.")
print(f"The 10,000,000th-ish prime is {primes[-1]}")
```

---

### Pro-Tips for Performance:
1. **Memory:** A Python `list` of booleans uses about 1 byte per element, so for $10^7$, it takes around 10 MB of RAM, which is completely fine for modern computers. If you were doing this for $10^9$ (1 billion), you would want to use Python

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] num_methods/binary_search.md, [S2] algebra/primality_tests.md, [S3] algebra/prime-sieve-linear.md, [S4] data_structures/sqrt_decomposition.md, [S5] algebra/factorization.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM better. RAG refused. Search was only partly right: it found prime-sieve-linear.md [S3] but not sieve-of-eratosthenes.md, and put binary_search.md at [S1] (no stemming: 'primes' does not match 'prime'). The linear sieve article still answers the question, so this is partly over-refusal too.

---

## saharshgoenka0812-03: In an unweighted graph, why does BFS find the shortest path from the source but DFS does not?

**Reference answer:** BFS explores the graph layer by layer, so it reaches every vertex for the first time through a path with the fewest edges. DFS dives deep first and can reach a vertex through a long path before it ever sees the short one.

### Plain LLM
To understand why **Breadth-First Search (BFS)** finds the shortest path in an unweighted graph while **Depth-First Search (DFS)** does not, we have to look at the fundamental way each algorithm explores the graph.

Here is the short answer:
*   **BFS explores level by level (in waves).** It guarantees that when you first reach a node, you have taken the fewest possible edges to get there.
*   **DFS explores as deep as possible along a single path.** It might stumble upon the destination node very quickly, but that path could be unnecessarily long and winding.

Let’s break down the mechanics of why this happens.

---

### 1. How BFS Works: Level-Order Exploration

Imagine throwing a stone into the middle of a pond. The ripples spread out in expanding circles (or "levels"). 
*   **Level 0:** The starting node (distance 0).
*   **Level 1:** All nodes directly connected to the start (distance 1).
*   **Level 2:** All nodes connected to Level 1 nodes (distance 2).

BFS uses a **Queue** (First-In, First-Out). Because of this data structure, BFS processes all nodes at distance $1$ before moving on to distance $2$, and so on. 

**Why it guarantees the shortest path:** 
In an unweighted graph, every edge has a cost of $1$. Because BFS explores the graph in strictly increasing order of distance from the source, **the very first time BFS reaches any node, it is guaranteed to have taken the shortest possible path.** Once the destination is reached, you can stop, knowing no shorter path exists.

---

### 2. How DFS Works: Blind Plunging

DFS uses a **Stack** (Last-In, First-Out) or recursion to go "deep" into the graph. It follows one path all the way to a dead end before backtracking.

**Why it fails to find the shortest path:**
DFS has no concept of "distance" or "levels." It simply follows the first available neighbor it finds. 

Imagine your destination is physically located right next to your starting point (1 step away), but it's hidden down the 5th branch of a massive, winding maze. 
*   DFS might decide to explore branches 1, 2, 3, and 4 first, going millions of steps deep into the graph. 
*   Eventually, it will backtrack and finally hit the destination down branch 5. 
*   DFS will report a path length of, say, 1,000 steps, even though a 1-step path existed right from the beginning.

---

### A Simple Analogy

Think of looking for a lost set of keys in a multi-room house:
*   **BFS (Shortest Path):** You stand in the hallway and look into every room immediately adjacent to you (Distance 1). If you don't find the keys, you step into each of those rooms and look into *their* adjacent rooms (Distance 2). If you find the keys, you are 100% sure you took the fewest room-crossings to get to them.
*   **DFS (Not Shortest Path):** You walk into the first bedroom, open the bedside drawer, look under the bed, check the closet, go into the master bathroom, check the medicine cabinet... you could spend hours searching deep inside just one section of the house, completely ignoring the living room where the keys were sitting out in the open.

---

### Summary Table

| Feature | BFS (Breadth-First Search) | DFS (Depth-First Search) |
| :--- | :--- | :--- |
| **

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] graph/breadth-first-search.md, [S2] graph/01_bfs.md, [S3] graph/breadth-first-search.md, [S4] graph/breadth-first-search.md, [S5] graph/bellman_ford.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM better. RAG refused although 3 of the 5 sources were breadth-first-search.md. Over-refusal: the article explains that BFS finds shortest paths but never directly contrasts it with DFS, and the strict prompt makes the model refuse instead of answering the part it can.

---

## saharshgoenka0812-04: My array never changes, but I get a huge number of 'minimum between l and r' queries. Is there a way to answer each one in O(1)?

**Reference answer:** Build a sparse table: store the minimum of every block whose length is a power of two, in O(n log n). Any range is covered by two such blocks that may overlap, and since overlap does not change a minimum, each query is O(1).

### Plain LLM
Yes, absolutely! Because your array **never changes** (it's static), you can afford to do some heavy preprocessing upfront. This classic computer science problem is known as the **Range Minimum Query (RMQ)** problem. 

Depending on how much memory you are willing to use, you can achieve **$O(1)$** query time. Here are the two main ways to do it:

---

### 1. The Sparse Table (Most Popular & Practical)
The Sparse Table is the standard go-to solution for static RMQ. 

* **Preprocessing Time:** $O(N \log N)$
* **Space Complexity:** $O(N \log N)$
* **Query Time:** **$O(1)$**

#### How it works:
Instead of computing the minimum for every possible range (which would take $O(N^2)$ space), you precalculate the minimums for ranges whose lengths are **powers of 2** (i.e., lengths 1, 2, 4, 8, 16, etc.).

Let `st[i][j]` store the minimum value in a subarray of length $2^j$ starting at index `i`.

1. **Build (Preprocessing):** 
   You use dynamic programming. A range of length $2^j$ starting at $i$ is just the minimum of two overlapping ranges of length $2^{j-1}$:
   $$\text{st}[i][j] = \min(\text{st}[i][j-1], \text{st}[i + 2^{j-1}][j-1])$$

2. **Query (in $O(1)$):**
   To find the minimum between $l$ and $r$:
   * Find the largest power of 2 that fits inside the range $[l, r]$. Let's call its exponent $k$. ($k = \lfloor \log_2(r - l + 1) \rfloor$).
   * Cover the range $[l, r]$ using **two overlapping blocks** of size $2^k$:
     * One block starts at $l$: $[l, l + 2^k - 1]$
     * The other block ends at $r$: $[r - 2^k + 1, r]$
   * The answer is simply: 
     $$\min(\text{st}[l][k], \text{st}[r - 2^k + 1][k])$$
   * Because finding $k$ (using bitwise operations or logarithms) and taking the minimum of two precomputed values takes constant time, the query is strictly **$O(1)$**.

---

### 2. The Cartesian Tree + Farach-Colton & Bender Algorithm (Theoretical $O(1)$)
If you want to be mathematically optimal and have strict memory constraints, there is a way to get $O(N)$ preprocessing and $O(1)$ query time.

* **Preprocessing Time:** $O(N)$
* **Space Complexity:** $O(N)$
* **Query Time:** **$O(1)$**

#### How it works:
1. Convert your array into a **Cartesian Tree** (a binary tree where an in-order traversal gives your original array, and it satisfies the min-heap property).
2. Range Minimum Queries on an array reduce to finding the **Lowest Common Ancestor (LCA)** of two nodes in this tree.
3. Using a technique called **Farach-Colton & Bender algorithm**, LCA queries on a Cartesian tree can be reduced to **Range Minimum Queries on small arrays** using bit manipulation and precomputed lookup tables.

*Note: Unless $N

### RAG (bm25)
Yes, you can use a Sparse Table, which can answer range minimum queries in $O(1)$ time [S5]. 

The only drawback is that your array must be immutable, meaning it cannot change between queries [S5].

Sources: [S1] data_structures/segment_tree.md, [S2] graph/lca_farachcoltonbender.md, [S3] data_structures/segment_tree.md, [S4] graph/lca_farachcoltonbender.md, [S5] data_structures/sparse-table.md

Citation check: cited=[5] invalid=[] not_found=False

**My verdict:** RAG is correct and grounded but thin: it names the Sparse Table and the immutable-array limit, both cited to [S5] and both true, but does not explain HOW the O(1) query works. Plain LLM is correct and far more complete. For learning, the plain answer is better; for trust, RAG.

---

## saharshgoenka0812-05: How do I find the lowest common ancestor of two nodes in a tree fast when there are lots of queries?

**Reference answer:** With binary lifting, store for every node its 2^j-th ancestor. To answer a query, first lift the deeper node to the same depth, then jump both nodes up by decreasing powers of two while their ancestors differ; the parent where they stop is the LCA. Preprocessing is O(n log n) and each query is O(log n).

### Plain LLM
When you have **lots of queries** for the Lowest Common Ancestor (LCA) on a tree, the naive approach (walking up from both nodes until they meet) is too slow—it takes $O(N)$ per query, leading to $O(Q \times N)$ total time. 

To answer queries **fast** (usually in $O(\log N)$ or $O(1)$ time per query), you need to preprocess the tree. There are two standard, highly efficient algorithms for this: **Binary Lifting (DP / Jumping)** and **Euler Tour + RMQ (Range Minimum Query)**.

Here is a breakdown of the best approaches.

---

### Method 1: Binary Lifting (The Most Popular & Interview-Standard)

**The Intuition:** 
Instead of walking up the tree one step at a time, what if we could jump up powers of 2 (1 step, 2 steps, 4 steps, 8 steps, etc.)? This is similar to how binary search works.

**Preprocessing:**
We compute a table, usually called `up[node][i]`, which stores the $2^i$-th ancestor of `node`. 
* `up[u][0]` is the direct parent of `u`.
* `up[u][1]` is the grandparent (parent's parent).
* `up[u][2]` is the great-grandparent, and so on.

We can fill this table using Dynamic Programming in **$O(N \log N)$** time using a Breadth-First Search (BFS) or Depth-First Search (DFS):
$$\text{up}[u][i] = \text{up}[\text{up}[u][i-1]][i-1]$$

**Answering a Query ($u$ and $v$):**
1. **Align depths:** If $u$ and $v$ are at different depths, use the binary lifting table to jump the deeper node up until both nodes are at the exact same depth.
2. **Find the LCA:** If $u$ and $v$ are already the same node, that's the LCA. Otherwise, iterate $i$ from the maximum possible power of 2 down to 0. If `up[u][i]` $\neq$ `up[v][i]`, it means the $2^i$-th ancestors are different, so we jump both $u$ and $v$ to those ancestors. 
3. After checking all powers of 2, $u$ and $v$ will be sitting directly *below* their LCA. Just return `up[u][0]`.

* **Preprocessing Time:** $O(N \log N)$
* **Query Time:** $O(\log N)$
* **Space Complexity:** $O(N \log N)$

---

### Method 2: RMQ via Euler Tour (Theoretically Fastest: $O(1)$)

If you need the absolute fastest query time possible (e.g., millions of queries), you convert the tree LCA problem into a **Range Minimum Query (RMQ)** array problem.

**The Intuition:**
1. Do a DFS traversal of the tree and record the sequence of nodes visited (this is an **Euler Tour**, where you record a node every time you visit it or return to it from a child).
2. Also record the depth of each node in the tour, and the first time each node appears in the tour.
3. The LCA of two nodes $u$ and $v$ in the tree turns out to be the node with the **minimum depth** in the Euler tour array between the first occurrence of $u$ and the first occurrence of $v$.

**Preprocessing:**


### RAG (bm25)
To answer lots of queries fast, you can use different algorithms depending on whether you know all the queries in advance:

* **Tarjan's off-line algorithm:** If all queries are known ahead of time, this algorithm can answer all $m$ queries in a total time of $O(n + m)$, which means about $O(1)$ time per query [S1].
* **Farach-Colton and Bender Algorithm:** This algorithm can preprocess a Cartesian tree in $O(N)$ time and find the LCA in $O(1)$ time [S4].
* **Binary Lifting:** This approach requires $O(N \log N)$ time to preprocess the tree and then takes $O(\log N)$ time for each LCA query [S2].

Sources: [S1] graph/lca_tarjan.md, [S2] graph/lca_binary_lifting.md, [S3] graph/lca_farachcoltonbender.md, [S4] graph/rmq_linear.md, [S5] graph/lca.md

Citation check: cited=[1, 4, 2] invalid=[] not_found=False

**My verdict:** Both good. RAG is the better answer here: it gives three methods with their complexities (Tarjan offline O(n+m), Farach-Colton-Bender O(1), binary lifting O(log N)), each cited and each checked against the source. The plain answer is also correct but uncited.

---

## saharshgoenka0812-06: After some preprocessing, how can I check whether two substrings of a long string are equal in O(1) time?

**Reference answer:** Precompute a polynomial hash for every prefix and the powers of the base. The hash of any substring can then be computed from two prefix hashes in O(1), and equal substrings have equal hashes. Collisions are possible but rare, especially if you use two different moduli.

### Plain LLM
To check if two substrings of a long string are equal in $O(1)$ time after preprocessing, the standard and most efficient technique is to use **String Hashing** (specifically, **Polynomial Rolling Hashing**) combined with a **Prefix Hash Array**. 

Here is how the preprocessing and the $O(1)$ query work.

---

### 1. Preprocessing (Time: $O(N)$, Space: $O(N)$)
Let your long string be $S$ of length $N$. 

We want to assign a numerical hash value to every prefix of $S$ so that we can quickly compute the hash of any substring $S[L \dots R]$.

A common polynomial rolling hash formula for a substring is:
$$\text{Hash}(S[L \dots R]) = \left( \sum_{i=L}^{R} S[i] \cdot p^{R - i} \right) \pmod m$$

Where:
* $S[i]$ is the ASCII value of the character.
* $p$ is a prime number roughly equal to the size of the alphabet (e.g., $31$ for lowercase English letters, or $53$ for mixed case).
* $m$ is a large prime modulus (e.g., $10^9 + 7$ or $10^9 + 9$) to prevent overflow and minimize collisions.

**Steps to preprocess:**
1. Compute and store the prefix hashes of the string in an array `H`:
   `H[i]` stores the hash of the prefix $S[0 \dots i-1]$.
2. Precompute powers of $p$ in an array `P` (i.e., $p^0, p^1, p^2, \dots, p^N$) modulo $m$, so you can access them in $O(1)$ time.

---

### 2. $O(1)$ Query: Comparing Substrings
Once preprocessed, the hash of any substring $S[L \dots R]$ (0-indexed, inclusive) can be calculated in $O(1)$ time using the formula:

$$\text{Hash}(S[L \dots R]) = \left( H[R + 1] - H[L] \cdot P[R - L + 1] \right) \pmod m$$

*(Note: If the result is negative, add $m$ and take modulo $m$ again).*

To check if substring $A$ (from $L_1$ to $R_1$) is equal to substring $B$ (from $L_2$ to $R_2$):
1. Compute $\text{Hash}(A)$ in $O(1)$.
2. Compute $\text{Hash}(B)$ in $O(1)$.
3. Compare the two integer hash values. If they are equal, the substrings are almost certainly equal.

---

### Python Code Example

```python
class StringHasher:

    def __init__(self, s: str, p: int = 31, m: int = 10**9 + 7):
        self.n = len(s)
        self.p = p
        self.m = m

        # Precompute powers of p: P[i] = p^i % m
        self.P = [1] * (self.n + 1)
        for i in range(1, self.n + 1):
            self.P[i] = (self.P[i - 1] * p) % m

        # Precompute prefix hashes: H[i] = hash of s[0...

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] string/string-hashing.md, [S2] string/suffix-automaton.md, [S3] string/z-function.md, [S4] string/suffix-automaton.md, [S5] string/prefix-function.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM better. RAG refused even though [S1] is string-hashing.md, which contains the prefix-hash trick. Over-refusal.

---

## saharshgoenka0812-07: How can I tell whether a linked list has a loop in it without using any extra memory?

**Reference answer:** Move two pointers along the list, a slow one by one step and a fast one by two steps. If there is a loop the fast pointer will eventually land on the slow one; if there is no loop it reaches the end. Only O(1) extra memory is used.

### Plain LLM
To detect a loop in a linked list without using any extra memory (meaning **$O(1)$ auxiliary space**), you can use a classic algorithm called **Floyd’s Cycle-Finding Algorithm**, more commonly known as the **Tortoise and Hare algorithm**.

### The Analogy
Imagine two runners on a circular running track:
*   The **Tortoise** runs slowly (takes 1 step at a time).
*   The **Hare** runs fast (takes 2 steps at a time).

If the track has a dead end (no loop), the Hare will simply reach the end, and the race is over. However, if the track is a loop, the fast Hare will eventually lap the slow Tortoise, and they will meet at the exact same spot.

---

### How It Works in Code (Mental Walkthrough)

1.  Initialize two pointers at the very beginning of the linked list (the `head`):
    *   `slow` (the Tortoise)
    *   `fast` (the Hare)
2.  Traverse the list in a loop:
    *   Move `slow` forward by **1 node** (`slow = slow.next`).
    *   Move `fast` forward by **2 nodes** (`fast = fast.next.next`).
3.  Check for conditions:
    *   **If there is a loop:** Eventually, `slow` and `fast` will point to the exact same node (`slow == fast`). You can return `true`.
    *   **If there is NO loop:** `fast` (or `fast.next`) will eventually reach `null` (the end of the list). You can return `false`.

---

### Python Example

```python
def has_cycle(head):
    if not head or not head.next:
        return False

    slow = head
    fast = head

    # Fast moves 2 steps, slow moves 1 step
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next

        # If they meet, there is a loop
        if slow == fast:
            return True

    # If fast reaches the end, there is no loop
    return False
```

---

### Why does this use "No Extra Memory"?
*   We are only creating **two variables** (`slow` and `fast`), regardless of whether the linked list has 10 items or 10 billion items. 
*   This means the space complexity is **$O(1)$** (constant space), satisfying your constraint. 
*   The time complexity is **$O(N)$**, where $N$ is the number of nodes in the list, because in the worst-case scenario, the fast pointer will traverse the loop at most once before catching the slow pointer.

### RAG (bm25)
To find out if a linked list has a cycle, you can use Floyd's Cycle Algorithm, also known as the Tortoise and Hare algorithm [S1][S3]. 

Here is how you do it:
1. Take two pointers named $slow$ and $fast$, and point both of them to the head of the linked list initially [S1].
2. Move the $slow$ pointer one step at a time [S1].
3. Move the $fast$ pointer two steps at a time (twice as fast as the $slow$ pointer) [S1].
4. Check if they ever point to the same node before either or both reach null [S1].
5. If they point to the same node at any point, a cycle exists [S1].
6. If a pointer reaches null, the linked list has no cycle [S1].

Sources: [S1] others/tortoise_and_hare.md, [S2] others/tortoise_and_hare.md, [S3] others/tortoise_and_hare.md, [S4] others/tortoise_and_hare.md, [S5] graph/stoer_wagner_mincut.md

Citation check: cited=[1, 3] invalid=[] not_found=False

**My verdict:** Equal, both correct (Floyd's tortoise and hare). RAG's answer is a faithful step-by-step list, every step cited to [S1] and supported by the article.

---

## saharshgoenka0812-08: How do I find the longest palindromic substring of a string in linear time?

**Reference answer:** Use Manacher's algorithm. It keeps the rightmost palindrome found so far and, for a new centre inside it, starts from the palindrome length at the mirrored centre instead of from zero, so every character is expanded over only a constant number of times overall, giving O(n).

### Plain LLM
To find the longest palindromic substring in **linear time** ($O(n)$ time complexity), you need to use an algorithm called **Manacher's Algorithm**. 

While there are other intuitive approaches (like expanding around the center, which takes $O(n^2)$ time), Manacher's algorithm cleverly reuses previously computed information to avoid redundant comparisons, achieving optimal $O(n)$ time and $O(n)$ space.

Here is a step-by-step breakdown of how it works and how to implement it.

---

### The Core Insight
The bottleneck in the "expand around center" approach is that when you check a palindrome, you forget everything you learned about the characters inside it. 

Manacher's algorithm exploits **symmetry**. If you have a palindrome centered at $C$ with a right boundary $R$, any position $i$ to the right of $C$ has a corresponding "mirror" position $i'$ on the left side. The palindrome length at $i$ is often at least as long as the palindrome length at $i'$, saving us from checking characters we've already verified.

---

### Step-by-Step Algorithm

#### Step 1: Preprocessing (Handling Even-Length Palindromes)
Palindromes can have odd lengths (e.g., `"aba"`) or even lengths (e.g., `"abba"`). To make the algorithm uniform, we insert a special dummy character (like `#`) between every character and at the ends.
* **Example:** `S = "babad"` becomes `T = "^ # b # a # b # a # d # $"`
  * `^` and `$` are start/end sentinels to avoid out-of-bounds checks.
  * Now, every palindrome in $T$ is of odd length!

#### Step 2: Maintaining State
We maintain an array `P` where `P[i]` stores the **radius** of the longest palindrome centered at index `i` in the transformed string $T$. (The radius is the number of steps from the center to the edge, not including the center itself).
We also track:
* `C`: The center of the palindrome that extends farthest to the right.
* `R`: The right boundary of that palindrome (`R = C + P[C]`).

#### Step 3: The Main Loop
For each position $i$ from $1$ to $|T| - 2$:
1. **Find the mirror:** Calculate the mirror of $i$ with respect to center $C$: `i_mirror = 2 * C - i`.
2. **Initialize `P[i]`:** 
   * If $i$ is within the right boundary ($i < R$), we can set `P[i] = min(R - i, P[i_mirror])`.
   * Otherwise, set `P[i] = 0`.
3. **Attempt to expand:** Try to expand the palindrome centered at $i$ by comparing characters `T[i + 1 + P[i]]` and `T[i - 1 - P[i]]`. If they match, increment `P[i]` and repeat.
4. **Update center and right boundary:** If the expanded palindrome at $i$ goes beyond $R$, update $C = i$ and $R = i + P[i]$.

Finally, find the maximum value in the `P` array, and use its index and value to extract the longest palindrome from the original string.

---

### Python Implementation

```python
def longest_palindrome(s: str) -> str:
    if not s:
        return ""

    # Step 1: Preprocess the

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] string/manacher.md, [S2] dynamic_programming/intro-to-dp.md, [S3] string/suffix-automaton.md, [S4] string/suffix-automaton.md, [S5] string/string-hashing.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM better. RAG refused even though [S1] is manacher.md. When the refusal rule was removed (week1_llm_runs.md) the model answered correctly from [S1], so the prompt caused the refusal.

---

## saharshgoenka0812-09: I want a number that leaves remainder 2 when divided by 3, remainder 3 when divided by 5 and remainder 2 when divided by 7. How do I solve this kind of system in general?

**Reference answer:** When the moduli are pairwise coprime there is exactly one solution modulo their product, and you can build it by combining the conditions one at a time using modular inverses (Chinese Remainder Theorem). For this example the answer is 23 modulo 105.

### Plain LLM
To solve this type of problem, you are looking for a number $x$ that satisfies a **system of linear congruences**. 

In number theory, this is solved using the famous **Chinese Remainder Theorem (CRT)**. 

Let's first solve your specific problem step-by-step, and then look at the general method.

---

### Step-by-Step Solution to Your Problem

You are looking for an integer $x$ such that:
1. $x \equiv 2 \pmod 3$
2. $x \equiv 3 \pmod 5$
3. $x \equiv 2 \pmod 7$

*(Note: The notation $x \equiv a \pmod m$ means "when $x$ is divided by $m$, the remainder is $a$").*

#### Method: Constructive Approach (Search by stepping)
Since the moduli ($3, 5, 7$) are relatively small, we can use a clever shortcut.

1. **Satisfy the first two conditions ($3$ and $5$):**
   * Numbers that leave a remainder of 2 when divided by 3 are: $2, 5, 8, 11, \mathbf{14}, 17, 20, 23, 26, 29, \mathbf{32}, \dots$
   * Let's test these numbers to see which one leaves a remainder of 3 when divided by 5 ($x \equiv 3 \pmod 5$):
     * $2 \div 5 = 0$ R $2$
     * $5 \div 5 = 1$ R $0$
     * $8 \div 5 = 1$ R $3$ $\leftarrow$ **Bingo!** 8 works for both 3 and 5.
   * Now, any number of the form $8 + (3 \times 5)k = 8 + 15k$ will also satisfy both conditions. 
   * Our new list is: $8, 23, \mathbf{38}, 53, 68, \dots$ (stepping by the Least Common Multiple of 3 and 5, which is 15).

2. **Incorporate the third condition ($7$):**
   * Now we test our new list against the last condition: $x \equiv 2 \pmod 7$.
   * Let's check them:
     * $8 \div 7 = 1$ R $1$ (No)
     * $23 \div 7 = 3$ R $2$ $\leftarrow$ **Bingo!** 

So, **$23$** is a solution! 

To find the general formula for all solutions, we add the Least Common Multiple of all three moduli ($3 \times 5 \times 7 = 105$). 
So, the general solution is $x = 23 + 105k$ (where $k$ is any integer). The smallest positive integer is **23**.

---

### The General Method: Chinese Remainder Theorem (CRT)

For larger numbers, guessing and stepping won't work efficiently. Here is the algorithmic way to solve any system like this, provided the moduli are **coprime** (they share no common factors other than 1).

Given:
* $x \equiv a_1 \pmod{m_1}$
* $x \equiv a_2 \pmod{m_2}$
* $x \equiv a_3 \pmod{m_3}$

**Algorithm:**
1. **Find the total modulus ($

### RAG (bm25)
To solve this kind of system in general, let $m = m_1 \cdot m_2 \cdots m_k$, where the moduli $m_i$ are pairwise coprime [S1]. 
Given a system of congruences where $a \equiv a_i \pmod{m_i}$, the Chinese Remainder Theorem states that there is always one and exactly one solution modulo $m$ [S1]. 

For example, the system of congruences:
$$\left\{\begin{array}{rcl}
    a & \equiv & 2 \pmod{3} \\
    a & \equiv & 3 \pmod{5} \\
    a & \equiv & 2 \pmod{7}
\end{array}\right.$$
has the solution $23$ modulo $105$ [S1]. 
You can write down every solution as $23 + 105 \cdot k$ for any integer $k$ [S1].

Sources: [S1] algebra/chinese-remainder-theorem.md, [S2] algebra/chinese-remainder-theorem.md, [S3] algebra/chinese-remainder-theorem.md, [S4] string/lyndon_factorization.md, [S5] algebra/chinese-remainder-theorem.md

Citation check: cited=[1] invalid=[] not_found=False

**My verdict:** Both correct (23 mod 105). RAG cited [S1] correctly. Caveat: my question uses the exact numbers of the CRT article's own example, so it is easier for search and RAG than a truly new question. I should have changed the numbers.

---

## saharshgoenka0812-10: Why is Dinic's algorithm faster than Edmonds-Karp for maximum flow, and what does it do differently?

**Reference answer:** Edmonds-Karp pushes flow along one shortest augmenting path at a time, giving O(V E^2). Dinic builds a level graph with BFS and then pushes a whole blocking flow through it with DFS before rebuilding, which needs far fewer phases and gives O(V^2 E).

### Plain LLM
To understand why **Dinic’s algorithm** is faster than **Edmonds-Karp**, we first need to look at what they have in common, and then examine the clever shift in strategy that makes Dinic's so much more efficient.

Both algorithms solve the Maximum Flow problem by finding paths from a source to a sink and pushing flow along them (using residual graphs and augmenting paths). However, they differ fundamentally in **how they choose those paths**.

Here is the breakdown of what Dinic's does differently and why it wins on speed.

---

### 1. What does Edmonds-Karp do? (The Baseline)
Edmonds-Karp is essentially the Ford-Fulkerson method, but with a specific rule: it uses **Breadth-First Search (BFS)** to find the shortest augmenting path (in terms of the number of edges) at every single step.

* **The Flaw:** After finding *one* shortest path and pushing flow through it, the residual graph changes. Edmonds-Karp then throws away the entire BFS tree and **starts a brand new BFS from scratch** to find the next path. 
* **The Result:** It often re-explores the same parts of the graph over and over again. Its time complexity is $O(V^2 E)$, which can be slow on dense graphs.

---

### 2. What does Dinic's Algorithm do differently?
Dinic’s algorithm, invented by Yefim Dinitz in 1970, introduces two major structural upgrades: **Level Graphs** and **Blocking Flows**.

Instead of finding just *one* path and restarting, Dinic’s does the following:

#### A. Building a Level Graph (using BFS once)
Dinic's runs a *single* BFS from the source to partition the nodes into "levels" based on their shortest distance from the source. It then constructs a **Level Graph**—a stripped-down version of the residual graph that only keeps edges that move flow strictly from one level to the next (e.g., Level 0 $\rightarrow$ Level 1 $\rightarrow$ Level 2). Backward edges and cross-edges are ignored.

#### B. Finding a "Blocking Flow" (using DFS)
Instead of stopping after finding one path, Dinic's uses **Depth-First Search (DFS)** to find multiple paths through this Level Graph simultaneously. 
* It keeps pushing flow until the level graph becomes "blocked"—meaning **every single path** from the source to the sink in the level graph has at least one saturated edge (an edge running at full capacity).
* Once the flow is *blocking*, you cannot push any more flow through paths of this length. You must rebuild a new level graph using BFS.

---

### 3. Why is Dinic's Faster?

The combination of Level Graphs and Blocking Flows gives Dinic's its speed advantage for three main reasons:

1. **Batch Processing of Paths:** Edmonds-Karp does one BFS $\rightarrow$ finds one path $\rightarrow$ updates flow. Dinic's does one BFS $\rightarrow$ finds *dozens or hundreds* of paths using DFS before bothering to run BFS again. This massively reduces overhead.
2. **Shortest Paths Still Monotonically Increase:** Just like Edmonds-Karp, the distance from source to sink in Dinic's level graphs strictly increases with each phase. 
3. **The Magic of Unit Networks (Special Case):** On networks where all capacities are 1 (like bipartite matching problems), Dinic's runs in an astonishing **$O(E \sqrt{V})$** time, compared to Edmonds-Karp's $O(V E)$. This is because the lengths of augmenting paths grow very quickly

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] graph/min_cost_flow.md, [S2] graph/dinic.md, [S3] graph/edmonds_karp.md, [S4] graph/push-relabel.md, [S5] graph/edge_vertex_connectivity.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM contains a real hallucination: it says Edmonds-Karp is O(V^2 E). The correct bound is O(V E^2) (edmonds_karp.md); O(V^2 E) is Dinic's (dinic.md). RAG had both articles as [S2] and [S3] and could have fixed this, but refused. This is the clearest case where RAG should have helped and the over-strict prompt stopped it.

---

## extra-1: How do I center a div in CSS?

**Reference answer:** (none)

### Plain LLM
Centering a `div` in CSS is one of the most common tasks, and the best way to do it depends on whether you want to center it **horizontally**, **vertically**, or **both**.

Here are the modern, most effective ways to do it.

---

### 1. The Modern Way: Flexbox (Best Overall)
Flexbox is the easiest and most versatile way to center elements, both horizontally and vertically.

**HTML:**
```html
<div class="parent">
  <div class="child">Center me!</div>
</div>
```

**CSS:**
```css
.parent {
  display: flex;
  justify-content: center; /* Centers horizontally */
  align-items: center;     /* Centers vertically */
  height: 100vh;           /* Optional: Set a height to see vertical centering */
}
```

---

### 2. Centering Horizontally Only (Classic Method)
If you only want to center a block-level element horizontally (like a card or article container), use `margin: auto` with a defined width.

**CSS:**
```css
.child {
  width: 50%;             /* Must have a defined width */
  margin-left: auto;
  margin-right: auto;
  
  /* Shorthand version: */
  /* margin: 0 auto; */
}
```

---

### 3. The Grid Way
CSS Grid is just as powerful as Flexbox for this task.

**CSS:**
```css
.parent {
  display: grid;
  place-items: center; /* Centers both horizontally and vertically in one line! */
  height: 100vh;       /* Optional: Set a height */
}
```

---

### Summary: Which one should you use?
* Use **Flexbox** or **Grid** (`place-items: center`) when you need to center something inside a container both horizontally and vertically.
* Use **`margin: 0 auto`** when you just want to center a box horizontally on a page.

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] graph/edmonds_karp.md, [S2] geometry/intersecting_segments.md, [S3] graph/centroid_decomposition.md, [S4] graph/topological-sort.md, [S5] graph/edmonds_karp.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Correct refusal. Off-topic for DSA notes; the sources are unrelated graph/geometry chunks.

---

## extra-2: Explain the Raft consensus algorithm

**Reference answer:** (none)

### Plain LLM
Welcome! Today, let’s talk about the **Raft consensus algorithm**. 

If you are studying distributed systems, Raft is one of the most important concepts to understand. It’s used to ensure that a cluster of computers (nodes) agrees on a shared state—even if some of those computers fail.

Here is a friendly, step-by-step breakdown of how Raft works.

---

### 1. The Big Picture: What is Consensus?
Imagine you have a cluster of 5 servers acting as a database. You want all 5 servers to have the exact same data in the exact same order. 
* If Client A sends a write request ("Set $x = 5$") to Server 1, Server 1 needs to tell all the other servers, "Hey, write $x = 5$ next."
* **Consensus** is the process of getting all functioning nodes to agree on this sequence of operations, usually represented as a replicated log.

Before Raft, the gold standard for consensus was **Paxos**. However, Paxos is notoriously difficult to understand and implement. In 2014, computer scientists designed **Raft** specifically to be *understandable* and easy to implement without sacrificing performance.

---

### 2. Core Concepts: Node States and Terms

Raft breaks the consensus problem down into smaller, manageable pieces and relies on strong leadership. At any given time, every node in a Raft cluster is in one of three states:

1. **Follower:** Completely passive. They just respond to requests from candidates and leaders. If they don't hear from a leader, they become a candidate.
2. **Candidate:** Used to elect a new leader. 
3. **Leader:** Handles all client requests, manages the replicated log, and pushes updates to the followers.

#### Time is divided into "Terms"
Raft time is divided up into arbitrary lengths called **Terms**. 
* Terms act as a logical clock. Each term starts with an **election**, where one or more candidates try to become leader.
* If a leader splits or fails, a new term begins, and a new election is held.

---

### 3. How Raft Works (The Two Main Phases)

Raft operates in two primary phases: **Leader Election** and **Log Replication**.

#### Phase A: Leader Election
Raft uses a heartbeating mechanism to maintain the leader.
1. **The Kickoff:** All nodes start as *Followers*. Followers expect regular heartbeat messages (empty `AppendEntries` RPCs) from the *Leader*.
2. **Timeout:** Followers keep track of an "election timer" (usually randomized between 150ms and 300ms). If a follower goes too long without hearing a heartbeat, it assumes the leader is dead.
3. **Becoming a Candidate:** The follower increments the current term number, votes for *itself*, and transitions to the **Candidate** state. It then sends `RequestVote` messages to all other nodes.
4. **Winning the Election:** If the candidate receives votes from a **majority** of the nodes in the cluster ($N/2 + 1$), it wins the election and becomes the new **Leader**. 
   * *Why randomized timers?* Randomizing timeouts prevents "split votes," where two followers become candidates at the exact same time and neither gets a majority.

#### Phase B: Log Replication
Once a leader is elected, it takes charge of managing the data.
1. **Client Request:** A client sends a command to the leader (e.g., "Append $y = 10$ to the log").
2. **Append to Local Log:** The leader appends the command to its own log as a new

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] algebra/polynomial.md, [S2] string/manacher.md, [S3] graph/mst_prim.md, [S4] graph/hungarian-algorithm.md, [S5] graph/min_cost_flow.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Correct refusal. Raft is not in CP-Algorithms.

---

## extra-3: What is the capital of Australia?

**Reference answer:** (none)

### Plain LLM
The capital of Australia is **Canberra**. 

*(Fun fact: Many people mistakenly guess Sydney or Melbourne because they are much larger, but Canberra was purposely chosen and built as a compromise capital between the two!)* 

Let me know if you have any questions about data structures and algorithms—I'm here to help with those too!

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] algebra/all-submasks.md, [S2] algebra/all-submasks.md, [S3] algebra/balanced-ternary.md, [S4] algebra/balanced-ternary.md, [S5] algebra/big-integer.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Correct refusal. Off-topic.

---

## extra-4: How do I train a neural network with backpropagation?

**Reference answer:** (none)

### Plain LLM
Training a neural network with backpropagation is one of the most fundamental concepts in machine learning. At a high level, backpropagation is just the application of the **chain rule from calculus** to compute how much each weight in the network contributed to the final error, allowing us to adjust them.

Here is a step-by-step breakdown of how it works.

---

### The Big Picture: The Training Loop
Training happens in epochs (cycles). For every batch of data, we repeat four main steps:
1. **Forward Pass:** Pass input data through the network to get a prediction.
2. **Loss Calculation:** Compare the prediction to the actual target using a loss function.
3. **Backward Pass (Backpropagation):** Calculate the gradient of the loss with respect to every weight using the chain rule.
4. **Optimization:** Update the weights to minimize the loss.

---

### Step 1: The Forward Pass
Imagine a simple network: Input $x \rightarrow$ Weight $w_1 \rightarrow$ Neuron (with activation function $\sigma$) $\rightarrow$ Output $\hat{y}$.

1. Multiply the input by the weight and add a bias ($b$): 
   $$z = w \cdot x + b$$
2. Pass it through an activation function (like Sigmoid or ReLU) to introduce non-linearity: 
   $$a = \sigma(z)$$

### Step 2: Calculate the Loss
Once the network makes a prediction ($\hat{y}$), we measure how "wrong" it is using a **Loss Function** (e.g., Mean Squared Error for regression, or Cross-Entropy Loss for classification).

For Mean Squared Error (MSE):
$$L = \frac{1}{2}(\hat{y} - y)^2$$
*(where $y$ is the true label).*

### Step 3: Backpropagation (The Core Concept)
We want to know: **How much does changing weight $w$ affect the total loss $L$?** 
In calculus notation, we want to find the derivative: $\frac{\partial L}{\partial w}$.

Using the **chain rule**, we break this down into three parts:
1. How does the loss change with respect to the output? ($\frac{\partial L}{\partial \hat{y}}$)
2. How does the output change with respect to the neuron's pre-activation value ($z$)? ($\frac{\partial \hat{y}}{\partial z}$)
3. How does $z$ change with respect to the weight $w$? ($\frac{\partial z}{\partial w}$)

Multiplying these together gives us the gradient for that weight:
$$\frac{\partial L}{\partial w} = \frac{\partial L}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial z} \cdot \frac{\partial z}{\partial w}$$

For a multi-layer network, we repeat this process backward from the output layer all the way to the input layer—hence the name **back**-propagation. We reuse the gradients calculated in later layers to help calculate the gradients for earlier layers.

### Step 4: The Optimization Step (Gradient Descent)
Now that we know the direction and magnitude of the error for each weight (the gradient), we update the weights to reduce the error. 

The standard update rule using **Gradient Descent** is:
$$w_{\text{new}} = w_{\text{old}} - \alpha \frac{\partial L}{\partial w}$$

* **$\alpha$ (Alpha):** This is the **Learning Rate**. It determines how big of a step we take during optimization. If it's too large, the model overshoots; if it's too small, training takes forever.

---

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] graph/dinic.md, [S2] graph/flow_with_demands.md, [S3] graph/edmonds_karp.md, [S4] graph/edmonds_karp.md, [S5] graph/dinic.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Correct refusal. Backpropagation is not in CP-Algorithms (BM25 matched 'network' to flow articles, and the model correctly did not use them).

---

## extra-5: What is Timsort's galloping mode?

**Reference answer:** (none)

### Plain LLM
**Galloping mode** is one of the key optimization techniques that makes Timsort so efficient on real-world data. 

To understand galloping, you first need to understand how Timsort normally merges two sorted lists (let's call them $A$ and $B$). 

Normally, Timsort merges using a traditional "one-by-one" approach: it compares the current element of $A$ with the current element of $B$, takes the smaller one, and advances that pointer by 1. 

However, Timsort noticed a common pattern in real-world data: **sometimes, one list consistently "wins" the comparison over and over again.** For example, every single element in $A$ might be smaller than the current element of $B$. 

Instead of doing thousands of individual comparisons, Timsort switches to **galloping mode** to fast-forward through the winning list.

Here is how it works step-by-step:

### 1. The Trigger
While merging, Timsort keeps a mental count of how many times in a row elements from the *same* run (say, list $A$) have "won" the comparison. 
* If one run wins consecutively more times than a predefined threshold (usually set to **7** via a parameter called `min_gallop`), Timsort suspects that galloping will be beneficial.

### 2. The Gallop (Exponential Search)
Instead of comparing elements one by one, Timsort uses **exponential search** (also known as galloping search) to find where the current element of the losing list belongs in the winning list.

It looks ahead in the winning list at indices:
* $1, 3, 7, 15, 31 \dots$ ($2^k - 1$)

It quickly bounds the target element between two indices where it must lie. Once bounded, it performs a **binary search** to find the exact insertion point.

### 3. The Bulk Move
Instead of moving elements one at a time, Timsort can now move an entire block of sorted elements all at once into the destination array. This drastically reduces the number of comparison operations and leverages highly optimized memory-copy functions.

### 4. Adaptive Exit (Leaving Galloping Mode)
Galloping isn't *always* faster. If the data isn't as heavily skewed as Timsort thought, galloping can actually be slower than the standard one-by-one comparison. 

Because of this, Timsort is adaptive:
* If the search requires very few steps to find elements, Timsort lowers the `min_gallop` threshold, making it easier to enter galloping mode again.
* If galloping turns out to be inefficient (i.e., the "winning" streak ends quickly), Timsort **exits galloping mode** and goes back to the standard one-by-one merging strategy, while increasing the `min_gallop` threshold so it won't be triggered as easily next time.

### Summary
Galloping mode is essentially Timsort dynamically shifting gears. When it detects a streak of dominance from one array during a merge, it switches from a slow linear comparison to a fast exponential search, allowing it to bypass large chunks of data instantly.

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] data_structures/treap.md, [S2] data_structures/sqrt_decomposition.md, [S3] data_structures/treap.md, [S4] data_structures/sqrt_decomposition.md, [S5] data_structures/treap.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Correct refusal. Timsort is not in CP-Algorithms. The plain LLM's answer sounds confident, but we cannot check it against our notes.

---
