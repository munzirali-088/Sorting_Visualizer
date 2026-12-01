"""
analysis.py - measures the real algorithms on growing inputs (for the charts).
"""

import random
import time

from sorting import ALGORITHMS, SEARCHES

SORT_SIZES = [10, 25, 50, 100, 200, 400]
SEARCH_SIZES = [10, 100, 1000, 5000, 10000]

SORT_CASES = ["Random input", "Sorted input", "Reversed input"]
SEARCH_CASES = ["Random target", "Target at start", "Target absent"]

METRICS = ["Comparisons", "Data moves", "Time (ms)"]


def make_sort_input(case, n):
    rng = random.Random(n)
    values = rng.sample(range(1000), n) if n <= 1000 else [rng.randint(0, 999) for _ in range(n)]
    if case == "Sorted input":
        return sorted(values)
    if case == "Reversed input":
        return sorted(values, reverse=True)
    return values


def _drain(generator):
    """Run a generator to the end and count what happened."""
    comparisons = moves = 0
    for event in generator:
        kind = event[0]
        if kind in ("compare", "search_check"):
            comparisons += 1
        elif kind in ("swap", "write"):
            moves += 1
    return comparisons, moves


def measure_sort(name, case, n):
    """Returns (comparisons, data_moves, milliseconds) for one run."""
    values = make_sort_input(case, n)
    best = None
    for _ in range(3 if n <= 100 else 1):
        data = list(values)
        start = time.perf_counter()
        comparisons, moves = _drain(ALGORITHMS[name](data))
        elapsed = time.perf_counter() - start
        best = elapsed if best is None else min(best, elapsed)
    assert data == sorted(values)
    return comparisons, moves, best * 1000


def measure_search(name, case, n):
    """Returns (comparisons, 0, milliseconds); the random case is an average of 25 targets."""
    data = list(range(0, n * 3, 3))                 # sorted, so both searches work
    rng = random.Random(n)
    if case == "Target at start":
        targets = [data[0]]
    elif case == "Target absent":
        targets = [-1]
    else:
        targets = [rng.choice(data) for _ in range(25)]
    total_cmp = 0
    start = time.perf_counter()
    for t in targets:
        total_cmp += _drain(SEARCHES[name](data, t))[0]
    elapsed = time.perf_counter() - start
    return total_cmp / len(targets), 0, elapsed * 1000 / len(targets)


def measure(group, name, case, n):
    return measure_sort(name, case, n) if group == "Sorting" else measure_search(name, case, n)


def _drain_steps(algorithm, values):
    """Number of steps (comparisons + swaps + writes) an algorithm needs for these values."""
    steps = 0
    for event in algorithm(list(values)):
        if event[0] in ("compare", "swap", "write"):
            steps += 1
    return steps
