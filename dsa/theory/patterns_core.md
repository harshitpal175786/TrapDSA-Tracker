# 🧩 Pattern: Two Pointers
**Logic:** Using two indices to traverse a data structure (usually an array or linked list) to optimize time complexity.

### Variations:
1. **Opposite Ends:** One pointer at start, one at end. (e.g., Two Sum in sorted array, Reverse Array).
2. **Same Direction:** Two pointers moving at different speeds. (e.g., Remove Duplicates, Middle of LL).
3. **Fast & Slow:** One pointer moves 2x faster. (e.g., Cycle Detection).

### When to Use:
- The input is **Sorted**.
- You need to find a **Pair** or a **Triplet**.
- You are dealing with **Linked Lists**.

---
# 🧩 Pattern: Sliding Window
**Logic:** Maintaining a "window" (subset) over an array/string that grows or shrinks based on conditions.

### Variations:
1. **Fixed Window:** The size `k` never changes. (e.g., Max Sum Subarray of size K).
2. **Variable Window:** The size changes until a condition is met. (e.g., Smallest Subarray with Sum >= X).

### When to Use:
- Finding a **Subarray** or **Substring**.
- Problem mentions **Contiguous** elements.
- Keywords: "Longest", "Shortest", "Maximum Sum".
