"""
quiz.py - makes NEW random questions every time ("what will the array look like after pass 2?").
Every correct answer is calculated by real code, so it is always right.
"""

import random

from sorting import binary_search, quick_sort
from structures import BST, HashTable, PriorityQueue


def _shuffle(correct, wrongs, rng):
    """Return (options, index_of_correct) with exactly 4 different options."""
    options = [correct]
    for w in wrongs:
        if w not in options:
            options.append(w)
    return options


def _finish(topic, text, correct, wrongs, why, rng, fmt=str):
    wrongs = [w for w in wrongs if w != correct]
    options = _shuffle(correct, wrongs, rng)[:4]
    while len(options) < 4:                         # rare: not enough different wrong answers
        options.append(None)
    rng.shuffle(options)
    answer = options.index(correct)
    return dict(topic=topic, q=text, options=[fmt(o) if o is not None else "—" for o in options],
                answer=answer, why=why, trap=False, dynamic=True)


def _variants(correct, rng, count=6):
    """Different wrong lists made by swapping two elements of the correct list."""
    out = []
    for _ in range(count * 3):
        c = list(correct)
        i, j = rng.sample(range(len(c)), 2)
        c[i], c[j] = c[j], c[i]
        if c != correct and c not in out:
            out.append(c)
        if len(out) >= count:
            break
    return out


# ------------------------------------------------------------ simple sorts
def bubble_after(arr, passes):
    a = list(arr)
    for p in range(passes):
        for j in range(len(a) - 1 - p):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def selection_after(arr, passes):
    a = list(arr)
    for i in range(passes):
        m = min(range(i, len(a)), key=lambda k: a[k])
        a[i], a[m] = a[m], a[i]
    return a


def insertion_after(arr, count):
    """The first `count` elements are sorted among themselves, the rest is untouched."""
    return sorted(arr[:count]) + list(arr[count:])


def q_bubble(rng):
    arr = rng.sample(range(1, 99), 6)
    k = rng.choice([1, 2, 3])
    correct = bubble_after(arr, k)
    wrongs = [bubble_after(arr, k - 1), bubble_after(arr, k + 1), sorted(arr)] + _variants(correct, rng)
    return _finish("Bubble Sort", f"Bubble sort is applied to {arr}.\nWhat does the array look like after pass {k}?",
                   correct, wrongs,
                   f"In every pass neighbours are compared from the left and the biggest remaining value moves to the end. "
                   f"After pass {k}: {correct}.", rng)


def q_selection(rng):
    arr = rng.sample(range(1, 99), 6)
    k = rng.choice([1, 2, 3])
    correct = selection_after(arr, k)
    wrongs = [selection_after(arr, k - 1), selection_after(arr, k + 1), sorted(arr)] + _variants(correct, rng)
    return _finish("Selection Sort", f"Selection sort is applied to {arr}.\nWhat does the array look like after pass {k}?",
                   correct, wrongs,
                   f"Each pass swaps the smallest value of the unsorted part into the next position. After pass {k}: {correct}.", rng)


def q_insertion(rng):
    arr = rng.sample(range(1, 99), 6)
    k = rng.choice([3, 4, 5])
    correct = insertion_after(arr, k)
    wrongs = [insertion_after(arr, k - 1), insertion_after(arr, k + 1), sorted(arr)] + _variants(correct, rng)
    return _finish("Insertion Sort", f"Insertion sort is applied to {arr}.\nWhat does the array look like after the first {k} elements have been inserted into the sorted part?",
                   correct, wrongs,
                   f"The first {k} elements are sorted among themselves, the others are not touched yet: {correct}.", rng)


def q_quick(rng):
    arr = rng.sample(range(1, 99), 7)
    work = list(arr)
    pivot_index = None
    for ev in quick_sort(work):
        if ev[0] == "fixed":
            pivot_index = ev[1]
            break
    correct = list(work)
    wrongs = [list(arr), sorted(arr)] + _variants(correct, rng)
    return _finish("Quick Sort", f"Quick sort (pivot = LAST element) is applied to {arr}.\nWhat does the array look like right after the FIRST partition?",
                   correct, wrongs,
                   f"The pivot {arr[-1]} ends in its final position (index {pivot_index}); smaller values are on its left, "
                   f"bigger values on its right: {correct}.", rng)


# --------------------------------------------------------------- searching
def q_binary(rng):
    arr = sorted(rng.sample(range(1, 99), rng.randint(9, 14)))
    present = rng.random() < 0.75
    target = rng.choice(arr) if present else rng.choice([x for x in range(1, 99) if x not in arr])
    count = sum(1 for ev in binary_search(arr, target) if ev[0] == "search_check")
    wrongs = [c for c in (count - 1, count + 1, count + 2, count - 2, count + 3) if c >= 1]
    what = f"find {target}" if present else f"find out that {target} is NOT in the list"
    return _finish("Binary Search", f"Sorted list: {arr}\nHow many comparisons does binary search need to {what}? (mid = (low + high) // 2)",
                   count, wrongs,
                   f"Every comparison looks at the middle of the remaining window and throws half away. It takes {count} comparisons.", rng)


