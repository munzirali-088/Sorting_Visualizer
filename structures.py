"""
structures.py - Stack, Queue, Binary Search Tree and Graph (written from scratch)
"""

from collections import deque


# ================================================================= STACK
class Stack:
    """LIFO: the Last element pushed is the First one popped."""

    def __init__(self, capacity=8):
        self.items = []
        self.capacity = capacity

    def __len__(self):
        return len(self.items)

    def is_empty(self):
        return len(self.items) == 0

    def is_full(self):
        return len(self.items) >= self.capacity

    def push(self, value):
        """Put a value on TOP.  O(1)"""
        if self.is_full():
            raise OverflowError("Stack Overflow")
        self.items.append(value)

    def pop(self):
        """Remove and return the TOP value.  O(1)"""
        if self.is_empty():
            raise IndexError("Stack Underflow")
        return self.items.pop()

    def peek(self):
        """Look at the TOP value without removing it.  O(1)"""
        if self.is_empty():
            raise IndexError("Stack is empty")
        return self.items[-1]


# ================================================================= QUEUE
class Queue:
    """FIFO: the First element in is the First one out."""

    def __init__(self, capacity=10):
        self.items = deque()
        self.capacity = capacity

    def __len__(self):
        return len(self.items)

    def is_empty(self):
        return len(self.items) == 0

    def is_full(self):
        return len(self.items) >= self.capacity

    def enqueue(self, value):
        """Add a value at the REAR.  O(1)"""
        if self.is_full():
            raise OverflowError("Queue is full")
        self.items.append(value)

    def dequeue(self):
        """Remove and return the FRONT value.  O(1)"""
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self.items.popleft()

    def front(self):
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self.items[0]


# ================================================================== TREE
class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BST:
    """Binary Search Tree: smaller values go LEFT, bigger values go RIGHT."""

    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, value):
        """Insert a value. Returns (path, inserted); duplicates are ignored."""
        path = []
        if self.root is None:
            self.root = TreeNode(value)
            self.size = 1
            return path, True
        node = self.root
        while True:
            path.append(node.value)
            if value == node.value:
                return path, False
            if value < node.value:
                if node.left is None:
                    node.left = TreeNode(value)
                    self.size += 1
                    return path, True
                node = node.left
            else:
                if node.right is None:
                    node.right = TreeNode(value)
                    self.size += 1
                    return path, True
                node = node.right

    def search(self, value):
        """Returns (path, found): the values visited on the way down."""
        path, node = [], self.root
        while node is not None:
            path.append(node.value)
            if value == node.value:
                return path, True
            node = node.left if value < node.value else node.right
        return path, False

    def delete(self, value):
        """Returns (path, deleted, explanation)."""
        path = []
        self.root, deleted, case = self._delete(self.root, value, path)
        if deleted:
            self.size -= 1
        return path, deleted, case

    def _delete(self, node, value, path):
        if node is None:
            return None, False, ""
        path.append(node.value)
        if value < node.value:
            node.left, deleted, case = self._delete(node.left, value, path)
            return node, deleted, case
        if value > node.value:
            node.right, deleted, case = self._delete(node.right, value, path)
            return node, deleted, case
        if node.left is None and node.right is None:
            return None, True, "leaf node: simply remove it"
        if node.left is None:
            return node.right, True, "one child: replace the node by its right child"
        if node.right is None:
            return node.left, True, "one child: replace the node by its left child"
        successor = node.right                    # two children:
        while successor.left is not None:         # smallest value of the right side
            successor = successor.left
        node.value = successor.value
        node.right, _, _ = self._delete(node.right, successor.value, path)
        return node, True, (f"two children: copy the in-order successor "
                            f"{successor.value} here, then delete that node")

    def inorder(self):        # Left, Node, Right  -> sorted order
        out = []
        def walk(n):
            if n:
                walk(n.left); out.append(n.value); walk(n.right)
        walk(self.root)
        return out

    def preorder(self):       # Node, Left, Right
        out = []
        def walk(n):
            if n:
                out.append(n.value); walk(n.left); walk(n.right)
        walk(self.root)
        return out

    def postorder(self):      # Left, Right, Node
        out = []
        def walk(n):
            if n:
                walk(n.left); walk(n.right); out.append(n.value)
        walk(self.root)
        return out

    def level_order(self):    # level by level using a queue (BFS)
        out, queue = [], deque([self.root] if self.root else [])
        while queue:
            n = queue.popleft()
            out.append(n.value)
            if n.left:
                queue.append(n.left)
            if n.right:
                queue.append(n.right)
        return out


