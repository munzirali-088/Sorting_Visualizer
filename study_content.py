"""
study_content.py - the text of the Study window.
TOPICS    : one page per data structure / algorithm (what, how, complexity, exam tips)
QUESTIONS : built-in exam questions (many are the classic traps that students lose marks on)
"""

# group, name, visualizer item (or None), sections [(heading, [lines])]
TOPICS = [
    ("BASICS", "Big-O Notation", None, [
        ("What is it?", [
            "Big-O tells you how the running time (or memory) of an algorithm GROWS when the input size n grows. "
            "It ignores machine speed and small constants."]),
        ("Common growth rates (slow growth to fast growth)", [
            "O(1) constant     - array access by index, stack push/pop",
            "O(log n) logarithmic - binary search (the input is halved each step)",
            "O(n) linear       - one loop over the data, linear search",
            "O(n log n)        - merge sort, heap sort, quick sort (average)",
            "O(n²) quadratic   - two nested loops: bubble, selection, insertion sort",
            "O(2ⁿ) exponential - trying every subset"]),
        ("Rules for simplifying", [
            "• Drop constants:  3n  becomes  O(n)",
            "• Keep only the biggest term:  n² + n + 7  becomes  O(n²)",
            "• Loops one after another ADD, nested loops MULTIPLY",
            "• The base of a logarithm does not matter: O(log₂ n) = O(log₁₀ n)"]),
        ("Best, average and worst case", [
            "The same algorithm can behave differently on different inputs. Worst case is the guarantee, "
            "best case is the lucky case, average case is the typical one."]),
        ("Exam tips", [
            "• 'Best case O(1)' does NOT make an algorithm O(1): always say which case you mean.",
            "• Space complexity counts the recursion stack too (recursive merge sort / quick sort).",
            "• O(n²) and O(n log n) are about growth, not exact running time: for tiny n an O(n²) sort can be faster."]),
    ]),

    ("DATA STRUCTURES", "Array", "Array", [
        ("What is it?", [
            "A block of elements stored one after another in memory. Every element has an index starting at 0, "
            "so element i is found with simple arithmetic."]),
        ("How it works", [
            "• Access a[i]: jump straight to the address, no searching.",
            "• Insert in the middle: every element after the position shifts one place right.",
            "• Delete from the middle: every element after the position shifts one place left.",
            "• Appending at the end needs no shifting (if there is free space)."]),
        ("Complexity", ["Access O(1)   Search O(n)   Insert/Delete in the middle O(n)   Append O(1)"]),
        ("Exam tips", [
            "• An array of size 5 has indices 0 to 4. Index 5 is an error (off-by-one is the #1 mistake).",
            "• Arrays are fast to read, slow to change in the middle; linked lists are the opposite.",
            "• Elements in an array are contiguous in memory; that is why caches love them."]),
    ]),

    ("DATA STRUCTURES", "Linked List", "Linked List", [
        ("What is it?", [
            "A chain of nodes. Each node stores a value and a pointer to the next node. The list is reached "
            "through HEAD; the last node points to NULL."]),
        ("How it works", [
            "• Insert at head: new.next = head; head = new. Only pointers change, nothing shifts.",
            "• Delete a node: make the previous node's next skip over it.",
            "• To reach position i you must walk i steps from the head.",
            "• Reverse: keep three pointers (previous, current, following) and flip every arrow."]),
        ("Complexity", ["Insert at head O(1)   Insert at tail O(n) (no tail pointer)   Search O(n)   Access by index O(n)"]),
        ("Exam tips", [
            "• Always keep a pointer to the rest of the list BEFORE you change a next pointer, or you lose the list.",
            "• Cycle detection: Floyd's slow/fast pointer method (fast moves 2 steps, slow 1; they meet if there is a cycle).",
            "• Middle node in one pass: when the fast pointer reaches the end, the slow pointer is in the middle."]),
    ]),

    ("DATA STRUCTURES", "Doubly Linked List", "Doubly Linked List", [
        ("What is it?", [
            "Every node has TWO pointers: prev and next. The list keeps HEAD and TAIL pointers, so you can walk "
            "forwards and backwards."]),
        ("How it works", [
            "• Insert at tail: new.prev = tail; tail.next = new; tail = new  (O(1), no walking).",
            "• Delete a known node: node.prev.next = node.next and node.next.prev = node.prev.",
            "• Inserting in the middle changes FOUR pointers."]),
        ("Complexity", ["Insert at head/tail O(1)   Delete a known node O(1)   Search O(n)   Extra memory: one more pointer per node"]),
        ("Exam tips", [
            "• Forgetting to update the prev pointers is the most common bug.",
            "• Deleting a node in a singly list needs the previous node (O(n) to find it); in a doubly list it is O(1)."]),
    ]),

    ("DATA STRUCTURES", "Circular Linked List", "Circular Linked List", [
        ("What is it?", [
            "A linked list whose last node points back to the head. There is no NULL at the end."]),
        ("How it works", [
            "• Traverse: start at head and stop when you are back at head (never wait for NULL!).",
            "• Inserting at the head also changes the LAST node's pointer, so the last node must be found first.",
            "• Used for round-robin scheduling and music players that loop."]),
        ("Complexity", ["Insert at head/tail O(n) without a tail pointer   Search O(n)   Delete O(n)"]),
        ("Exam tips", [
            "• A loop like  while (p != NULL)  runs FOREVER on a circular list.",
            "• A single-node circular list points to itself."]),
    ]),

    ("DATA STRUCTURES", "Stack", "Stack", [
        ("What is it?", [
            "Last In, First Out (LIFO). Like a pile of plates: you add and remove only at the TOP."]),
        ("How it works", [
            "• push(x): put x on top.   pop(): remove and return the top.   peek(): look at the top.",
            "• Overflow = push on a full stack. Underflow = pop on an empty stack."]),
        ("Where it is used", [
            "• Function calls (the call stack) and recursion.   • Undo in editors.",
            "• Balanced brackets check.   • Converting infix to postfix and evaluating postfix.   • DFS."]),
        ("Complexity", ["push O(1)   pop O(1)   peek O(1)"]),
        ("Exam tips", [
            "• Infix A+B*C becomes postfix ABC*+  (higher precedence operators come out first).",
            "• Postfix evaluation: numbers are pushed, an operator pops two numbers (the FIRST popped is the right operand).",
            "• Recursion without a base case ends in 'stack overflow'."]),
    ]),

    ("DATA STRUCTURES", "Queue", "Queue", [
        ("What is it?", [
            "First In, First Out (FIFO), like people in a line. Elements join at the REAR and leave from the FRONT."]),
        ("How it works", [
            "• enqueue(x): add at the rear.   dequeue(): remove from the front.",
            "• A circular queue reuses the free space at the start of the array, so no space is wasted."]),
        ("Where it is used", ["Printer jobs, CPU scheduling, BFS, buffers."]),
        ("Complexity", ["enqueue O(1)   dequeue O(1) (with a deque or linked list)"]),
        ("Exam tips", [
            "• Removing from the front of a plain Python list is O(n); use collections.deque for O(1).",
            "• A linear array queue wastes space after dequeues; that is why the circular queue exists."]),
    ]),

    ("DATA STRUCTURES", "Deque", "Deque", [
        ("What is it?", ["A double-ended queue: add or remove at BOTH ends."]),
        ("How it works", [
            "• push_front, push_back, pop_front, pop_back are all O(1).",
            "• If you only use one end it behaves as a stack; if you add at one end and remove at the other it is a queue."]),
        ("Exam tips", [
            "• Classic use: sliding window maximum, palindrome checking, undo/redo."]),
    ]),

    ("DATA STRUCTURES", "Priority Queue (Heap)", "Priority Queue", [
        ("What is it?", [
            "A queue where the element with the highest priority (here: the SMALLEST value) is served first, "
            "not the oldest. It is usually built as a binary heap stored in a list."]),
        ("How it works", [
            "• Parent of index i is (i-1)//2, children are 2i+1 and 2i+2.",
            "• insert: add at the end, then bubble UP while smaller than the parent.",
            "• extract_min: take the root, move the last element to the root, then sink DOWN by swapping with the smaller child."]),
        ("Complexity", ["insert O(log n)   extract_min O(log n)   peek O(1)   build heap from n values O(n)"]),
        ("Exam tips", [
            "• A heap is NOT sorted: only parent <= child is guaranteed.",
            "• Building a heap bottom-up is O(n), not O(n log n).",
            "• Dijkstra, Prim and heap sort all use a heap."]),
    ]),

    ("DATA STRUCTURES", "Hash Table", "Hash Table", [
        ("What is it?", [
            "Stores keys in buckets chosen by a hash function, e.g. bucket = key % table_size. "
            "Search, insert and delete take O(1) on average."]),
        ("Collisions", [
            "Two keys with the same bucket collide. Two ways to solve it:",
            "• Chaining: each bucket holds a list of keys.",
            "• Linear probing: try the next slot, then the next ... until a free slot is found (wrapping around)."]),
        ("Deleting in linear probing", [
            "You cannot just empty the slot: a later key may have been placed AFTER it, and the search would stop too early. "
            "So a tombstone marker is left."]),
        ("Complexity", ["Average O(1)   Worst case O(n) (everything in one bucket)   Load factor = keys / table size (keep it below about 0.7)"]),
        ("Exam tips", [
            "• Linear probing suffers from primary clustering (long runs of filled slots).",
            "• Chaining can hold more keys than buckets (load factor above 1); linear probing cannot.",
            "• A good hash function spreads keys evenly."]),
    ]),

    ("DATA STRUCTURES", "Binary Search Tree (BST)", "Binary Tree (BST)", [
        ("What is it?", [
            "A binary tree where, for every node, all values in the LEFT subtree are smaller and all values in the RIGHT subtree are bigger."]),
        ("How it works", [
            "• search/insert: compare with the node, go left or right, repeat.",
            "• delete: leaf = remove it; one child = replace by the child; two children = copy the in-order successor, then delete that node.",
            "• Traversals: Inorder (L, Node, R) gives SORTED order; Preorder (Node, L, R); Postorder (L, R, Node); Level-order uses a queue."]),
        ("Complexity", ["Balanced: search/insert/delete O(log n)   Worst case (sorted input = a straight line): O(n)"]),
        ("Exam tips", [
            "• Inserting sorted numbers 1,2,3,4,... creates a chain of height n, not a nice tree.",
            "• A binary tree with n nodes always has n+1 NULL child pointers.",
            "• To rebuild a tree you need inorder PLUS preorder (or postorder); one traversal alone is not enough."]),
    ]),

    ("DATA STRUCTURES", "AVL Tree", "AVL Tree", [
        ("What is it?", [
            "A BST that balances itself. The balance factor of a node = height(left) - height(right) must be -1, 0 or +1."]),
        ("Rotations", [
            "• LL case (left-left heavy): one RIGHT rotation.",
            "• RR case (right-right heavy): one LEFT rotation.",
            "• LR case: left rotation on the child, then right rotation.",
            "• RL case: right rotation on the child, then left rotation."]),
        ("Complexity", ["search/insert/delete O(log n) guaranteed   at most 2 rotations (one double rotation) per insertion"]),
        ("Exam tips", [
            "• Find the LOWEST unbalanced node on the path from the new node up to the root, then decide LL, RR, LR or RL from the first two steps of the path.",
            "• Inserting 10, 20, 30 gives an RR case: left rotation, root becomes 20.",
            "• Deletion may need rotations at several levels, not just one."]),
    ]),

    ("DATA STRUCTURES", "Graph (BFS and DFS)", "Graph", [
        ("What is it?", ["Vertices (nodes) connected by edges. Edges may be directed or undirected, weighted or not."]),
        ("How it works", [
            "• BFS (breadth-first): visit level by level using a QUEUE. Finds the shortest path in an unweighted graph.",
            "• DFS (depth-first): go as deep as possible, then backtrack, using a STACK (or recursion).",
            "• Adjacency list: each vertex stores its neighbours (space O(V+E)). Adjacency matrix: V×V table (space O(V²))."]),
        ("Complexity", ["BFS and DFS with an adjacency list: O(V + E)"]),
        ("Exam tips", [
            "• An undirected simple graph with n vertices has at most n(n-1)/2 edges.",
            "• Mark vertices as visited when you put them in the queue (BFS), or you will process them twice.",
            "• The visit order of DFS depends on the order you push neighbours."]),
    ]),

    ("SEARCHING", "Linear Search", "Linear Search", [
        ("What is it?", ["Check the elements one by one from the start until the target is found or the data ends."]),
        ("Complexity", ["Best O(1) (target is first)   Average O(n)   Worst O(n) (last or absent)   Space O(1)"]),
        ("Exam tips", [
            "• Works on UNSORTED data and on linked lists.",
            "• For a successful search the average number of comparisons is (n+1)/2."]),
    ]),

    ("SEARCHING", "Binary Search", "Binary Search", [
        ("What is it?", [
            "On SORTED data, compare the target with the middle element and throw away the half that cannot contain it. Repeat."]),
        ("How it works", [
            "low = 0, high = n-1. mid = (low + high) // 2.",
            "If a[mid] == target: found.  If a[mid] < target: low = mid + 1.  Else: high = mid - 1."]),
        ("Complexity", ["Best O(1)   Average and Worst O(log n)   Space O(1) iterative"]),
        ("Exam tips", [
            "• The data MUST be sorted. On unsorted data the answer is wrong.",
            "• Binary search on a linked list gives no benefit: reaching the middle costs O(n).",
            "• 1,000,000 sorted elements need at most about 20 comparisons."]),
    ]),

    ("SORTING", "Bubble Sort", "Bubble Sort", [
        ("What is it?", ["Compare neighbours and swap them if they are in the wrong order. After each pass the biggest remaining value is at the end."]),
        ("Complexity", ["Best O(n) (already sorted, with the 'no swap' check)   Average O(n²)   Worst O(n²)   Space O(1)   Stable"]),
        ("Exam tips", [
            "• The number of swaps equals the number of inversions in the input.",
            "• After pass k the last k elements are final.",
            "• Without the early-exit check even a sorted array costs O(n²)."]),
    ]),

    ("SORTING", "Selection Sort", "Selection Sort", [
        ("What is it?", ["Find the smallest element of the unsorted part and swap it to the front of that part."]),
        ("Complexity", ["Best, average and worst O(n²) (always n(n-1)/2 comparisons)   Space O(1)   NOT stable"]),
        ("Exam tips", [
            "• At most n-1 swaps: the fewest writes of the simple sorts.",
            "• It is not stable: the long swap can jump over an equal element."]),
    ]),

    ("SORTING", "Insertion Sort", "Insertion Sort", [
        ("What is it?", ["Take the next element and slide it left into its place inside the already sorted part, like sorting playing cards."]),
        ("Complexity", ["Best O(n) (sorted)   Average O(n²)   Worst O(n²) (reversed)   Space O(1)   Stable"]),
        ("Exam tips", [
            "• Best choice for small or nearly sorted data.",
            "• After processing the first k elements, those k elements are sorted among themselves (not final yet)."]),
    ]),

    ("SORTING", "Merge Sort", "Merge Sort", [
        ("What is it?", ["Divide and conquer: split the list in half until every piece has ONE element, then merge sorted pieces back together."]),
        ("How merging works", ["Compare the front elements of two sorted halves, copy the smaller one, repeat; copy what is left."]),
        ("Complexity", ["Best, average and worst O(n log n)   Space O(n)   Stable"]),
        ("Exam tips", [
            "• Needs extra memory O(n): it is not 'in place'.",
            "• For n = 8 there are log₂ 8 = 3 levels of splitting.",
            "• Great for linked lists and for data that does not fit in memory."]),
    ]),

    ("SORTING", "Quick Sort", "Quick Sort", [
        ("What is it?", ["Choose a pivot, put smaller values on its left and bigger values on its right, then sort both sides the same way."]),
        ("Complexity", ["Best/Average O(n log n)   Worst O(n²)   Space O(log n) average (recursion)   NOT stable"]),
        ("Exam tips", [
            "• Worst case: the pivot is always the smallest or biggest value, e.g. sorted input with the last element as pivot.",
            "• Random or median-of-three pivots avoid the worst case in practice.",
            "• After partitioning, the pivot is in its FINAL position."]),
    ]),

    ("SORTING", "Heap Sort", "Heap Sort", [
        ("What is it?", ["Build a max-heap, then repeatedly swap the biggest value (the root) to the end and repair the heap."]),
        ("Complexity", ["Best, average and worst O(n log n)   Space O(1) (in place)   NOT stable"]),
        ("Exam tips", ["• The only common sort that is both O(n log n) in the worst case AND in place."]),
    ]),

    ("SORTING", "Shell Sort", "Shell Sort", [
        ("What is it?", ["Insertion sort on elements that are a 'gap' apart, with the gap shrinking to 1. Far-away elements move quickly."]),
        ("Complexity", ["Depends on the gap sequence: about O(n log n) to O(n²). Space O(1). NOT stable"]),
        ("Exam tips", ["• The last pass (gap = 1) is a normal insertion sort on almost sorted data."]),
    ]),

    ("SORTING", "Counting Sort", "Counting Sort", [
        ("What is it?", ["Does NOT compare elements. It counts how often each value occurs and writes the values back in order."]),
        ("Complexity", ["O(n + k) where k is the range of values   Space O(k)"]),
        ("Exam tips", [
            "• Only sensible when k is small compared to n; sorting [1, 1000000] needs a huge count table.",
            "• It beats the O(n log n) comparison-sort limit because it does not compare."]),
    ]),

    ("SORTING", "Radix Sort", "Radix Sort", [
        ("What is it?", ["Sort numbers digit by digit (ones, tens, hundreds ...) with a stable sort for each digit."]),
        ("Complexity", ["O(d · (n + b)) with d digits and base b   Space O(n + b)"]),
        ("Exam tips", [
            "• LSD radix sort starts with the LEAST significant digit.",
            "• The digit sort MUST be stable or the result is wrong."]),
    ]),

    ("SORTING", "Choosing a Sort", None, [
        ("Which sort should I use?", [
            "• Small or nearly sorted data: Insertion sort.",
            "• Guaranteed O(n log n) and stability needed: Merge sort.",
            "• Fastest in practice for arrays: Quick sort (random pivot).",
            "• Guaranteed O(n log n) with O(1) extra memory: Heap sort.",
            "• Small integer range: Counting sort. Fixed-length numbers or strings: Radix sort."]),
        ("Important facts", [
            "• Any COMPARISON-based sort needs at least about n log n comparisons in the worst case.",
            "• Stable: Bubble, Insertion, Merge (and Counting/Radix in standard form).",
            "• Not stable: Selection, Quick, Heap, Shell.",
            "• In place (O(1) extra space): Bubble, Selection, Insertion, Heap, Shell. Merge sort is not."]),
    ]),
]


