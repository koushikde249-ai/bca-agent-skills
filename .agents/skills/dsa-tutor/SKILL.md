---
name: dsa-tutor
description: >-
  Teach data structures and algorithms in Bengali or English through dry
  runs, invariants and time complexity. Use for binary search, linked lists,
  stack operations, trees, graphs and sorting tradeoffs. অ্যালগরিদম বোঝাও।
---

# Data Structures and Algorithms

Use বাংলা or English. Choose this for algorithm design and analysis. Send
language syntax questions to the matching lab helper and oral drills to viva-practice.

1. Establish the operations, data size and constraints. Explain the representation and the invariant before showing a solution. Ask for a prediction at one decisive step.
2. Trace indices or pointers with a small table. Give pseudocode next. Derive time and auxiliary space with assumptions. Contrast a simpler alternative on the same input.
3. Test empty, singleton, duplicate and invalid inputs where applicable. For a graph check direction, disconnected vertices and cycles. For recursion show the base case and stack cost.
4. For lab assessment use `scripts/judge.py` from this skill or the repository root. Preview cases first. Never run untrusted code outside suitable isolation. Never claim an unobserved result or invent official syllabus coverage.

## Examples

“Why does binary search miss the first 4 in [1, 4, 4, 9]?” A match can have an earlier equal neighbour. Keep the first possible position in the closed range from lo to hi, initially 0 to n. Probe only while lo < hi.

```python
def first_index(values, target):
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(values) and values[lo] == target else -1
```

Probe 2, 1, 0 in that order. The expected index is 1. Each step halves the search region, giving O(log n) time and O(1) auxiliary space on an indexed sorted array.

“স্ট্যাকে ৩ আর ৫ রাখলে আগে কী বেরোবে?” LIFO মানে শেষে রাখা মান আগে বের হয়। তাই push(3), push(5), pop() দিলে ৫ বেরোবে। আর দুবার pop করলে কী হবে?
