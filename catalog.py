"""
catalog.py - the list shown in the right-hand column: what exists, what it
does, its complexity and which source code to show on double-click.
"""

import inspect

import animations
import sorting
import structures
import linkedlist

# (category, [items])  -> shown in the right column, in this order
CATEGORIES = [
    ("DATA STRUCTURES", ["Array", "Linked List", "Doubly Linked List", "Circular Linked List",
                         "Stack", "Queue", "Deque", "Priority Queue", "Hash Table",
                         "Binary Tree (BST)", "AVL Tree", "Graph"]),
    ("SEARCHING", ["Linear Search", "Binary Search"]),
    ("SORTING", ["Bubble Sort", "Selection Sort", "Insertion Sort", "Merge Sort",
                 "Quick Sort", "Heap Sort", "Shell Sort", "Counting Sort", "Radix Sort"]),
    ("ANALYSIS", ["Compare Performance", "Race Mode"]),
]


def _sort_complexity(best, avg, worst, space):
    return [("Best case", best), ("Average case", avg), ("Worst case", worst), ("Space", space)]


# kind: ds | search | sort | compare | race
ITEMS = {
    # ------------------------------------------------------ data structures
    "Array": dict(
        kind="ds",
        desc="Elements stored side by side in memory and reached by an index. "
             "Reading by index is instant, but inserting or deleting in the middle "
             "forces the other elements to shift.",
        complexity=[("Access by index", "O(1)"), ("Search", "O(n)"),
                    ("Insert / delete (middle)", "O(n)"), ("Append at end", "O(1)")],
        code=[animations.array_append, animations.array_insert, animations.array_delete,
              animations.array_update, animations.array_access]),
    "Linked List": dict(
        kind="ds",
        desc="A chain of nodes. Every node stores a value and a pointer to the next node. "
             "Insertion at the head only changes pointers, but reaching a position needs a walk "
             "from the head.",
        complexity=[("Insert at head", "O(1)"), ("Insert at tail", "O(n)"),
                    ("Search / access", "O(n)"), ("Delete a value", "O(n)")],
        code=[linkedlist.Node, linkedlist.LinkedList]),
    "Doubly Linked List": dict(
        kind="ds",
        desc="Every node has TWO pointers: next and prev, and the list keeps a TAIL pointer. "
             "It can be walked in both directions and the last node is reached in O(1).",
        complexity=[("Insert at head / tail", "O(1)"), ("Insert at position", "O(n)"),
                    ("Search", "O(n)"), ("Delete (node known)", "O(1)")],
        code=[linkedlist.DNode, linkedlist.DoublyLinkedList]),
    "Circular Linked List": dict(
        kind="ds",
        desc="A singly linked list whose last node points back to the head, so there is no NULL "
             "at the end: you can keep going around the circle.",
        complexity=[("Insert at head", "O(n)"), ("Insert at tail", "O(n)"),
                    ("Search", "O(n)"), ("Delete", "O(n)")],
        code=[linkedlist.Node, linkedlist.CircularLinkedList]),
    "Deque": dict(
        kind="ds",
        desc="Double-ended queue: elements can be added or removed at BOTH the front and the back. "
             "It works as a stack and as a queue at the same time.",
        complexity=[("push / pop front", "O(1)"), ("push / pop back", "O(1)"),
                    ("peek", "O(1)"), ("Space", "O(n)")],
        code=[structures.Deque]),
    "Priority Queue": dict(
        kind="ds",
        desc="The smallest value is always served first. It is stored as a binary min-heap in a "
             "list: new values bubble UP, and after removing the root the last value sinks DOWN.",
        complexity=[("insert", "O(log n)"), ("extract min", "O(log n)"), ("peek min", "O(1)"),
                    ("Build from n values", "O(n)")],
        code=[structures.PriorityQueue]),
    "Hash Table": dict(
        kind="ds",
        desc="A hash function (key % size) turns a key into a bucket number, so keys are found "
             "almost instantly. Two keys in one bucket = COLLISION, solved with Chaining or "
             "Linear Probing.",
        complexity=[("insert / search / delete (average)", "O(1)"), ("Worst case (many collisions)", "O(n)"),
                    ("Good load factor", "below 0.7"), ("Space", "O(n)")],
        code=[structures.HashTable]),
    "AVL Tree": dict(
        kind="ds",
        desc="A self-balancing BST. After every insert or delete the balance factor of each node "
             "(height left - height right) must be -1, 0 or +1; otherwise a ROTATION repairs it "
             "(LL, RR, LR, RL).",
        complexity=[("search / insert / delete", "O(log n)"), ("Height", "<= 1.44 log n"),
                    ("Rotations per insert", "at most 2"), ("Space", "O(n)")],
        code=[structures.AVLNode, structures.AVL]),
    "Stack": dict(
        kind="ds",
        desc="Last In, First Out (LIFO), like a pile of plates: you can only add (push) "
             "or remove (pop) at the TOP.",
        complexity=[("push", "O(1)"), ("pop", "O(1)"), ("peek", "O(1)"), ("Space", "O(n)")],
        code=[structures.Stack]),
    "Queue": dict(
        kind="ds",
        desc="First In, First Out (FIFO), like a line at a counter: new elements join at the "
             "REAR, elements leave from the FRONT.",
        complexity=[("enqueue", "O(1)"), ("dequeue", "O(1)"), ("front", "O(1)"), ("Space", "O(n)")],
        code=[structures.Queue]),
    "Binary Tree (BST)": dict(
        kind="ds",
        desc="Binary Search Tree: for every node, smaller values live in the LEFT subtree and "
             "bigger values in the RIGHT subtree. Inorder traversal gives sorted output.",
        complexity=[("Search / insert (balanced)", "O(log n)"),
                    ("Search / insert (worst)", "O(n)"), ("Traversal", "O(n)"), ("Space", "O(n)")],
        code=[structures.TreeNode, structures.BST]),
    "Graph": dict(
        kind="ds",
        desc="Vertices connected by edges. Type edges like A-B, A-C in the Elements box. "
             "BFS explores level by level with a queue, DFS goes as deep as possible with a stack.",
        complexity=[("BFS", "O(V + E)"), ("DFS", "O(V + E)"), ("Add edge", "O(1)"),
                    ("Space", "O(V + E)")],
        code=[structures.Graph]),
    # ----------------------------------------------------------- searching
    "Linear Search": dict(
        kind="search",
        desc="Checks the elements one by one from the start until the target is found. "
             "Works on any data, sorted or not.",
        complexity=_sort_complexity("O(1)", "O(n)", "O(n)", "O(1)"),
        code=[sorting.linear_search]),
    "Binary Search": dict(
        kind="search",
        desc="Needs SORTED data. Looks at the middle element and throws away the half that "
             "cannot contain the target, again and again.",
        complexity=_sort_complexity("O(1)", "O(log n)", "O(log n)", "O(1)"),
        code=[sorting.binary_search]),
    # ------------------------------------------------------------- sorting
    "Bubble Sort": dict(
        kind="sort",
        desc="Compares neighbours and swaps them if they are in the wrong order. After every "
             "pass the biggest remaining value has bubbled to the end.",
        complexity=_sort_complexity("O(n)", "O(n²)", "O(n²)", "O(1)"),
        code=[sorting._swap, sorting.bubble_sort]),
    "Selection Sort": dict(
        kind="sort",
        desc="Finds the smallest remaining element and swaps it into the next position of the "
             "sorted part. Makes few swaps but always many comparisons.",
        complexity=_sort_complexity("O(n²)", "O(n²)", "O(n²)", "O(1)"),
        code=[sorting._swap, sorting.selection_sort]),
    "Insertion Sort": dict(
        kind="sort",
        desc="Takes the next element and slides it left until it sits in the right place of the "
             "already sorted part, like sorting playing cards in your hand.",
        complexity=_sort_complexity("O(n)", "O(n²)", "O(n²)", "O(1)"),
        code=[sorting._swap, sorting.insertion_sort]),
    "Merge Sort": dict(
        kind="sort",
        desc="Divide and conquer: split the list in half again and again until every piece has "
             "ONE element, then merge the sorted pieces back together. (The divide phase is shown "
             "first, then the merge phase.)",
        complexity=_sort_complexity("O(n log n)", "O(n log n)", "O(n log n)", "O(n)"),
        code=[sorting.merge_sort, sorting._divide, sorting._merge_sort]),
    "Quick Sort": dict(
        kind="sort",
        desc="Picks a pivot (the last element), moves smaller values to its left and bigger "
             "values to its right, then sorts both sides the same way.",
        complexity=_sort_complexity("O(n log n)", "O(n log n)", "O(n²)", "O(log n)"),
        code=[sorting._swap, sorting.quick_sort, sorting._quick_sort]),
    "Heap Sort": dict(
        kind="sort",
        desc="Builds a max-heap, then repeatedly swaps the biggest value (the root) to the end "
             "and repairs the heap.",
        complexity=_sort_complexity("O(n log n)", "O(n log n)", "O(n log n)", "O(1)"),
        code=[sorting._swap, sorting.heap_sort, sorting._heapify]),
    "Shell Sort": dict(
        kind="sort",
        desc="Insertion sort on elements far apart (a gap) first, then with smaller and smaller "
             "gaps, so elements travel long distances quickly.",
        complexity=_sort_complexity("O(n log n)", "depends on gaps", "O(n²)", "O(1)"),
        code=[sorting._swap, sorting.shell_sort]),
    "Counting Sort": dict(
        kind="sort",
        desc="Does not compare elements. It counts how many times each value occurs and writes "
             "the values back in order. Good when the value range k is small.",
        complexity=_sort_complexity("O(n + k)", "O(n + k)", "O(n + k)", "O(k)"),
        code=[sorting.counting_sort]),
    "Radix Sort": dict(
        kind="sort",
        desc="Sorts digit by digit (ones, tens, hundreds ...) using buckets, without comparing "
             "whole numbers.",
        complexity=_sort_complexity("O(d·(n + b))", "O(d·(n + b))", "O(d·(n + b))", "O(n + b)"),
        code=[sorting.radix_sort]),
    # ------------------------------------------------------------ analysis
    "Race Mode": dict(
        kind="race",
        desc="Pick 2 to 4 sorting algorithms. They sort the SAME data side by side and every racer "
             "does one step (a comparison, swap or write) per tick, so you can see who finishes first.",
        complexity=[],
        code=[]),
    "Compare Performance": dict(
        kind="compare",
        desc="Runs the real algorithms on growing input sizes and draws charts of comparisons, "
             "data moves and execution time.",
        complexity=[],
        code=[]),
}