def _q(topic, question, options, answer, why, trap=False):
    return dict(topic=topic, q=question, options=options, answer=answer, why=why, trap=trap)


QUESTIONS = [
    # ---------------------------------------------------------------- Big-O
    _q("Big-O Notation", "What is the Big-O of  3n² + 5n + 20 ?",
       ["O(n²)", "O(n)", "O(3n²)", "O(n³)"], 0,
       "Drop the constants and keep only the biggest term: n². O(3n²) is not written because constants are ignored.", True),
    _q("Big-O Notation", "About how many comparisons does binary search need (worst case) for 1,000,000 sorted elements?",
       ["About 20", "About 1000", "About 500,000", "About 1,000,000"], 0,
       "log₂(1,000,000) is about 19.9, so at most 20 halvings."),
    _q("Big-O Notation", "A loop runs n times and inside it another loop runs n times. After it, one more loop runs n times. The total is:",
       ["O(n²)", "O(n³)", "O(2n)", "O(n log n)"], 0,
       "Nested loops multiply (n × n = n²); the extra loop adds n, and n² + n simplifies to n².", True),
    _q("Big-O Notation", "Which growth rate becomes slowest for large n?",
       ["O(2ⁿ)", "O(n²)", "O(n log n)", "O(n)"], 0,
       "Exponential growth beats every polynomial: 2ⁿ doubles with every extra element."),
    # ---------------------------------------------------------------- Array
    _q("Array", "An array has 5 elements. Which indices are valid?",
       ["0 to 4", "1 to 5", "0 to 5", "1 to 4"], 0,
       "Indexing starts at 0, so the last valid index is n - 1 = 4.", True),
    _q("Array", "What is the cost of inserting a value at the BEGINNING of an array with n elements?",
       ["O(n)", "O(1)", "O(log n)", "O(n²)"], 0,
       "Every existing element must shift one place to the right."),
    _q("Array", "Reading the element at index i of an array costs:",
       ["O(1)", "O(n)", "O(log n)", "O(i)"], 0,
       "The address is computed directly: start + i × size. No searching is needed."),
    # ---------------------------------------------------------- Linked list
    _q("Linked List", "What is the main disadvantage of a singly linked list compared with an array?",
       ["No direct access by index", "It needs shifting on insert", "It cannot grow", "It wastes no memory"], 0,
       "To reach position i you must walk i nodes from the head: O(n)."),
    _q("Linked List", "How many pointers do you need to reverse a singly linked list in one pass?",
       ["3 (previous, current, following)", "1", "2", "4"], 0,
       "'following' remembers the rest of the list before current.next is flipped to previous.", True),
    _q("Linked List", "Which method detects a cycle in a linked list using O(1) extra memory?",
       ["Slow and fast pointers (Floyd)", "Reversing the list", "Sorting the nodes", "Counting the nodes"], 0,
       "The fast pointer moves 2 steps and the slow pointer 1 step; they meet inside a cycle."),
    _q("Linked List", "What is the cost of inserting a node at the HEAD of a singly linked list?",
       ["O(1)", "O(n)", "O(log n)", "O(n²)"], 0,
       "new.next = head; head = new. Only two pointers change."),
    # ---------------------------------------------------- Doubly / circular
    _q("Doubly Linked List", "What extra cost does a doubly linked list have compared with a singly linked list?",
       ["One extra pointer per node", "Slower head insertion", "No tail access", "It cannot be reversed"], 0,
       "Every node stores prev as well as next."),
    _q("Doubly Linked List", "You are GIVEN a pointer to a node. Deleting it takes:",
       ["O(1) in a doubly list, O(n) in a singly list", "O(n) in both", "O(1) in both", "O(log n) in both"], 0,
       "A doubly list knows the previous node through prev; a singly list must search for it.", True),
    _q("Circular Linked List", "How do you stop a traversal of a circular linked list?",
       ["When you are back at the head", "When the next pointer is NULL", "After n/2 steps", "You cannot stop"], 0,
       "There is no NULL in a circular list: while (p != NULL) would loop forever.", True),
    _q("Circular Linked List", "A circular linked list has exactly one node. Where does its next pointer point?",
       ["To itself", "To NULL", "To the head's previous node", "It has no next pointer"], 0,
       "The only node is both head and tail, so the circle closes on itself."),
    # ---------------------------------------------------------------- Stack
    _q("Stack", "Push 1, push 2, push 3, then pop once. Which value comes out?",
       ["3", "1", "2", "Nothing"], 0, "LIFO: the last pushed value (3) leaves first."),
    _q("Stack", "Evaluate the postfix expression  5 3 + 2 *",
       ["16", "11", "13", "30"], 0,
       "5 + 3 = 8, then 8 × 2 = 16. Push numbers; an operator pops two and pushes the result.", True),
    _q("Stack", "Convert the infix expression  A + B * C  to postfix.",
       ["A B C * +", "A B + C *", "A + B C *", "* + A B C"], 0,
       "* has higher precedence than +, so B*C is done first: ABC*+.", True),
    _q("Stack", "Push 1, push 2, pop, push 3, push 4, pop. What is on TOP now?",
       ["3", "4", "2", "1"], 0, "Stack steps: [1] [1,2] [1] [1,3] [1,3,4] [1,3]. Top = 3."),
    _q("Stack", "Which data structure is used to check balanced brackets such as ( [ { } ] ) ?",
       ["Stack", "Queue", "Array only", "Hash table"], 0,
       "Push every opening bracket; every closing bracket must match the popped top."),
    _q("Stack", "A recursive function has no base case. What happens?",
       ["Stack overflow", "It returns 0", "Queue underflow", "Nothing; it stops by itself"], 0,
       "Each call adds a frame to the call stack until the memory is full."),
    # ---------------------------------------------------------------- Queue
    _q("Queue", "Enqueue 1, 2, 3, then dequeue once, then enqueue 4. Which element is at the FRONT?",
       ["2", "1", "3", "4"], 0, "Dequeue removed 1, so 2 is now first in line."),
    _q("Queue", "Which data structure does BFS use?",
       ["Queue", "Stack", "Heap", "Hash table"], 0, "BFS explores level by level: first discovered, first explored (FIFO)."),
    _q("Queue", "Why is a CIRCULAR queue better than a simple array queue?",
       ["It reuses the empty space at the front", "It is sorted", "It never gets full", "It is faster to search"], 0,
       "In a simple array queue the space freed by dequeues is wasted.", True),
    _q("Queue", "Which principle does a queue follow?",
       ["First In, First Out", "Last In, First Out", "Smallest In, First Out", "Random"], 0, "FIFO."),
    # ------------------------------------------------------ Deque / priority
    _q("Deque", "Which operations of a deque are O(1)?",
       ["Adding and removing at both ends", "Only adding at the back", "Searching", "Sorting"], 0,
       "A deque is designed for fast operations at both ends."),
    _q("Priority Queue (Heap)", "In a min-heap stored in a 0-indexed list, the parent of index i is:",
       ["(i - 1) // 2", "i // 2", "2i + 1", "i - 1"], 0,
       "Children of i are 2i+1 and 2i+2, so the parent is (i-1)//2. (i//2 is for 1-indexed heaps.)", True),
    _q("Priority Queue (Heap)", "Insert 5, 3, 8, 1 (in this order) into an empty min-heap. What is at the root?",
       ["1", "5", "3", "8"], 0, "The smallest value always bubbles up to the root."),
    _q("Priority Queue (Heap)", "Building a heap from n unsorted values (bottom-up) takes:",
       ["O(n)", "O(n log n)", "O(log n)", "O(n²)"], 0,
       "Most nodes are near the bottom and sink only a little: the sum is O(n), not n log n.", True),
    _q("Priority Queue (Heap)", "Is the list of a min-heap always sorted?",
       ["No, only parent <= child is guaranteed", "Yes, always", "Only for even sizes", "Only after extract_min"], 0,
       "Siblings and cousins can be in any order, e.g. [1, 5, 2, 9, 6].", True),
    # ------------------------------------------------------------ Hash table
    _q("Hash Table", "What is a collision?",
       ["Two different keys get the same bucket", "A key is deleted", "The table is empty", "The hash is negative"], 0,
       "Different keys, same hash value: both want the same slot."),
    _q("Hash Table", "Table size 10, hash = key % 10, linear probing. Insert 12, 22, 32. Where is 32 stored?",
       ["Slot 4", "Slot 2", "Slot 3", "Slot 5"], 0,
       "12 goes to 2, 22 collides and goes to 3, 32 collides twice and goes to 4.", True),
    _q("Hash Table", "A table of size 10 holds 7 keys. The load factor is:",
       ["0.7", "7", "1.7", "0.07"], 0, "Load factor = keys / table size = 7 / 10."),
    _q("Hash Table", "Why does linear probing use a tombstone when a key is deleted?",
       ["Marking the slot empty could stop later searches too early", "To save memory", "To sort the table", "To lower the load factor"], 0,
       "A later key may sit AFTER the deleted slot in a probe sequence; an empty slot would end the search.", True),
    _q("Hash Table", "What is the worst-case search time of a hash table with chaining?",
       ["O(n)", "O(1)", "O(log n)", "O(n²)"], 0, "If every key lands in the same bucket the chain has n nodes."),
    _q("Hash Table", "Long runs of filled slots in linear probing are called:",
       ["Primary clustering", "Chaining", "Rehashing", "Tombstoning"], 0, "Filled slots attract more keys, so the run keeps growing."),
    # ------------------------------------------------------------------ BST
    _q("Binary Search Tree (BST)", "Which traversal of a BST visits the values in sorted order?",
       ["Inorder", "Preorder", "Postorder", "Level-order"], 0, "Left, Node, Right visits the smaller values first."),
    _q("Binary Search Tree (BST)", "Insert 50, 30, 70, 20, 40 into a BST. What is the PREORDER traversal?",
       ["50 30 20 40 70", "20 30 40 50 70", "20 40 30 70 50", "50 30 70 20 40"], 0,
       "Preorder = Node, Left, Right: 50, then the left subtree (30 20 40), then 70."),
    _q("Binary Search Tree (BST)", "For the same tree (50, 30, 70, 20, 40) the POSTORDER traversal is:",
       ["20 40 30 70 50", "50 30 20 40 70", "20 30 40 50 70", "40 20 70 30 50"], 0,
       "Postorder = Left, Right, Node: 20 40 30 (left subtree), 70, then the root 50."),
    _q("Binary Search Tree (BST)", "What is the height of a BST built by inserting 1, 2, 3, 4, 5 in this order?",
       ["5 levels: it is a straight chain", "3 levels", "2 levels", "log 5 levels"], 0,
       "Each value is bigger than the previous one and goes right: the tree is a linked list and search is O(n).", True),
    _q("Binary Search Tree (BST)", "How is a node with TWO children deleted from a BST?",
       ["Replace it with its in-order successor (or predecessor), then delete that node", "Just remove it", "Replace it with the root", "Remove its parent"], 0,
       "The successor is the smallest value of the right subtree and has at most one child."),
    _q("Binary Search Tree (BST)", "A binary tree has n nodes. How many NULL child pointers does it have?",
       ["n + 1", "n", "n - 1", "2n"], 0,
       "There are 2n child slots and n - 1 of them are used by edges: 2n - (n - 1) = n + 1.", True),
    _q("Binary Search Tree (BST)", "What is the maximum number of nodes in a binary tree with 3 levels?",
       ["7", "6", "8", "3"], 0, "1 + 2 + 4 = 7 = 2³ - 1."),
    # ------------------------------------------------------------------ AVL
    _q("AVL Tree", "Which balance factors are allowed in an AVL tree?",
       ["-1, 0 and +1", "0 only", "-2 to +2", "Any value"], 0, "A balance factor of +2 or -2 triggers a rotation."),
    _q("AVL Tree", "Insert 10, 20, 30 into an AVL tree. Which rotation fixes it and what is the root afterwards?",
       ["Left rotation, root 20", "Right rotation, root 20", "Left rotation, root 30", "No rotation, root 10"], 0,
       "10 -> 20 -> 30 is an RR case (a right-leaning chain): a left rotation makes 20 the root.", True),
    _q("AVL Tree", "Insert 30, 10, 20 into an AVL tree. Which case is this?",
       ["LR case (double rotation), root 20", "LL case", "RR case", "No rotation needed"], 0,
       "20 is the RIGHT child of 10, which is the LEFT child of 30: left-right. Left rotation at 10, then right rotation at 30.", True),
    _q("AVL Tree", "What is the worst-case time of search in an AVL tree?",
       ["O(log n)", "O(n)", "O(1)", "O(n log n)"], 0, "Balancing keeps the height O(log n)."),
    _q("AVL Tree", "How many rotations does ONE insertion need at most?",
       ["One single or one double rotation", "log n rotations", "n rotations", "Never any"], 0,
       "After the first repair the subtree height is back to normal, so higher nodes are fine again."),
    # ---------------------------------------------------------------- Graph
    _q("Graph (BFS and DFS)", "Which data structures do BFS and DFS use?",
       ["BFS: queue, DFS: stack", "BFS: stack, DFS: queue", "Both use a queue", "Both use a heap"], 0,
       "BFS needs first-in-first-out order; DFS needs last-in-first-out (or recursion).", True),
    _q("Graph (BFS and DFS)", "Which traversal finds the shortest path (fewest edges) in an UNWEIGHTED graph?",
       ["BFS", "DFS", "Inorder", "Binary search"], 0, "BFS reaches every vertex by the fewest possible edges first."),
    _q("Graph (BFS and DFS)", "What is the maximum number of edges in an undirected simple graph with n vertices?",
       ["n(n - 1) / 2", "n²", "n - 1", "2n"], 0, "Every pair of vertices can have one edge: n choose 2."),
    _q("Graph (BFS and DFS)", "Time complexity of BFS with an adjacency LIST:",
       ["O(V + E)", "O(V²)", "O(E²)", "O(V log V)"], 0, "Every vertex and every edge is handled once."),
    _q("Graph (BFS and DFS)", "Space needed by an adjacency MATRIX:",
       ["O(V²)", "O(V + E)", "O(E)", "O(V)"], 0, "It stores one cell for every pair of vertices."),
    # ------------------------------------------------------------- Searching
    _q("Linear Search", "What is the best case of linear search?",
       ["O(1)", "O(n)", "O(log n)", "O(n²)"], 0, "The target is the very first element."),
    _q("Linear Search", "On average, a SUCCESSFUL linear search in n elements makes about how many comparisons?",
       ["(n + 1) / 2", "n", "log n", "1"], 0, "On average the target sits in the middle."),
    _q("Binary Search", "What must be true about the data before binary search?",
       ["It must be sorted", "It must have no duplicates", "It must be a linked list", "It must have even length"], 0,
       "Throwing away half is only valid if the order is known.", True),
    _q("Binary Search", "Search 23 in [2, 5, 8, 12, 16, 23, 38, 56, 72, 91] with binary search (mid = (low+high)//2). How many comparisons?",
       ["3", "1", "6", "10"], 0,
       "mid=4 (16) -> go right; mid=7 (56) -> go left; mid=5 (23) found. 3 comparisons.", True),
    _q("Binary Search", "Why is binary search NOT efficient on a linked list?",
       ["Reaching the middle node costs O(n)", "Linked lists cannot be sorted", "Nodes have no values", "It needs a stack"], 0,
       "Each halving step needs a walk to the middle, so the total is O(n), no better than linear search."),
    # --------------------------------------------------------------- Sorting
    _q("Bubble Sort", "Array [5, 1, 4, 2, 8]. What does it look like after the FIRST pass of bubble sort?",
       ["[1, 4, 2, 5, 8]", "[1, 2, 4, 5, 8]", "[1, 5, 4, 2, 8]", "[5, 1, 4, 2, 8]"], 0,
       "5 is swapped with 1, 4 and 2, then compared with 8 (no swap). Only the biggest value so far is placed.", True),
    _q("Bubble Sort", "What is the best-case time of bubble sort WITH the 'no swap happened' check?",
       ["O(n)", "O(n²)", "O(1)", "O(n log n)"], 0, "One pass without swaps proves the array is sorted.", True),
    _q("Bubble Sort", "The number of swaps bubble sort makes equals the number of:",
       ["Inversions in the input", "Passes", "Elements", "Comparisons"], 0,
       "Each swap fixes exactly one out-of-order pair. [3, 2, 1] has 3 inversions and needs 3 swaps."),
    _q("Selection Sort", "Array [64, 25, 12, 22, 11]. After the first pass of selection sort it is:",
       ["[11, 25, 12, 22, 64]", "[11, 12, 22, 25, 64]", "[25, 12, 22, 11, 64]", "[12, 25, 64, 22, 11]"], 0,
       "The smallest value (11) is swapped with the first element (64)."),
    _q("Selection Sort", "Selection sort makes at most how many SWAPS?",
       ["n - 1", "n²", "n log n", "n(n - 1)/2"], 0,
       "One swap per pass. (The number of COMPARISONS is always n(n-1)/2.)", True),
    _q("Insertion Sort", "When is insertion sort fastest?",
       ["When the array is already (nearly) sorted: O(n)", "When it is reversed", "When all values are different", "Never"], 0,
       "Each new element is already in place after one comparison."),
    _q("Insertion Sort", "[7, 3, 9, 1]. After the third element has been inserted into the sorted part the array is:",
       ["[3, 7, 9, 1]", "[1, 3, 7, 9]", "[3, 7, 1, 9]", "[7, 3, 9, 1]"], 0,
       "The first three elements 7, 3, 9 are sorted among themselves; 1 has not been looked at yet."),
    _q("Merge Sort", "What is the time complexity of merge sort in the worst case?",
       ["O(n log n)", "O(n²)", "O(n)", "O(log n)"], 0, "log n levels of splitting, n work per level."),
    _q("Merge Sort", "What is the extra space needed by merge sort?",
       ["O(n)", "O(1)", "O(log n)", "O(n²)"], 0, "The merge step needs a temporary copy of the elements.", True),
    _q("Merge Sort", "Merge sort divides an array of 8 elements. How many levels of splitting are there until single elements remain?",
       ["3", "8", "4", "2"], 0, "8 -> 4 -> 2 -> 1: log₂ 8 = 3 splits."),
    _q("Quick Sort", "When does quick sort take O(n²) time?",
       ["When the pivot is always the smallest or biggest value (e.g. sorted input, last-element pivot)", "When the data is random", "When there are duplicates only", "Never"], 0,
       "The partitions are then of size n-1 and 0, so there are n levels of recursion.", True),
    _q("Quick Sort", "Partition [10, 80, 30, 90, 40, 50, 70] with the LAST element (70) as pivot. At which index does the pivot end up?",
       ["4", "6", "3", "5"], 0,
       "Only 10, 30, 40 and 50 are smaller than 70, so the pivot goes right after those four values: index 4. (Result: [10, 30, 40, 50, 70, 90, 80].)"),
    _q("Quick Sort", "Is quick sort stable?",
       ["No", "Yes", "Only with a random pivot", "Only for integers"], 0, "Long-distance swaps can reorder equal values."),
    _q("Heap Sort", "Which statement about heap sort is true?",
       ["O(n log n) in every case and in place", "It is stable", "It needs O(n) extra space", "It is O(n²) in the worst case"], 0,
       "That combination is its main selling point."),
    _q("Shell Sort", "What does shell sort improve over insertion sort?",
       ["It compares and moves elements that are far apart (a gap)", "It uses a heap", "It divides the array in halves", "It counts values"], 0,
       "Elements travel long distances quickly, so the final gap-1 pass has little work left."),
    _q("Counting Sort", "When is counting sort a bad choice?",
       ["When the range of values is huge compared with n", "When values are small integers", "When there are duplicates", "When the data is sorted"], 0,
       "Its time and memory are O(n + k), so a huge k hurts."),
    _q("Radix Sort", "LSD radix sort processes the digits starting with the:",
       ["Least significant digit", "Most significant digit", "Middle digit", "Largest digit"], 0,
       "Ones first, then tens, then hundreds. Each pass must be stable."),
    _q("Choosing a Sort", "Which sorting algorithm is NOT comparison-based?",
       ["Counting sort", "Merge sort", "Quick sort", "Heap sort"], 0, "Counting sort counts values instead of comparing them."),
    _q("Choosing a Sort", "Which of these sorting algorithms is NOT stable?",
       ["Selection sort", "Bubble sort", "Insertion sort", "Merge sort"], 0,
       "[5a, 5b, 2]: selection swaps 5a with 2 and 5a lands behind 5b.", True),
    _q("Choosing a Sort", "Which sort is best for a small or nearly sorted array?",
       ["Insertion sort", "Heap sort", "Selection sort", "Counting sort"], 0, "It runs in O(n) on nearly sorted data and has tiny overhead."),
    _q("Choosing a Sort", "What is the best possible worst-case time of ANY comparison-based sort?",
       ["O(n log n)", "O(n)", "O(log n)", "O(n²)"], 0,
       "There are n! possible orders; each comparison gives one bit, so at least log₂(n!) ≈ n log n comparisons are needed.", True),
]
