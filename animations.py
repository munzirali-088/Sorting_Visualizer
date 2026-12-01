"""
animations.py - step-by-step versions of the data-structure operations.

Every operation is a generator that changes the real data structure and
`yield`s a frame after each small step:

    ("ds", text, highlights, kind)

text        sentence shown in the history and under the picture
highlights  dictionary the drawing code understands (which cell/node to colour ...)
kind        "compare" | "write" | "info"   (used for the counters)
"""

from linkedlist import DNode, Node
from theme import DONE, RED, YELLOW

MAX_ARRAY = 20
MAX_LINKED = 12
MAX_TREE = 15
MAX_VERTICES = 12


def ev(text, kind="info", **highlights):
    return ("ds", text, highlights, kind)


# ================================================================= ARRAY
def array_append(arr, v):
    if len(arr) >= MAX_ARRAY:
        yield ev(f"Array is full (this demo allows {MAX_ARRAY} elements)")
        return
    arr.append(v)
    yield ev(f"append({v}): written at index {len(arr) - 1}, nothing to shift  ->  O(1)",
             "write", cells={len(arr) - 1: DONE})


def array_insert(arr, v, idx):
    if len(arr) >= MAX_ARRAY:
        yield ev(f"Array is full (this demo allows {MAX_ARRAY} elements)")
        return
    if idx < 0 or idx > len(arr):
        yield ev(f"Index {idx} is out of range (valid: 0 to {len(arr)})")
        return
    arr.append(None)
    yield ev(f"insert({v}, {idx}): make room by adding an empty slot at the end",
             "write", cells={len(arr) - 1: YELLOW})
    for k in range(len(arr) - 1, idx, -1):
        arr[k] = arr[k - 1]
        yield ev(f"shift a[{k - 1}]={arr[k]} one step to the right (into a[{k}])",
                 "write", cells={k - 1: YELLOW, k: RED})
    arr[idx] = v
    yield ev(f"place {v} at index {idx}  ->  O(n) because elements had to be shifted",
             "write", cells={idx: DONE})


def array_delete(arr, idx):
    if idx < 0 or idx >= len(arr):
        yield ev(f"Index {idx} is out of range (valid: 0 to {len(arr) - 1})")
        return
    v = arr[idx]
    yield ev(f"delete index {idx} (value {v})", "compare", cells={idx: RED})
    for k in range(idx, len(arr) - 1):
        arr[k] = arr[k + 1]
        yield ev(f"shift a[{k + 1}]={arr[k]} one step to the left (into a[{k}])",
                 "write", cells={k: YELLOW, k + 1: RED})
    arr.pop()
    yield ev(f"last slot removed, the array now has {len(arr)} elements  ->  O(n)", "write")


def array_update(arr, v, idx):
    if idx < 0 or idx >= len(arr):
        yield ev(f"Index {idx} is out of range (valid: 0 to {len(arr) - 1})")
        return
    old = arr[idx]
    arr[idx] = v
    yield ev(f"a[{idx}] changed from {old} to {v}  ->  O(1)", "write", cells={idx: DONE})


def array_access(arr, idx):
    if idx < 0 or idx >= len(arr):
        yield ev(f"Index {idx} is out of range (valid: 0 to {len(arr) - 1})")
        return
    yield ev(f"a[{idx}] = {arr[idx]}  (direct access through the index  ->  O(1))",
             "compare", cells={idx: DONE})


def array_clear(arr):
    arr.clear()
    yield ev("array cleared", "write")


# ============================================================ LINKED LIST
def _chain(ll):
    """The nodes in order (works for singly, doubly and circular lists)."""
    out, node = [], ll.head
    for _ in range(ll.size):
        if node is None:
            break
        out.append(node)
        node = node.next
    return out


def _labels(**named):
    """named = {'prev': node, 'curr': node, 'next': node}; same node -> 'prev/curr'."""
    result = {}
    for name, node in named.items():
        if node is not None:
            result[node] = f"{result[node]}/{name}" if node in result else name
    return result