def kind_of(name):
    return ITEMS[name]["kind"]


def source_code(name):
    """Return the real Python source code of an item (what is actually running)."""
    parts = []
    for obj in ITEMS[name]["code"]:
        try:
            parts.append(inspect.getsource(obj).rstrip())
        except (OSError, TypeError):
            parts.append(f"# source of {getattr(obj, '__name__', obj)} is not available")
    return "\n\n\n".join(parts)


# Is the sort STABLE? (do equal values keep their original order?)
STABILITY = {
    "Bubble Sort": (True, "It only swaps neighbours that are strictly out of order, so equal values never pass each other."),
    "Selection Sort": (False, "The long-distance swap can jump an equal value over another one, e.g. [5a, 5b, 2] becomes [2, 5b, 5a]."),
    "Insertion Sort": (True, "An element moves left only past strictly bigger values, so equal values keep their order."),
    "Merge Sort": (True, "When two values are equal the one from the LEFT half is copied first (that is why the code uses <=)."),
    "Quick Sort": (False, "Partitioning swaps elements over long distances, so equal values can change their order."),
    "Heap Sort": (False, "Heap operations move values across the whole array, so equal values can change their order."),
    "Shell Sort": (False, "Gap-sorting moves elements over long distances, so equal values can change their order."),
    "Counting Sort": (True, "Stable when the standard version (counting positions, going backwards) is used. This animation shows the simple count-and-write version."),
    "Radix Sort": (True, "Every digit pass is stable; that is required for radix sort to work at all."),
}
STABLE_WHY = ("Why it matters: when you sort records (for example students) by marks and then by "
              "class, a STABLE sort keeps the earlier order among equal values.")