# ================================================================ GRAPH
class Graph:
    """Undirected graph stored as an adjacency list."""

    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v):
        self.adj.setdefault(u, set()).add(v)
        self.adj.setdefault(v, set()).add(u)

    def vertices(self):
        return sorted(self.adj)

    def edges(self):
        return sorted({tuple(sorted((u, v))) for u in self.adj for v in self.adj[u]})

    def bfs(self, start):
        """Breadth-First Search (uses a QUEUE). Yields (kind, vertex, queue, order)."""
        visited, queue, order = {start}, deque([start]), []
        yield ("discover", start, list(queue), list(order))
        while queue:
            v = queue.popleft()
            order.append(v)
            yield ("visit", v, list(queue), list(order))
            for w in sorted(self.adj[v]):
                if w not in visited:
                    visited.add(w)
                    queue.append(w)
                    yield ("discover", w, list(queue), list(order))

    def dfs(self, start):
        """Depth-First Search (uses a STACK). Yields (kind, vertex, stack, order)."""
        visited, stack, order = set(), [start], []
        while stack:
            v = stack.pop()
            if v in visited:
                continue
            visited.add(v)
            order.append(v)
            yield ("visit", v, list(stack), list(order))
            for w in sorted(self.adj[v], reverse=True):
                if w not in visited:
                    stack.append(w)
                    yield ("discover", w, list(stack), list(order))


# ============================================================ HASH TABLE
DELETED = "X"          # tombstone left behind when a key is deleted (linear probing)


class HashTable:
    """Keys are placed in bucket  key % size.  When two keys want the same bucket
    (a COLLISION) there are two ways to solve it:
        Chaining        - every bucket holds a small list of keys
        Linear Probing  - try the next slot, then the next ... until a free one"""

    def __init__(self, size=10, mode="Chaining"):
        self.size = size
        self.mode = mode
        self.buckets = [[] for _ in range(size)]      # used by Chaining
        self.slots = [None] * size                    # used by Linear Probing
        self.count = 0

    def hash(self, key):
        return key % self.size

    def load_factor(self):
        return self.count / self.size

    def keys(self):
        if self.mode == "Chaining":
            return [k for bucket in self.buckets for k in bucket]
        return [k for k in self.slots if k is not None and k != DELETED]

    def search(self, key):
        """Returns (probes, found); probes = the bucket numbers that were looked at."""
        h = self.hash(key)
        if self.mode == "Chaining":
            return [h], key in self.buckets[h]
        probes = []
        for i in range(self.size):
            index = (h + i) % self.size
            probes.append(index)
            if self.slots[index] is None:          # an empty slot ends the search
                return probes, False
            if self.slots[index] == key:
                return probes, True
        return probes, False

    def insert(self, key):
        """Returns (probes, inserted). inserted is False for duplicates or a full table."""
        h = self.hash(key)
        if self.search(key)[1]:
            return [h], False
        if self.mode == "Chaining":
            self.buckets[h].append(key)
            self.count += 1
            return [h], True
        probes = []
        for i in range(self.size):
            index = (h + i) % self.size
            probes.append(index)
            if self.slots[index] is None or self.slots[index] == DELETED:
                self.slots[index] = key
                self.count += 1
                return probes, True
        return probes, False

    def delete(self, key):
        """Returns (probes, deleted)."""
        probes, found = self.search(key)
        if not found:
            return probes, False
        if self.mode == "Chaining":
            self.buckets[probes[0]].remove(key)
        else:
            self.slots[probes[-1]] = DELETED      # a tombstone keeps later probes working
        self.count -= 1
        return probes, True

    def clear(self):
        self.buckets = [[] for _ in range(self.size)]
        self.slots = [None] * self.size
        self.count = 0


