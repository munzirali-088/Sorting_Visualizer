"""
sorting.py  -  sorting AND searching algorithms
-----------------------------------------------
Every algorithm here is a GENERATOR. It works on the structure `a` in place
(a Python list OR our LinkedList) and, at every step, it `yield`s an event.
The GUI plays the events as an animation and writes them into the history.
(Lines that contain `yield` only report a step; the rest is the real algorithm.)

Event formats
  ("compare", i, j, vi, vj)           two elements were compared
  ("swap",    i, j, vi, vj)           two elements exchanged places
  ("write",   i, value, note)         a value was written at index i
  ("fixed",   i)                      element i reached its final position
  ("range",   lo, hi, pivot_index)    Quick Sort: the part being partitioned
  ("split",   lo, mid, hi, depth)     Merge Sort: a part is divided in two
  ("merge_begin", lo, mid, hi, depth) Merge Sort: two sorted halves are merged
  ("merge_end",   lo, hi, depth)
  ("search_check", i, value, target)  Searching: element i is checked
  ("bs_range", low, mid, high)        Binary Search: current search window
  ("found", i)  /  ("not_found",)
"""


def _swap(a, i, j):
    """Swap a[i] and a[j] and return the matching 'swap' event."""
    vi, vj = a[i], a[j]
    a[i], a[j] = vj, vi
    return ("swap", i, j, vi, vj)


# ============================================================== SORTING
def bubble_sort(a):
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            yield ("compare", j, j + 1, a[j], a[j + 1])
            if a[j] > a[j + 1]:
                yield _swap(a, j, j + 1)
                swapped = True
        yield ("fixed", n - 1 - i)     # the biggest value has "bubbled" to the end
        if not swapped:                # no swaps in a full pass -> already sorted
            break


def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        smallest = i
        for j in range(i + 1, n):
            yield ("compare", smallest, j, a[smallest], a[j])
            if a[j] < a[smallest]:
                smallest = j
        if smallest != i:
            yield _swap(a, i, smallest)
        yield ("fixed", i)


def insertion_sort(a):
    for i in range(1, len(a)):
        j = i
        while j > 0:
            yield ("compare", j - 1, j, a[j - 1], a[j])
            if a[j - 1] > a[j]:
                yield _swap(a, j - 1, j)
                j -= 1
            else:
                break


def merge_sort(a):
    # Phase 1: announce every split (divide until one element is left).
    yield from _divide(0, len(a) - 1, 0)
    # Phase 2: merge the sorted pieces back together.
    yield from _merge_sort(a, 0, len(a) - 1, 0)


def _divide(lo, hi, depth):
    if lo >= hi:
        return
    mid = (lo + hi) // 2
    yield ("split", lo, mid, hi, depth)
    yield from _divide(lo, mid, depth + 1)
    yield from _divide(mid + 1, hi, depth + 1)


def _merge_sort(a, lo, hi, depth):
    if lo >= hi:
        return
    mid = (lo + hi) // 2
    yield from _merge_sort(a, lo, mid, depth + 1)       # sort left half
    yield from _merge_sort(a, mid + 1, hi, depth + 1)   # sort right half

    yield ("merge_begin", lo, mid, hi, depth)
    left = [a[k] for k in range(lo, mid + 1)]
    right = [a[k] for k in range(mid + 1, hi + 1)]
    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        yield ("compare", lo + i, mid + 1 + j, left[i], right[j])
        if left[i] <= right[j]:
            a[k] = left[i]
            yield ("write", k, left[i], "merge")
            i += 1
        else:
            a[k] = right[j]
            yield ("write", k, right[j], "merge")
            j += 1
        k += 1
    while i < len(left):
        a[k] = left[i]
        yield ("write", k, left[i], "merge (rest of left half)")
        i += 1
        k += 1
    while j < len(right):
        a[k] = right[j]
        yield ("write", k, right[j], "merge (rest of right half)")
        j += 1
        k += 1
    yield ("merge_end", lo, hi, depth)


def quick_sort(a):
    yield from _quick_sort(a, 0, len(a) - 1)


def _quick_sort(a, lo, hi):
    if lo > hi:
        return
    if lo == hi:
        yield ("fixed", lo)
        return
    pivot = a[hi]                       # the last element is the pivot
    yield ("range", lo, hi, hi)
    i = lo
    for j in range(lo, hi):
        yield ("compare", j, hi, a[j], pivot)
        if a[j] < pivot:
            if i != j:
                yield _swap(a, i, j)
            i += 1
    if i != hi:
        yield _swap(a, i, hi)           # put the pivot in its final place
    yield ("fixed", i)
    yield from _quick_sort(a, lo, i - 1)
    yield from _quick_sort(a, i + 1, hi)


def heap_sort(a):
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):        # build a max-heap
        yield from _heapify(a, n, i)
    for end in range(n - 1, 0, -1):            # move the max to the end
        yield _swap(a, 0, end)
        yield ("fixed", end)
        yield from _heapify(a, end, 0)


def _heapify(a, n, i):
    while True:
        largest = i
        left, right = 2 * i + 1, 2 * i + 2
        if left < n:
            yield ("compare", left, largest, a[left], a[largest])
            if a[left] > a[largest]:
                largest = left
        if right < n:
            yield ("compare", right, largest, a[right], a[largest])
            if a[right] > a[largest]:
                largest = right
        if largest == i:
            return
        yield _swap(a, i, largest)
        i = largest


def shell_sort(a):
    n = len(a)
    gap = n // 2
    while gap > 0:
        for i in range(gap, n):
            j = i
            while j >= gap:
                yield ("compare", j - gap, j, a[j - gap], a[j])
                if a[j - gap] > a[j]:
                    yield _swap(a, j - gap, j)
                    j -= gap
                else:
                    break
        gap //= 2


def counting_sort(a):
    values = [a[i] for i in range(len(a))]
    count = [0] * (max(values) + 1)
    for v in values:
        count[v] += 1
    k = 0
    for v in range(len(count)):
        while count[v] > 0:
            a[k] = v
            yield ("write", k, v, "from the count table")
            k += 1
            count[v] -= 1


def radix_sort(a):
    values = [a[i] for i in range(len(a))]
    exp = 1                                    # 1 = ones, 10 = tens, 100 = hundreds
    while max(values) // exp > 0:
        buckets = [[] for _ in range(10)]
        for v in values:
            buckets[(v // exp) % 10].append(v)
        values = [v for bucket in buckets for v in bucket]
        for k, v in enumerate(values):
            a[k] = v
            yield ("write", k, v, f"digit pass (x{exp})")
        exp *= 10


# ============================================================= SEARCHING
def linear_search(a, target):
    """Check every element from the start until the target is found."""
    for i in range(len(a)):
        yield ("search_check", i, a[i], target)
        if a[i] == target:
            yield ("found", i)
            return
    yield ("not_found",)


def binary_search(a, target):
    """Needs SORTED data. Look at the middle and throw away half every time."""
    low, high = 0, len(a) - 1
    while low <= high:
        mid = (low + high) // 2
        yield ("bs_range", low, mid, high)
        yield ("search_check", mid, a[mid], target)
        if a[mid] == target:
            yield ("found", mid)
            return
        if a[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    yield ("not_found",)


# name shown on the button -> function
ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort,
    "Shell Sort": shell_sort,
    "Counting Sort": counting_sort,
    "Radix Sort": radix_sort,
}

SEARCHES = {
    "Linear Search": linear_search,
    "Binary Search": binary_search,
}