# ---------------------------------------------------------- data structures
def q_tree(rng):
    values = rng.sample(range(10, 99), 6)
    tree = BST()
    for v in values:
        tree.insert(v)
    kinds = {"inorder": tree.inorder, "preorder": tree.preorder, "postorder": tree.postorder,
             "level-order": tree.level_order}
    kind = rng.choice(list(kinds))
    correct = kinds[kind]()
    wrongs = [fn() for name, fn in kinds.items() if name != kind] + _variants(correct, rng)
    rules = {"inorder": "Left, Node, Right", "preorder": "Node, Left, Right",
             "postorder": "Left, Right, Node", "level-order": "level by level, left to right"}
    return _finish("Binary Search Tree (BST)",
                   f"The values {values} are inserted into an empty BST in this order.\nWhat is the {kind.upper()} traversal?",
                   correct, wrongs, f"{kind.capitalize()} = {rules[kind]}. Result: {correct}.", rng)


def q_stack(rng):
    while True:
        stack, ops, values = [], [], rng.sample(range(1, 10), 6)
        v = iter(values)
        for _ in range(6):
            if stack and rng.random() < 0.4:
                ops.append("pop")
                stack.pop()
            else:
                x = next(v)
                ops.append(f"push({x})")
                stack.append(x)
        if stack:
            break
    correct = stack[-1]
    wrongs = [x for x in values if x != correct][:5]
    return _finish("Stack", "Start with an empty stack and do:\n" + ", ".join(ops) + "\nWhich value is on TOP now?",
                   correct, wrongs, f"The stack from bottom to top is {stack}, so the top is {correct}.", rng)


def q_hash(rng):
    base = rng.randint(0, 9)
    keys = [base + 10, base + 20, base + 30]
    table = HashTable(10, "Linear Probing")
    for k in keys:
        table.insert(k)
    new = base + 40
    probes, _ = table.insert(new)
    correct = probes[-1]
    wrongs = [(base + d) % 10 for d in range(0, 6) if (base + d) % 10 != correct]
    return _finish("Hash Table",
                   f"Hash table of size 10, hash(key) = key % 10, linear probing.\nKeys {keys} are inserted, then {new}. In which slot is {new} stored?",
                   correct, wrongs,
                   f"All these keys hash to slot {base}. Each collision moves one slot further: {new} ends in slot {correct}.", rng)


def q_heap(rng):
    values = rng.sample(range(1, 60), 5)
    pq = PriorityQueue()
    for v in values:
        pq.insert(v)
    correct = list(pq.heap)
    wrongs = [sorted(values), list(values), sorted(values, reverse=True)] + _variants(correct, rng)
    return _finish("Priority Queue (Heap)", f"The values {values} are inserted one by one into an empty MIN-heap.\nWhat does the heap list look like?",
                   correct, wrongs,
                   f"Each new value is added at the end and bubbles up while it is smaller than its parent: {correct}.", rng)


def q_merge(rng):
    arr = rng.sample(range(1, 99), rng.choice([5, 6, 7, 9]))
    mid = (len(arr) - 1) // 2
    correct = (arr[:mid + 1], arr[mid + 1:])
    wrongs = [(arr[:mid], arr[mid:]), (arr[:mid + 2], arr[mid + 2:]), (arr[:1], arr[1:])]
    return _finish("Merge Sort", f"Merge sort starts with {arr}.\nWhat are the two halves after the FIRST split? (mid = (lo + hi) // 2, left half = lo..mid)",
                   correct, wrongs,
                   f"mid = {mid}, so the left half is positions 0..{mid} and the right half is the rest: {correct[0]} | {correct[1]}.",
                   rng, fmt=lambda t: f"{t[0]}  |  {t[1]}")


GENERATORS = {"bubble": q_bubble, "selection": q_selection, "insertion": q_insertion, "quick": q_quick,
              "binary": q_binary, "tree": q_tree, "stack": q_stack, "hash": q_hash, "heap": q_heap,
              "merge": q_merge}
PASS_KINDS = ["bubble", "selection", "insertion", "quick", "merge"]      # "after pass k" style questions


def make_question(kind=None, rng=None):
    rng = rng or random
    kind = kind or rng.choice(list(GENERATORS))
    return GENERATORS[kind](rng)


def pass_quiz(count=8, rng=None):
    rng = rng or random.Random()
    return [make_question(rng.choice(PASS_KINDS), rng) for _ in range(count)]