# ======================================================= PRIORITY QUEUE
class PriorityQueue:
    """Min-priority queue stored as a binary heap in a list: the SMALLEST
    value always sits at index 0 and is served first.
    parent of i = (i - 1) // 2     children of i = 2i + 1 and 2i + 2"""

    def __init__(self, capacity=15):
        self.heap = []
        self.capacity = capacity

    def __len__(self):
        return len(self.heap)

    def is_full(self):
        return len(self.heap) >= self.capacity

    def insert(self, value):
        """Add at the end, then bubble UP.  O(log n)"""
        self.heap.append(value)
        i = len(self.heap) - 1
        while i > 0 and self.heap[i] < self.heap[(i - 1) // 2]:
            parent = (i - 1) // 2
            self.heap[i], self.heap[parent] = self.heap[parent], self.heap[i]
            i = parent

    def peek(self):
        if not self.heap:
            raise IndexError("Priority queue is empty")
        return self.heap[0]

    def extract_min(self):
        """Remove the smallest: move the last element to the root, then sink DOWN.  O(log n)"""
        if not self.heap:
            raise IndexError("Priority queue is empty")
        smallest = self.heap[0]
        last = self.heap.pop()
        if self.heap:
            self.heap[0] = last
            i, n = 0, len(self.heap)
            while True:
                small, left, right = i, 2 * i + 1, 2 * i + 2
                if left < n and self.heap[left] < self.heap[small]:
                    small = left
                if right < n and self.heap[right] < self.heap[small]:
                    small = right
                if small == i:
                    break
                self.heap[i], self.heap[small] = self.heap[small], self.heap[i]
                i = small
        return smallest


# ================================================================ DEQUE
class Deque:
    """Double-ended queue: add or remove at the FRONT and at the BACK."""

    double_ended = True

    def __init__(self, capacity=10):
        self.items = deque()
        self.capacity = capacity

    def __len__(self):
        return len(self.items)

    def is_empty(self):
        return len(self.items) == 0

    def is_full(self):
        return len(self.items) >= self.capacity

    def push_front(self, value):
        if self.is_full():
            raise OverflowError("Deque is full")
        self.items.appendleft(value)

    def push_back(self, value):
        if self.is_full():
            raise OverflowError("Deque is full")
        self.items.append(value)

    def pop_front(self):
        if self.is_empty():
            raise IndexError("Deque is empty")
        return self.items.popleft()

    def pop_back(self):
        if self.is_empty():
            raise IndexError("Deque is empty")
        return self.items.pop()


# ============================================================= AVL TREE
class AVLNode(TreeNode):
    def __init__(self, value):
        super().__init__(value)
        self.height = 1


class AVL(BST):
    """A BST that keeps itself BALANCED. The balance factor of a node is
    height(left) - height(right); it must always be -1, 0 or +1.
    If it becomes +2 or -2 the tree is repaired with a ROTATION:
        LL case -> right rotation          RR case -> left rotation
        LR case -> left then right         RL case -> right then left"""

    is_avl = True

    def __init__(self):
        super().__init__()
        self.rotations = []        # names of the rotations done (for the explanation)

    @staticmethod
    def _h(node):
        return node.height if node else 0

    def balance(self, node):
        return self._h(node.left) - self._h(node.right) if node else 0

    def _update(self, node):
        node.height = 1 + max(self._h(node.left), self._h(node.right))

    def _rotate_right(self, y):
        x = y.left
        y.left, x.right = x.right, y
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        x.right, y.left = y.left, x
        self._update(x)
        self._update(y)
        return y

    def _rebalance(self, node):
        self._update(node)
        bf = self.balance(node)
        if bf > 1:
            if self.balance(node.left) < 0:                       # LR case
                node.left = self._rotate_left(node.left)
                self.rotations.append(f"LR case at {node.value}: left rotation, then right rotation")
            else:                                                  # LL case
                self.rotations.append(f"LL case at {node.value}: right rotation")
            return self._rotate_right(node)
        if bf < -1:
            if self.balance(node.right) > 0:                      # RL case
                node.right = self._rotate_right(node.right)
                self.rotations.append(f"RL case at {node.value}: right rotation, then left rotation")
            else:                                                  # RR case
                self.rotations.append(f"RR case at {node.value}: left rotation")
            return self._rotate_left(node)
        return node

    def _insert(self, node, value, rebalance):
        if node is None:
            return AVLNode(value)
        if value < node.value:
            node.left = self._insert(node.left, value, rebalance)
        else:
            node.right = self._insert(node.right, value, rebalance)
        self._update(node)
        return self._rebalance(node) if rebalance else node

    def insert(self, value, rebalance=True):
        """Returns (path, inserted). rebalance=False leaves the tree unbalanced
        (only used so the animation can SHOW the problem before the repair)."""
        path, found = self.search(value)
        if found:
            return path, False
        self.root = self._insert(self.root, value, rebalance)
        self.size += 1
        return path, True

    def _delete(self, node, value, path, rebalance=True):
        if node is None:
            return None, False, ""
        path.append(node.value)
        case = ""
        if value < node.value:
            node.left, deleted, case = self._delete(node.left, value, path, rebalance)
        elif value > node.value:
            node.right, deleted, case = self._delete(node.right, value, path, rebalance)
        else:
            deleted = True
            if node.left is None or node.right is None:
                case = "leaf node: simply remove it" if node.left is node.right else \
                       "one child: replace the node by its child"
                return node.left or node.right, deleted, case
            successor = node.right
            while successor.left is not None:
                successor = successor.left
            node.value = successor.value
            node.right, _, _ = self._delete(node.right, successor.value, path, rebalance)
            case = f"two children: copy the in-order successor {successor.value} here, then delete that node"
        self._update(node)
        return (self._rebalance(node) if rebalance else node), deleted, case

    def delete(self, value, rebalance=True):
        path = []
        self.root, deleted, case = self._delete(self.root, value, path, rebalance)
        if deleted:
            self.size -= 1
        return path, deleted, case

    # ---- used by the animation: show the unbalanced tree first, repair it afterwards
    def rebalance_all(self):
        self.root = self._fix(self.root)

    def _fix(self, node):
        if node is None:
            return None
        node.left = self._fix(node.left)
        node.right = self._fix(node.right)
        return self._rebalance(node)

    def first_unbalanced(self):
        """Value of the lowest node whose balance factor is outside -1..+1, or None."""
        def walk(node):
            if node is None:
                return None
            found = walk(node.left) or walk(node.right)
            if found is not None:
                return found
            return node.value if abs(self.balance(node)) > 1 else None
        return walk(self.root)

    def find_node(self, value):
        node = self.root
        while node is not None and node.value != value:
            node = node.left if value < node.value else node.right
        return node