def ll_insert_head(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    new = Node(v)
    order = [new] + _chain(ll)
    yield ev(f"insert_head({v}): create a new node", "write",
             order=order, raised={new}, cells={new: DONE}, labels={new: "new"})
    new.next = ll.head
    yield ev("new.next = head   (the new node points to the old first node)", "write",
             order=order, raised={new}, cells={new: YELLOW}, labels={new: "new"})
    ll.head = new
    ll.size += 1
    yield ev("head = new   (HEAD now points to the new node)  ->  O(1)", "write",
             order=order, cells={new: DONE})


def ll_insert_tail(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    if ll.head is None:
        yield from ll_insert_head(ll, v)
        return
    order = _chain(ll)
    for node in order:
        yield ev(f"walk to the end: visiting node {node.data}", "compare",
                 order=order, cells={node: YELLOW})
    tail = order[-1]
    new = Node(v)
    order2 = order + [new]
    yield ev(f"create a new node {v}", "write", order=order2, raised={new},
             cells={new: DONE}, labels={new: "new"})
    tail.next = new
    ll.size += 1
    yield ev(f"tail.next = new   (the last node now points to {v})  ->  O(n), we had to walk",
             "write", order=order2, cells={new: DONE, tail: YELLOW})


def ll_insert_at(ll, v, pos):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    if pos < 0 or pos > ll.size:
        yield ev(f"Position {pos} is out of range (valid: 0 to {ll.size})")
        return
    if pos == 0:
        yield from ll_insert_head(ll, v)
        return
    order = _chain(ll)
    for k in range(pos):
        yield ev(f"walk to position {pos - 1}: visiting node {order[k].data}", "compare",
                 order=order, cells={order[k]: YELLOW})
    prev = order[pos - 1]
    new = Node(v)
    order2 = order[:pos] + [new] + order[pos:]
    yield ev(f"create a new node {v}", "write", order=order2, raised={new},
             cells={new: DONE, prev: YELLOW}, labels={**_labels(prev=prev), new: "new"})
    new.next = prev.next
    yield ev("new.next = prev.next   (new node points to the node that follows)", "write",
             order=order2, raised={new}, cells={new: YELLOW, prev: YELLOW},
             labels={**_labels(prev=prev), new: "new"})
    prev.next = new
    ll.size += 1
    yield ev("prev.next = new   (the previous node now points to the new node)  ->  O(n)",
             "write", order=order2, cells={new: DONE})


def ll_delete(ll, v):
    if ll.head is None:
        yield ev("The list is empty: nothing to delete")
        return
    order = _chain(ll)
    for k, node in enumerate(order):
        yield ev(f"delete({v}): is {node.data} equal to {v}?", "compare",
                 order=order, cells={node: YELLOW})
        if node.data != v:
            continue
        if k == 0:
            yield ev("found at the head: head = head.next", "write",
                     order=order, cells={node: RED})
            ll.head = node.next
            ll.size -= 1
            yield ev("HEAD moved to the second node; the old first node is unlinked",
                     "write", order=order, raised={node}, cells={node: RED})
            yield ev("old first node removed  ->  O(1)", "write", order=order[1:])
        else:
            prev = order[k - 1]
            yield ev("found it: prev.next = current.next   (bypass the node)", "write",
                     order=order, cells={node: RED, prev: YELLOW}, labels=_labels(prev=prev, curr=node))
            prev.next = node.next
            ll.size -= 1
            yield ev("the arrow now jumps over the node; it is unlinked", "write",
                     order=order, raised={node}, cells={node: RED})
            yield ev("node removed  ->  O(n)", "write", order=order[:k] + order[k + 1:])
        return
    yield ev(f"{v} was not found: we reached NULL", "info", order=order)


def ll_search(ll, v):
    order = _chain(ll)
    for k, node in enumerate(order):
        yield ev(f"search({v}): is {node.data} equal to {v}?", "compare",
                 order=order, cells={node: YELLOW})
        if node.data == v:
            yield ev(f"found {v} at position {k}", "info", order=order, cells={node: DONE})
            return
    yield ev(f"{v} not found: we reached NULL after {len(order)} comparisons", "info", order=order)


def ll_reverse(ll):
    order = _chain(ll)
    if len(order) < 2:
        yield ev("Need at least 2 nodes to reverse")
        return
    prev, cur = None, ll.head
    yield ev("reverse(): previous = None, current = head", "info", order=order,
             cells={cur: YELLOW}, labels=_labels(curr=cur))
    while cur is not None:
        nxt = cur.next
        yield ev(f"following = current.next   (remember node {nxt.data if nxt else 'None'})",
                 "write", order=order, cells={cur: YELLOW},
                 labels=_labels(prev=prev, curr=cur, next=nxt))
        cur.next = prev
        yield ev(f"current.next = previous   (the arrow of {cur.data} now points backwards)",
                 "write", order=order, cells={cur: RED},
                 labels=_labels(prev=prev, curr=cur, next=nxt))
        prev, cur = cur, nxt
        yield ev("previous = current, current = following   (move one step forward)",
                 "write", order=order, cells={prev: YELLOW},
                 labels=_labels(prev=prev, curr=cur))
    ll.head = prev
    yield ev("head = previous   -> the list is reversed  ->  O(n)", "write",
             order=list(reversed(order)), cells={prev: DONE})


def ll_clear(ll):
    ll.head = None
    ll.size = 0
    yield ev("list cleared (HEAD = NULL)", "write")


# ================================================================= STACK
def stack_push(st, v):
    yield ev(f"push({v}): is the stack full?  size = {len(st)} / {st.capacity}",
             "compare", incoming=v)
    if st.is_full():
        yield ev("Stack Overflow! There is no space left.", "info", error=True)
        return
    st.push(v)
    yield ev(f"{v} placed on the TOP of the stack  ->  O(1)", "write",
             cells={len(st) - 1: DONE})


def stack_pop(st):
    if st.is_empty():
        yield ev("pop(): Stack Underflow! The stack is empty.", "info", error=True)
        return
    top = st.peek()
    yield ev(f"pop(): the TOP element is {top}", "compare", cells={len(st) - 1: RED})
    st.pop()
    yield ev(f"{top} removed (Last In, First Out); TOP now points one block lower  ->  O(1)",
             "write", outgoing=top)


def stack_peek(st):
    if st.is_empty():
        yield ev("peek(): the stack is empty", "info", error=True)
        return
    yield ev(f"peek(): TOP element is {st.peek()} (it is NOT removed)  ->  O(1)",
             "compare", cells={len(st) - 1: DONE})


def stack_clear(st):
    st.items.clear()
    yield ev("stack cleared", "write")


# ================================================================= QUEUE
def queue_enqueue(q, v):
    yield ev(f"enqueue({v}): is the queue full?  size = {len(q)} / {q.capacity}",
             "compare", incoming=v)
    if q.is_full():
        yield ev("Queue is full! Cannot enqueue.", "info", error=True)
        return
    q.enqueue(v)
    yield ev(f"{v} joined at the REAR of the queue  ->  O(1)", "write",
             cells={len(q) - 1: DONE})


def queue_dequeue(q):
    if q.is_empty():
        yield ev("dequeue(): the queue is empty!", "info", error=True)
        return
    front = q.front()
    yield ev(f"dequeue(): the FRONT element is {front}", "compare", cells={0: RED})
    q.dequeue()
    yield ev(f"{front} left from the FRONT (First In, First Out)  ->  O(1)", "write",
             outgoing=front)


def queue_front(q):
    if q.is_empty():
        yield ev("front(): the queue is empty", "info", error=True)
        return
    yield ev(f"front(): the FRONT element is {q.front()} (not removed)  ->  O(1)",
             "compare", cells={0: DONE})


def queue_clear(q):
    q.items.clear()
    yield ev("queue cleared", "write")


# ================================================================== TREE
def _arrow(v, p):
    if v == p:
        return f"{v} == {p}: found"
    return f"{v} {'<' if v < p else '>'} {p}: go {'left' if v < p else 'right'}"


def bst_insert(t, v):
    if t.size >= MAX_TREE:
        yield ev(f"Tree is full (this demo allows {MAX_TREE} nodes)")
        return
    path, found = t.search(v)
    for k, p in enumerate(path):
        yield ev(f"insert({v}): compare with {p}  ->  {_arrow(v, p)}", "compare",
                 nodes={q: YELLOW for q in path[:k + 1]})
    if found:
        yield ev(f"{v} already exists: duplicates are ignored", "info", nodes={v: YELLOW})
        return
    t.insert(v)
    yield ev(f"empty spot found: new node {v} created", "write", nodes={v: DONE})


def bst_search(t, v):
    path, found = t.search(v)
    for k, p in enumerate(path):
        yield ev(f"search({v}): compare with {p}  ->  {_arrow(v, p)}", "compare",
                 nodes={q: YELLOW for q in path[:k + 1]})
    if found:
        yield ev(f"{v} found after {len(path)} comparisons", "info", nodes={v: DONE})
    else:
        yield ev(f"{v} not found: we fell off the tree after {len(path)} comparisons", "info",
                 nodes={q: YELLOW for q in path})


def bst_delete(t, v):
    path, found = t.search(v)
    for k, p in enumerate(path):
        yield ev(f"delete({v}): compare with {p}  ->  {_arrow(v, p)}", "compare",
                 nodes={q: YELLOW for q in path[:k + 1]})
    if not found:
        yield ev(f"{v} is not in the tree: nothing deleted", "info")
        return
    yield ev(f"{v} found: it will be removed", "compare", nodes={v: RED})
    _, _, case = t.delete(v)
    yield ev(f"deleted {v}: {case}", "write")


def _traverse(t, name, order, rule):
    if not order:
        yield ev("The tree is empty")
        return
    yield ev(f"{name} traversal ({rule})", "info", visited=[])
    for k, value in enumerate(order):
        yield ev(f"visit {value}", "write", nodes={**{q: DONE for q in order[:k]}, value: YELLOW},
                 visited=order[:k + 1])
    yield ev(f"{name} result: {order}", "info", nodes={q: DONE for q in order}, visited=order)


def bst_inorder(t):
    yield from _traverse(t, "Inorder", t.inorder(), "Left, Node, Right: gives sorted order")


def bst_preorder(t):
    yield from _traverse(t, "Preorder", t.preorder(), "Node, Left, Right")


def bst_postorder(t):
    yield from _traverse(t, "Postorder", t.postorder(), "Left, Right, Node")


def bst_level(t):
    yield from _traverse(t, "Level-order", t.level_order(), "level by level using a queue")


def bst_clear(t):
    t.root = None
    t.size = 0
    yield ev("tree cleared", "write")


# ================================================================= GRAPH
def graph_add_edge(g, text):
    parts = [p.strip() for p in text.replace(" ", "").split("-") if p.strip()]
    if len(parts) != 2 or parts[0] == parts[1]:
        yield ev("Type an edge like  A-B  in the Value box")
        return
    u, v = parts
    new_vertices = {u, v} - set(g.adj)
    if len(g.adj) + len(new_vertices) > MAX_VERTICES:
        yield ev(f"Too many vertices (this demo allows {MAX_VERTICES})")
        return
    g.add_edge(u, v)
    yield ev(f"edge {u} - {v} added", "write", edge=(u, v), cur=None)


def _graph_walk(g, start, mode):
    if not g.adj:
        yield ev("The graph is empty")
        return
    start = start.strip() or g.vertices()[0]
    if start not in g.adj:
        yield ev(f"Vertex '{start}' does not exist. Vertices: {', '.join(g.vertices())}")
        return
    gen, label = (g.bfs(start), "Queue") if mode == "BFS" else (g.dfs(start), "Stack")
    yield ev(f"{mode} starts at {start} (uses a {label})", "info",
             cur=None, visited=set(), frontier=[], label=label, order=[])
    for kind, v, frontier, order in gen:
        if kind == "visit":
            yield ev(f"visit {v}   ({label}: {frontier})", "write", cur=v, visited=set(order),
                     frontier=frontier, label=label, order=order)
        else:
            yield ev(f"discover {v}: put it in the {label}", "compare", cur=v,
                     visited=set(order), frontier=frontier, label=label, order=order, found=v)
    yield ev(f"{mode} finished. Order: {' -> '.join(order)}", "info",
             cur=None, visited=set(order), frontier=[], label=label, order=order)


def graph_bfs(g, start):
    yield from _graph_walk(g, start, "BFS")


def graph_dfs(g, start):
    yield from _graph_walk(g, start, "DFS")


def graph_clear(g):
    g.adj.clear()
    yield ev("graph cleared", "write")


# ======================================================= DOUBLY LINKED LIST
def dll_insert_head(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    new = DNode(v)
    order = [new] + _chain(ll)
    yield ev(f"insert_head({v}): create a new node", "write", order=order, raised={new},
             cells={new: DONE}, labels={new: "new"})
    new.next = ll.head
    yield ev("new.next = head   (the new node points forward to the old first node)", "write",
             order=order, raised={new}, cells={new: YELLOW}, labels={new: "new"})
    if ll.head is not None:
        ll.head.prev = new
        yield ev("head.prev = new   (the old first node points BACK to the new node)", "write",
                 order=order, raised={new}, cells={new: YELLOW, ll.head: YELLOW}, labels={new: "new"})
    else:
        ll.tail = new
    ll.head = new
    ll.size += 1
    yield ev("head = new   ->  O(1)", "write", order=order, cells={new: DONE})


def dll_insert_tail(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    if ll.tail is None:
        yield from dll_insert_head(ll, v)
        return
    new = DNode(v)
    order = _chain(ll) + [new]
    yield ev(f"insert_tail({v}): create a new node (the TAIL pointer saves us from walking)", "write",
             order=order, raised={new}, cells={new: DONE}, labels={new: "new"})
    new.prev = ll.tail
    yield ev("new.prev = tail   (the new node points back to the old last node)", "write",
             order=order, raised={new}, cells={new: YELLOW, ll.tail: YELLOW}, labels={new: "new"})
    ll.tail.next = new
    yield ev("tail.next = new   (the old last node points forward to the new node)", "write",
             order=order, cells={new: YELLOW, ll.tail: YELLOW})
    ll.tail = new
    ll.size += 1
    yield ev("tail = new   ->  O(1): no walking was needed", "write", order=order, cells={new: DONE})


def dll_insert_at(ll, v, pos):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    if pos < 0 or pos > ll.size:
        yield ev(f"Position {pos} is out of range (valid: 0 to {ll.size})")
        return
    if pos == 0:
        yield from dll_insert_head(ll, v)
        return
    if pos == ll.size:
        yield from dll_insert_tail(ll, v)
        return
    order = _chain(ll)
    for k in range(pos):
        yield ev(f"walk to position {pos - 1}: visiting node {order[k].data}", "compare",
                 order=order, cells={order[k]: YELLOW})
    before, after = order[pos - 1], order[pos]
    new = DNode(v)
    order2 = order[:pos] + [new] + order[pos:]
    yield ev(f"create a new node {v}", "write", order=order2, raised={new},
             cells={new: DONE, before: YELLOW, after: YELLOW}, labels={new: "new"})
    new.prev, new.next = before, after
    yield ev("new.prev = before   and   new.next = after", "write", order=order2, raised={new},
             cells={new: YELLOW}, labels={new: "new"})
    after.prev = new
    yield ev("after.prev = new", "write", order=order2, raised={new}, cells={new: YELLOW, after: YELLOW})
    before.next = new
    ll.size += 1
    yield ev("before.next = new   ->  all 4 pointers updated", "write", order=order2,
             cells={new: DONE})


def dll_delete(ll, v):
    if ll.head is None:
        yield ev("The list is empty: nothing to delete")
        return
    order = _chain(ll)
    for k, node in enumerate(order):
        yield ev(f"delete({v}): is {node.data} equal to {v}?", "compare",
                 order=order, cells={node: YELLOW})
        if node.data != v:
            continue
        if k == 0:
            yield ev("found at the head: head = head.next", "write", order=order, cells={node: RED})
            ll.head = node.next
            if ll.head is not None:
                ll.head.prev = None
            else:
                ll.tail = None
            ll.size -= 1
            yield ev("the new first node's prev is set to NULL", "write", order=order,
                     raised={node}, cells={node: RED})
        elif k == len(order) - 1:
            yield ev("found at the tail: tail = tail.prev", "write", order=order, cells={node: RED})
            ll.tail = node.prev
            ll.tail.next = None
            ll.size -= 1
            yield ev("the new last node's next is set to NULL", "write", order=order,
                     raised={node}, cells={node: RED})
        else:
            before, after = order[k - 1], order[k + 1]
            yield ev("found in the middle: before.next = after", "write", order=order,
                     cells={node: RED, before: YELLOW}, labels=_labels(prev=before, next=after))
            before.next = after
            yield ev("after.prev = before   (both neighbours now skip the node)", "write", order=order,
                     cells={node: RED, after: YELLOW}, labels=_labels(prev=before, next=after))
            after.prev = before
            ll.size -= 1
        yield ev("node removed  ->  O(1) once the node is found (O(n) to find it)", "write",
                 order=order[:k] + order[k + 1:])
        return
    yield ev(f"{v} was not found: we reached NULL", "info", order=order)


def dll_traverse_back(ll):
    order = _chain(ll)
    if not order:
        yield ev("The list is empty")
        return
    yield ev("traverse backwards: start at the TAIL and follow the prev pointers", "info", order=order)
    for node in reversed(order):
        yield ev(f"visit {node.data}", "compare", order=order, cells={node: YELLOW})
    yield ev("reached NULL: the whole list was read backwards (impossible in a singly linked list)",
             "info", order=order)


def dll_clear(ll):
    ll.head = ll.tail = None
    ll.size = 0
    yield ev("list cleared (HEAD = TAIL = NULL)", "write")


# ====================================================== CIRCULAR LINKED LIST
def cll_insert_head(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    new = Node(v)
    if ll.head is None:
        yield ev(f"insert_head({v}): create the first node", "write", order=[new], raised={new},
                 cells={new: DONE}, labels={new: "new"})
        new.next = new
        yield ev("new.next = new   (a single node points to itself)", "write", order=[new],
                 cells={new: YELLOW})
        ll.head = new
        ll.size = 1
        yield ev("head = new", "write", order=[new], cells={new: DONE})
        return
    order0 = _chain(ll)
    order = [new] + order0
    for node in order0:
        yield ev(f"walk to the LAST node (its pointer must change): visiting {node.data}", "compare",
                 order=order0, cells={node: YELLOW})
    last = order0[-1]
    yield ev(f"create a new node {v}", "write", order=order, raised={new}, cells={new: DONE},
             labels={new: "new"})
    new.next = ll.head
    yield ev("new.next = head", "write", order=order, raised={new}, cells={new: YELLOW},
             labels={new: "new"})
    last.next = new
    yield ev("last.next = new   (the circle stays closed)", "write", order=order,
             cells={new: YELLOW, last: YELLOW})
    ll.head = new
    ll.size += 1
    yield ev("head = new   ->  O(n) because we had to walk to the last node", "write", order=order,
             cells={new: DONE})


def cll_insert_tail(ll, v):
    if ll.size >= MAX_LINKED:
        yield ev(f"List is full (this demo allows {MAX_LINKED} nodes)")
        return
    if ll.head is None:
        yield from cll_insert_head(ll, v)
        return
    order0 = _chain(ll)
    for node in order0:
        yield ev(f"walk to the last node: visiting {node.data}", "compare", order=order0,
                 cells={node: YELLOW})
    last, new = order0[-1], Node(v)
    order = order0 + [new]
    yield ev(f"create a new node {v}", "write", order=order, raised={new}, cells={new: DONE},
             labels={new: "new"})
    new.next = ll.head
    yield ev("new.next = head   (the new node points back to the first node)", "write", order=order,
             raised={new}, cells={new: YELLOW}, labels={new: "new"})
    last.next = new
    ll.size += 1
    yield ev("last.next = new   (the circle is closed again)  ->  O(n)", "write", order=order,
             cells={new: DONE, last: YELLOW})


def cll_delete(ll, v):
    if ll.head is None:
        yield ev("The list is empty: nothing to delete")
        return
    order = _chain(ll)
    for k, node in enumerate(order):
        yield ev(f"delete({v}): is {node.data} equal to {v}?", "compare", order=order,
                 cells={node: YELLOW})
        if node.data != v:
            continue
        if len(order) == 1:
            ll.head = None
            ll.size = 0
            yield ev("the only node was removed: HEAD = NULL", "write")
            return
        prev = order[k - 1]                       # for the head this is the LAST node
        yield ev("found it: prev.next = node.next" + ("   (prev is the LAST node, because we delete the head)"
                                                      if k == 0 else ""),
                 "write", order=order, cells={node: RED, prev: YELLOW}, labels=_labels(prev=prev))
        prev.next = node.next
        if k == 0:
            ll.head = node.next
        ll.size -= 1
        yield ev("the circle skips the node now", "write", order=order, raised={node}, cells={node: RED})
        yield ev("node removed  ->  O(n)", "write", order=order[:k] + order[k + 1:])
        return
    yield ev(f"{v} was not found after going once around the circle", "info", order=order)


def cll_traverse(ll):
    order = _chain(ll)
    if not order:
        yield ev("The list is empty")
        return
    yield ev("traverse: start at HEAD and stop when we are back at HEAD", "info", order=order)
    for node in order:
        yield ev(f"visit {node.data}", "compare", order=order, cells={node: YELLOW})
    yield ev("the next pointer leads back to HEAD: one full circle, no NULL anywhere", "info",
             order=order, cells={order[0]: DONE})


def cll_clear(ll):
    ll.head = None
    ll.size = 0
    yield ev("list cleared (HEAD = NULL)", "write")


# ================================================================== DEQUE
def dq_push_front(q, v):
    yield ev(f"push_front({v}): is the deque full?  size = {len(q)} / {q.capacity}", "compare",
             incoming=v, side="front")
    if q.is_full():
        yield ev("Deque is full! Cannot add.", "info", error=True)
        return
    q.push_front(v)
    yield ev(f"{v} added at the FRONT  ->  O(1)", "write", cells={0: DONE})


def dq_push_back(q, v):
    yield ev(f"push_back({v}): is the deque full?  size = {len(q)} / {q.capacity}", "compare",
             incoming=v, side="back")
    if q.is_full():
        yield ev("Deque is full! Cannot add.", "info", error=True)
        return
    q.push_back(v)
    yield ev(f"{v} added at the BACK  ->  O(1)", "write", cells={len(q) - 1: DONE})


def dq_pop_front(q):
    if q.is_empty():
        yield ev("pop_front(): the deque is empty!", "info", error=True)
        return
    front = q.items[0]
    yield ev(f"pop_front(): the FRONT element is {front}", "compare", cells={0: RED})
    q.pop_front()
    yield ev(f"{front} removed from the FRONT  ->  O(1)", "write", outgoing=front, side="front")


def dq_pop_back(q):
    if q.is_empty():
        yield ev("pop_back(): the deque is empty!", "info", error=True)
        return
    back = q.items[-1]
    yield ev(f"pop_back(): the BACK element is {back}", "compare", cells={len(q) - 1: RED})
    q.pop_back()
    yield ev(f"{back} removed from the BACK  ->  O(1)", "write", outgoing=back, side="back")


def dq_peek_front(q):
    if q.is_empty():
        yield ev("The deque is empty", "info", error=True)
        return
    yield ev(f"peek front: {q.items[0]}  (not removed)", "compare", cells={0: DONE})


def dq_peek_back(q):
    if q.is_empty():
        yield ev("The deque is empty", "info", error=True)
        return
    yield ev(f"peek back: {q.items[-1]}  (not removed)", "compare", cells={len(q) - 1: DONE})


def dq_clear(q):
    q.items.clear()
    yield ev("deque cleared", "write")


# ========================================================= PRIORITY QUEUE
def pq_insert(pq, v):
    if pq.is_full():
        yield ev(f"Priority queue is full (this demo allows {pq.capacity} values)")
        return
    pq.heap.append(v)
    i = len(pq.heap) - 1
    yield ev(f"insert({v}): add it at the END of the heap (index {i})", "write", cells={i: DONE})
    while i > 0:
        p = (i - 1) // 2
        yield ev(f"compare {pq.heap[i]} with its parent {pq.heap[p]}: is the child smaller?", "compare",
                 cells={i: YELLOW, p: YELLOW})
        if pq.heap[i] < pq.heap[p]:
            pq.heap[i], pq.heap[p] = pq.heap[p], pq.heap[i]
            yield ev("yes: swap them (the new value bubbles UP)", "write", cells={i: RED, p: RED})
            i = p
        else:
            yield ev("no: parent <= child, the heap rule holds", "info", cells={i: DONE, p: DONE})
            break
    else:
        yield ev("reached the root: nothing above it", "info", cells={0: DONE})
    yield ev(f"inserted {v}; the smallest value is at the root  ->  O(log n)", "info")


def pq_extract(pq):
    if not pq.heap:
        yield ev("extract_min(): the priority queue is empty!", "info", error=True)
        return
    smallest = pq.heap[0]
    yield ev(f"extract_min(): the smallest value is always the ROOT: {smallest}", "compare", cells={0: RED})
    last = pq.heap.pop()
    if not pq.heap:
        yield ev(f"{smallest} removed; the heap is empty now", "write", outgoing=smallest)
        return
    pq.heap[0] = last
    yield ev(f"move the last element ({last}) to the root and remove {smallest}", "write",
             cells={0: YELLOW}, outgoing=smallest)
    i, n = 0, len(pq.heap)
    while True:
        small, left, right = i, 2 * i + 1, 2 * i + 2
        if left < n:
            yield ev(f"compare {pq.heap[small]} with left child {pq.heap[left]}", "compare",
                     cells={small: YELLOW, left: YELLOW})
            if pq.heap[left] < pq.heap[small]:
                small = left
        if right < n:
            yield ev(f"compare {pq.heap[small]} with right child {pq.heap[right]}", "compare",
                     cells={small: YELLOW, right: YELLOW})
            if pq.heap[right] < pq.heap[small]:
                small = right
        if small == i:
            yield ev("the heap rule holds: the value stops sinking", "info", cells={i: DONE})
            break
        pq.heap[i], pq.heap[small] = pq.heap[small], pq.heap[i]
        yield ev("swap with the smaller child (the value sinks DOWN)", "write", cells={i: RED, small: RED})
        i = small
    yield ev(f"extract_min done: removed {smallest}  ->  O(log n)", "info")


def pq_peek(pq):
    if not pq.heap:
        yield ev("The priority queue is empty", "info", error=True)
        return
    yield ev(f"peek(): the highest priority (smallest) value is {pq.heap[0]}  ->  O(1)", "compare",
             cells={0: DONE})


def pq_clear(pq):
    pq.heap.clear()
    yield ev("priority queue cleared", "write")


# ============================================================== HASH TABLE
def ht_insert(t, k):
    h = t.hash(k)
    yield ev(f"insert({k}): hash function  {k} % {t.size} = {h}   ->   bucket {h}", "compare", cells={h: YELLOW})
    if t.mode == "Chaining":
        bucket = t.buckets[h]
        if k in bucket:
            yield ev(f"{k} is already in the table: duplicates are ignored", "info", cells={(h, bucket.index(k)): YELLOW})
            return
        if bucket:
            yield ev(f"COLLISION! bucket {h} already holds {bucket}. Chaining: add {k} to the chain", "compare",
                     cells={h: RED})
            for j in range(len(bucket)):
                yield ev(f"walk the chain: node {bucket[j]}", "compare", cells={h: RED, (h, j): YELLOW})
        bucket.append(k)
        t.count += 1
        yield ev(f"{k} stored at the end of the chain of bucket {h}   (load factor {t.load_factor():.2f})",
                 "write", cells={(h, len(bucket) - 1): DONE})
        return
    if t.search(k)[1]:
        yield ev(f"{k} is already in the table: duplicates are ignored", "info")
        return
    for i in range(t.size):
        index = (h + i) % t.size
        slot = t.slots[index]
        if slot is None or slot == "X":
            t.slots[index] = k
            t.count += 1
            yield ev(f"slot {index} is free: {k} stored there   (load factor {t.load_factor():.2f})", "write",
                     cells={index: DONE}, probes=[(h + j) % t.size for j in range(i + 1)])
            return
        yield ev(f"slot {index} is occupied by {slot}: COLLISION, probe the next slot ({(index + 1) % t.size})",
                 "compare", cells={index: RED}, probes=[(h + j) % t.size for j in range(i + 1)])
    yield ev("The table is full: no free slot exists", "info", error=True)


def ht_search(t, k):
    h = t.hash(k)
    yield ev(f"search({k}): hash function  {k} % {t.size} = {h}", "compare", cells={h: YELLOW})
    if t.mode == "Chaining":
        bucket = t.buckets[h]
        for j, key in enumerate(bucket):
            yield ev(f"compare {key} with {k}", "compare", cells={h: YELLOW, (h, j): YELLOW})
            if key == k:
                yield ev(f"found {k} in bucket {h}, position {j} of the chain", "info", cells={(h, j): DONE})
                return
        yield ev(f"{k} not found: bucket {h} " + ("is empty" if not bucket else "has no such key"), "info",
                 cells={h: RED})
        return
    for i in range(t.size):
        index = (h + i) % t.size
        slot = t.slots[index]
        probes = [(h + j) % t.size for j in range(i + 1)]
        if slot is None:
            yield ev(f"slot {index} is empty: the key cannot be further on, so {k} is NOT in the table",
                     "info", cells={index: RED}, probes=probes)
            return
        yield ev(f"slot {index} holds {slot}: " + ("match!" if slot == k else "not it, probe the next slot"),
                 "compare" if slot != k else "info", cells={index: DONE if slot == k else YELLOW}, probes=probes)
        if slot == k:
            return
    yield ev(f"went all the way around: {k} is not in the table", "info")


def ht_delete(t, k):
    probes, found = t.search(k)
    h = t.hash(k)
    yield ev(f"delete({k}): hash function  {k} % {t.size} = {h}", "compare", cells={h: YELLOW})
    if not found:
        yield ev(f"{k} is not in the table: nothing deleted", "info", cells={h: RED})
        return
    t.delete(k)
    if t.mode == "Chaining":
        yield ev(f"{k} removed from the chain of bucket {h}", "write", cells={h: DONE})
    else:
        yield ev(f"{k} removed. The slot gets a tombstone X (not 'empty') so searches for keys placed "
                 f"after it still work", "write", cells={probes[-1]: RED}, probes=probes)


def ht_set_mode(t, mode):
    keys = t.keys()
    t.mode = mode
    t.clear()
    for key in keys:
        t.insert(key)
    yield ev(f"switched to {mode}: all {len(keys)} keys were re-inserted", "write")


def ht_use_chaining(t):
    yield from ht_set_mode(t, "Chaining")


def ht_use_probing(t):
    yield from ht_set_mode(t, "Linear Probing")


def ht_clear(t):
    t.clear()
    yield ev("hash table cleared", "write")


# ================================================================ AVL TREE
def avl_insert(t, v):
    if t.size >= MAX_TREE:
        yield ev(f"Tree is full (this demo allows {MAX_TREE} nodes)")
        return
    path, found = t.search(v)
    for k, p in enumerate(path):
        yield ev(f"insert({v}): compare with {p}  ->  {_arrow(v, p)}", "compare",
                 nodes={q: YELLOW for q in path[:k + 1]})
    if found:
        yield ev(f"{v} already exists: duplicates are ignored", "info", nodes={v: YELLOW})
        return
    t.insert(v, rebalance=False)
    yield ev(f"{v} inserted as a leaf; heights and balance factors (bf) are updated", "write", nodes={v: DONE})
    yield from _avl_repair(t)


def avl_delete(t, v):
    path, found = t.search(v)
    for k, p in enumerate(path):
        yield ev(f"delete({v}): compare with {p}  ->  {_arrow(v, p)}", "compare",
                 nodes={q: YELLOW for q in path[:k + 1]})
    if not found:
        yield ev(f"{v} is not in the tree: nothing deleted", "info")
        return
    yield ev(f"{v} found: it will be removed", "compare", nodes={v: RED})
    _, _, case = t.delete(v, rebalance=False)
    yield ev(f"deleted {v}: {case}; balance factors updated", "write")
    yield from _avl_repair(t)


def _avl_repair(t):
    bad = t.first_unbalanced()
    if bad is None:
        yield ev("every balance factor is -1, 0 or +1: the tree is still balanced, no rotation needed", "info")
        return
    node = t.find_node(bad)
    yield ev(f"node {bad} has balance factor {t.balance(node):+d}: the tree is UNBALANCED", "compare",
             nodes={bad: RED})
    t.rotations = []
    t.rebalance_all()
    yield ev("ROTATION  ->  " + ";  ".join(t.rotations) + "   The tree is balanced again.", "write",
             nodes={bad: DONE})


def avl_search(t, v):
    yield from bst_search(t, v)


def avl_inorder(t):
    yield from bst_inorder(t)


def avl_preorder(t):
    yield from bst_preorder(t)


def avl_clear(t):
    t.root = None
    t.size = 0
    yield ev("tree cleared", "write")


# ========================================== operation table for the GUI
# item -> [(button text, function, [inputs needed])]
OPS = {
    "Array": [("Append", array_append, ("value",)),
              ("Insert at index", array_insert, ("value", "index")),
              ("Delete at index", array_delete, ("index",)),
              ("Update at index", array_update, ("value", "index")),
              ("Access index", array_access, ("index",)),
              ("Clear", array_clear, ())],
    "Linked List": [("Insert Head", ll_insert_head, ("value",)),
                    ("Insert Tail", ll_insert_tail, ("value",)),
                    ("Insert at pos", ll_insert_at, ("value", "index")),
                    ("Delete value", ll_delete, ("value",)),
                    ("Search value", ll_search, ("value",)),
                    ("Reverse", ll_reverse, ()),
                    ("Clear", ll_clear, ())],
    "Doubly Linked List": [("Insert Head", dll_insert_head, ("value",)),
                           ("Insert Tail", dll_insert_tail, ("value",)),
                           ("Insert at pos", dll_insert_at, ("value", "index")),
                           ("Delete value", dll_delete, ("value",)),
                           ("Search value", ll_search, ("value",)),
                           ("Traverse back", dll_traverse_back, ()),
                           ("Clear", dll_clear, ())],
    "Circular Linked List": [("Insert Head", cll_insert_head, ("value",)),
                             ("Insert Tail", cll_insert_tail, ("value",)),
                             ("Delete value", cll_delete, ("value",)),
                             ("Search value", ll_search, ("value",)),
                             ("Traverse circle", cll_traverse, ()),
                             ("Clear", cll_clear, ())],
    "Stack": [("Push", stack_push, ("value",)),
              ("Pop", stack_pop, ()),
              ("Peek", stack_peek, ()),
              ("Clear", stack_clear, ())],
    "Queue": [("Enqueue", queue_enqueue, ("value",)),
              ("Dequeue", queue_dequeue, ()),
              ("Front", queue_front, ()),
              ("Clear", queue_clear, ())],
    "Deque": [("Push Front", dq_push_front, ("value",)),
              ("Push Back", dq_push_back, ("value",)),
              ("Pop Front", dq_pop_front, ()),
              ("Pop Back", dq_pop_back, ()),
              ("Peek Front", dq_peek_front, ()),
              ("Peek Back", dq_peek_back, ()),
              ("Clear", dq_clear, ())],
    "Priority Queue": [("Insert", pq_insert, ("value",)),
                       ("Extract Min", pq_extract, ()),
                       ("Peek Min", pq_peek, ()),
                       ("Clear", pq_clear, ())],
    "Hash Table": [("Insert key", ht_insert, ("value",)),
                   ("Search key", ht_search, ("value",)),
                   ("Delete key", ht_delete, ("value",)),
                   ("Use Chaining", ht_use_chaining, ()),
                   ("Use Probing", ht_use_probing, ()),
                   ("Clear", ht_clear, ())],
    "Binary Tree (BST)": [("Insert", bst_insert, ("value",)),
                          ("Delete", bst_delete, ("value",)),
                          ("Search", bst_search, ("value",)),
                          ("Inorder", bst_inorder, ()),
                          ("Preorder", bst_preorder, ()),
                          ("Postorder", bst_postorder, ()),
                          ("Level order", bst_level, ()),
                          ("Clear", bst_clear, ())],
    "AVL Tree": [("Insert", avl_insert, ("value",)),
                 ("Delete", avl_delete, ("value",)),
                 ("Search", avl_search, ("value",)),
                 ("Inorder", avl_inorder, ()),
                 ("Preorder", avl_preorder, ()),
                 ("Clear", avl_clear, ())],
    "Graph": [("Add edge", graph_add_edge, ("text",)),
              ("BFS", graph_bfs, ("text",)),
              ("DFS", graph_dfs, ("text",)),
              ("Clear", graph_clear, ())],
}


# ================================================== automatic demos (Start)
def demo_array(a):
    yield from array_append(a, 7)
    yield from array_insert(a, 99, 1)
    yield from array_update(a, 50, 2)
    yield from array_access(a, 1)
    yield from array_delete(a, 0)


def demo_linked(ll):
    yield from ll_insert_head(ll, 5)
    yield from ll_insert_tail(ll, 40)
    yield from ll_insert_at(ll, 25, 2)
    yield from ll_search(ll, 25)
    yield from ll_delete(ll, 40)
    yield from ll_reverse(ll)


def demo_doubly(ll):
    yield from dll_insert_head(ll, 5)
    yield from dll_insert_tail(ll, 50)
    yield from dll_insert_at(ll, 25, 2)
    yield from dll_delete(ll, 25)
    yield from dll_traverse_back(ll)


def demo_circular(ll):
    yield from cll_insert_head(ll, 5)
    yield from cll_insert_tail(ll, 50)
    yield from ll_search(ll, 30)
    yield from cll_delete(ll, 5)
    yield from cll_traverse(ll)


def demo_stack(st):
    for v in (10, 20, 30):
        yield from stack_push(st, v)
    yield from stack_peek(st)
    yield from stack_pop(st)
    yield from stack_pop(st)
    yield from stack_push(st, 40)


def demo_queue(q):
    for v in (5, 15, 25):
        yield from queue_enqueue(q, v)
    yield from queue_dequeue(q)
    yield from queue_enqueue(q, 35)
    yield from queue_front(q)
    yield from queue_dequeue(q)


def demo_deque(q):
    yield from dq_push_back(q, 9)
    yield from dq_push_front(q, 1)
    yield from dq_peek_front(q)
    yield from dq_pop_back(q)
    yield from dq_pop_front(q)


def demo_pq(pq):
    yield from pq_insert(pq, 3)
    yield from pq_insert(pq, 1)
    yield from pq_extract(pq)
    yield from pq_extract(pq)


def demo_hash(t):
    yield from ht_insert(t, 42)
    yield from ht_insert(t, 32)
    yield from ht_search(t, 22)
    yield from ht_delete(t, 12)
    yield from ht_search(t, 22)


def demo_tree(t):
    for v in (45, 25, 65, 15):
        yield from bst_insert(t, v)
    yield from bst_search(t, 25)
    yield from bst_inorder(t)
    yield from bst_level(t)


def demo_avl(t):
    for v in (5, 3, 45, 47):
        yield from avl_insert(t, v)
    yield from avl_delete(t, 47)
    yield from avl_inorder(t)


def demo_graph(g):
    yield from graph_bfs(g, "")
    yield from graph_dfs(g, "")


DEMOS = {"Array": demo_array, "Linked List": demo_linked, "Doubly Linked List": demo_doubly,
         "Circular Linked List": demo_circular, "Stack": demo_stack, "Queue": demo_queue,
         "Deque": demo_deque, "Priority Queue": demo_pq, "Hash Table": demo_hash,
         "Binary Tree (BST)": demo_tree, "AVL Tree": demo_avl, "Graph": demo_graph}
