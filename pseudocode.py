"""
pseudocode.py - the steps of each algorithm in plain words.
While an animation runs, the line that belongs to the current step lights up.

PSEUDO[name] = (lines, {event kind: line number})
"""

PSEUDO = {
    "Bubble Sort": ([
        "for pass = 1 to n-1:",
        "  for j = 0 to n-pass-1:",
        "    compare a[j] with a[j+1]",
        "    if a[j] > a[j+1]:",
        "      swap a[j], a[j+1]",
        "  the last element is now final",
        "  if no swap happened: stop",
    ], {"compare": 2, "swap": 4, "fixed": 5}),

    "Selection Sort": ([
        "for i = 0 to n-2:",
        "  smallest = i",
        "  for j = i+1 to n-1:",
        "    compare a[j] with a[smallest]",
        "    if a[j] < a[smallest]:",
        "      smallest = j",
        "  swap a[i], a[smallest]",
        "  a[i] is now final",
    ], {"compare": 3, "swap": 6, "fixed": 7}),

    "Insertion Sort": ([
        "for i = 1 to n-1:",
        "  j = i",
        "  while j > 0:",
        "    compare a[j-1] with a[j]",
        "    if a[j-1] > a[j]:",
        "      swap a[j-1], a[j]",
        "      j = j - 1",
        "    else: stop (it is in place)",
    ], {"compare": 3, "swap": 5}),

    "Merge Sort": ([
        "merge_sort(lo, hi):",
        "  if lo >= hi: return",
        "  mid = (lo + hi) / 2",
        "  DIVIDE into [lo..mid], [mid+1..hi]",
        "  merge_sort(lo, mid)",
        "  merge_sort(mid+1, hi)",
        "  MERGE the two sorted halves:",
        "    compare the front of each half",
        "    copy the smaller one back",
        "  copy what is left of either half",
    ], {"split": 3, "merge_begin": 6, "compare": 7, "write": 8, "merge_end": 9}),

    "Quick Sort": ([
        "quick_sort(lo, hi):",
        "  if lo >= hi: return",
        "  pivot = a[hi]",
        "  i = lo",
        "  for j = lo to hi-1:",
        "    compare a[j] with pivot",
        "    if a[j] < pivot:",
        "      swap a[i], a[j];  i = i + 1",
        "  swap a[i], a[hi]  (pivot to its place)",
        "  the pivot is now final",
        "  quick_sort(lo, i-1)",
        "  quick_sort(i+1, hi)",
    ], {"range": 2, "compare": 5, "swap": 7, "fixed": 9}),

    "Heap Sort": ([
        "build a max-heap from the array",
        "for end = n-1 down to 1:",
        "  swap a[0] (the largest) with a[end]",
        "  a[end] is now final",
        "  sift a[0] down inside a[0..end-1]:",
        "    compare with left and right child",
        "    swap with the larger child",
    ], {"compare": 5, "swap": 6, "fixed": 3}),

    "Shell Sort": ([
        "gap = n / 2",
        "while gap > 0:",
        "  for i = gap to n-1:",
        "    compare a[j-gap] with a[j]",
        "    if a[j-gap] > a[j]: swap them",
        "  gap = gap / 2",
    ], {"compare": 3, "swap": 4}),

    "Counting Sort": ([
        "k = the largest value",
        "count[v] = how often v occurs",
        "for v = 0 to k:",
        "  write v into the array count[v] times",
    ], {"write": 3}),

    "Radix Sort": ([
        "for each digit (ones, tens, hundreds ...):",
        "  put every number in the bucket of its digit",
        "  read the buckets 0..9 in order",
        "  write the numbers back into the array",
    ], {"write": 3}),

    "Linear Search": ([
        "for i = 0 to n-1:",
        "  is a[i] == target ?",
        "  if yes: return i   (FOUND)",
        "return NOT FOUND",
    ], {"search_check": 1, "found": 2, "not_found": 3}),

    "Binary Search": ([
        "low = 0,  high = n-1",
        "while low <= high:",
        "  mid = (low + high) / 2",
        "  is a[mid] == target ?",
        "  if yes: return mid   (FOUND)",
        "  if a[mid] < target: low = mid + 1",
        "  else: high = mid - 1",
        "return NOT FOUND",
    ], {"bs_range": 2, "search_check": 3, "found": 4, "not_found": 7}),
}
