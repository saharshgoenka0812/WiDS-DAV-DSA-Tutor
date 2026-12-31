Task 1: Sandbox (tutor/tools/sandbox.py)
I first implemented check_syntax. For Python, I used compile() inside a try-except block to catch syntax errors. For C++, I used g++ -fsyntax-only and a regex to extract the error lines.

A few things needed fixing:
- Sometimes g++ gives a fatal error instead of just an error, so I had to account for both.
- In classify, the order of checks matters. RE needs to be checked at the end; otherwise, MLE and OLE can get classified incorrectly.
- I didn't apply a memory limit to C++ because AddressSanitizer reserves a lot of memory and can cause programs to crash even when they are fine.
Result: All 15 tests passed.

I also tested three programs:
- Program 1 gave RE due to an IndexError at line 8.
- Program 2 gave TLE after 2.007 seconds.
- Program 3 gave CE at line 7 because of a missing colon.
I haven't implemented the optional verify_repair yet, so the tutor currently cannot verify whether a syntax fix actually works.

What I understood: The code runs in a separate process with resource limits. Also, getting an OK only means the program finished running, not that the answer is correct.
Task 2: Bug Set (benchmark/validate_code_sets.py + benchmark/bug_set/saharshgoenka0812.jsonl)
I started with two checks: check_logic, which verifies whether the input is valid, the code compiles, and the code actually gives a wrong answer on that input; and check_correct, which tests the code on the given samples and 20 random inputs.

Result: All 12 tests passed.

Initially, I made two bugs:
- Islands problem with incorrect r - 1 bounds.
- Inversions problem using < instead of <=.
Both of these failed the original sample tests themselves, which made them unrealistic. A student would easily catch these mistakes. So I replaced them with:
- An islands solution that only searches downwards and rightwards, which fails on a U-shaped island.
- A sliding window solution that removes old elements one step late because of an incorrect < condition.
My final set contains:
1. C++ knapsack with integer overflow using 3 items of value \(10^9\).
2. The islands problem with the restricted search directions.
3. The sliding window problem with the incorrect removal condition.
4. A correct knapsack solution that loops upwards but reads from a copy of the previous row.
What I understood: A good bug should pass all the sample tests and fail only on a specific input that exposes the mistake.
Task 3: Stress Tester (tutor/tools/stress.py)
I implemented stress_test with input sizes that increase gradually. The formula I used was n = 1 + t * max_n // n_tests. I also used a fixed random seed so that the same inputs are generated every time, making the results reproducible.

Result: All 12 tests passed.

For shrinking, I used a greedy approach. It tries smaller inputs one by one and picks the first one that still produces a failure. It then repeats the process with that smaller input. I also added a counter to prevent it from running indefinitely.

When I tested it on mentors-01, it found a bug after 42 tests and reduced the failing input to 1 1 after 4 shrinking steps.
- Expected output: 2
- Actual output: 1
- Total time: 3.9 seconds.
I haven't implemented the optional big_values_test yet, so bugs that only appear with very large numbers, such as integer overflow, can still be missed.
Task 4: Speed Checker (tutor/tools/complexity.py)
I implemented measure by running each input size 3 times and taking the fastest execution time.

For loglog_slope, I used np.polyfit to fit a straight line between log(input size) and log(execution time). I skipped runs that took less than 0.1 seconds because they are too short to give reliable measurements.

The basic idea is:
- Slope around 1 indicates O(n).
- Slope around 2 indicates O(n²).
Result on mentors-11:
Input size	Time taken
4,096	0.505 s
8,192	2.647 s
16,384	Did not finish within 4 s
The calculated slope was 1.94, which is close to 2. So the checker identified the solution as TOO SLOW.

One limitation is that I haven't implemented the optional predict_seconds function. Because of this, the checker can identify a solution as too slow if it exceeds the time limit, but otherwise it can only say that it is not sure whether the solution is fast enough.
Task 5: Agent (tutor/agent.py)
I first implemented parse_action. It extracts JSON from the model's response by taking everything between the first { and the last }. This handles cases where the model puts JSON inside Markdown code fences.

For run_agent, I kept a limit of 6 turns and allowed 1 retry.

I also added an evidence check: if the model claims that it has found a bug but none of the tools have actually reported a failure, the claim is rejected. If the model doesn't finish its task, a fixed fallback plan is used instead.

In compose_reply, I made sure the explanation of the logic comes first, followed by syntax fixes and then the suggested reading material. The tutor does not directly give away the solution.

Result: All 17 tests passed.

I tested mentors-01 using --no-model. It ran the sample tests and stress test using the fallback system, found the failing input 1 1, and asked a guiding question. It took around 3.9 seconds.

Some things still need improvement:
- The suggested reading material was sometimes unrelated. For example, it suggested a two-pointers topic for a Kadane's algorithm bug.
- I couldn't test the live model path because Ollama wasn't available.
- I haven't implemented the optional question_is_safe, so the tutor always uses its default question instead of the question generated by the model.
Task 6: Evaluation (tutor/eval/bug_metrics.py and reports/tables/bug_eval_tools.md)
I implemented three main functions: verify_failing_input, score_entry, and summarize.

verify_failing_input checks that the correct solution accepts the claimed input and that the student's solution actually fails on it. This prevents incorrect bug claims from being counted.

score_entry evaluates an entry across four different criteria, while summarize calculates the overall results.

Result: All 15 tests passed.

I evaluated 19 entries using only the tools and got the following results:
Metric	Result
Bugs found	12 out of 16 (75%)
False alarms	0 out of 3
Unverified claims	0
Correct syntax error lines	2 out of 2
Leaks	0
Average time per doubt	6.8 seconds
There were 4 bugs that the system missed:
- mentors-02 and my own saharshgoenka0812-01: Both involved C++ integer overflow and required very large input values to expose the bug. This is something the optional big_values_test could help catch.
- mentors-09 and mentors-10: Both involved a combination of syntax and logic errors. The code couldn't even run before the syntax errors were fixed. Catching these properly would require verify_repair and a working model.
What I understood: A good code tutor isn't judged only by how many bugs it finds. It is equally important that it doesn't report bugs in code that is actually correct. Both bug detection and avoiding false alarms matter.