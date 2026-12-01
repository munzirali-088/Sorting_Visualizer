"""
linkedlist.py
-------------
A singly linked list written from scratch (no Python list inside).

Besides the usual operations (insert, delete, search, reverse) this class
supports  a[i]  and  a[i] = value  so the SAME sorting / searching algorithms
can run on a linked list. Every index access walks node by node from the head,
exactly like a real linked list (access by index costs O(n)).
"""


class Node:
    def __init__(self, data):
        self.data = data   # the value stored in this node
        self.next = None   # pointer to the next node (None = end of the list)


class LinkedList:
    def __init__(self, values=None):
        self.head = None
        self.size = 0
        for v in (values or []):
            self.insert_tail(v)

    # ------------------------------------------------------------ insert
    def insert_head(self, data):
        """Add a node at the front.  O(1)"""
        node = Node(data)
        node.next = self.head
        self.head = node
        self.size += 1

    def insert_tail(self, data):
        """Add a node at the end (walk to the last node).  O(n)"""
        node = Node(data)
        if self.head is None:
            self.head = node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = node
        self.size += 1

    def insert_at(self, position, data):
        """Insert so the new node ends up at the given position.  O(n)"""
        if position < 0 or position > self.size:
            raise IndexError("position out of range")
        if position == 0:
            self.insert_head(data)
            return
        previous = self.head
        for _ in range(position - 1):
            previous = previous.next
        node = Node(data)
        node.next = previous.next
        previous.next = node
        self.size += 1

    # ------------------------------------------------------------ delete
    def delete_value(self, data):
        """Remove the first node holding `data`. Returns True if one was removed."""
        if self.head is None:
            return False
        if self.head.data == data:
            self.head = self.head.next
            self.size -= 1
            return True
        previous, current = self.head, self.head.next
        while current is not None:
            if current.data == data:
                previous.next = current.next
                self.size -= 1
                return True
            previous, current = current, current.next
        return False

    # ------------------------------------------------------------ search
    def find(self, data):
        """Return the position of `data`, or -1.  O(n)"""
        current, position = self.head, 0
        while current is not None:
            if current.data == data:
                return position
            current, position = current.next, position + 1
        return -1

    # ----------------------------------------------------------- reverse
    def reverse(self):
        """Reverse all the pointers.  O(n)"""
        previous, current = None, self.head
        while current is not None:
            following = current.next
            current.next = previous
            previous, current = current, following
        self.head = previous

    # ------------------------------------------- list-like access (index)
    def __len__(self):
        return self.size

    def _node_at(self, index):
        if index < 0 or index >= self.size:
            raise IndexError("linked list index out of range")
        current = self.head
        for _ in range(index):
            current = current.next
        return current

    def __getitem__(self, index):
        return self._node_at(index).data

    def __setitem__(self, index, value):
        self._node_at(index).data = value

    def to_list(self):
        """Return the values as a normal Python list (used for drawing)."""
        result, current = [], self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result


# ====================================================== DOUBLY LINKED LIST
class DNode:
    def __init__(self, data):
        self.data = data
        self.prev = None   # pointer to the previous node
        self.next = None   # pointer to the next node


class DoublyLinkedList:
    """Every node knows its previous AND its next node, and the list keeps a
    TAIL pointer too, so both ends can be reached quickly."""

    doubly = True

    def __init__(self, values=None):
        self.head = None
        self.tail = None
        self.size = 0
        for v in (values or []):
            self.insert_tail(v)

    def insert_head(self, data):
        """O(1)"""
        node = DNode(data)
        node.next = self.head
        if self.head is not None:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node
        self.size += 1

    def insert_tail(self, data):
        """O(1) thanks to the tail pointer."""
        node = DNode(data)
        node.prev = self.tail
        if self.tail is not None:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1

    def insert_at(self, position, data):
        if position < 0 or position > self.size:
            raise IndexError("position out of range")
        if position == 0:
            self.insert_head(data)
        elif position == self.size:
            self.insert_tail(data)
        else:
            before = self.head
            for _ in range(position - 1):
                before = before.next
            node = DNode(data)
            node.prev, node.next = before, before.next
            before.next.prev = node
            before.next = node
            self.size += 1

    def delete_value(self, data):
        current = self.head
        while current is not None and current.data != data:
            current = current.next
        if current is None:
            return False
        if current.prev is not None:
            current.prev.next = current.next
        else:
            self.head = current.next
        if current.next is not None:
            current.next.prev = current.prev
        else:
            self.tail = current.prev
        self.size -= 1
        return True

    def find(self, data):
        current, position = self.head, 0
        while current is not None:
            if current.data == data:
                return position
            current, position = current.next, position + 1
        return -1

    def to_list(self):
        out, current = [], self.head
        while current is not None:
            out.append(current.data)
            current = current.next
        return out

    def to_list_reversed(self):
        """Walk backwards from the tail using the prev pointers."""
        out, current = [], self.tail
        while current is not None:
            out.append(current.data)
            current = current.prev
        return out


# =================================================== CIRCULAR LINKED LIST
class CircularLinkedList:
    """A singly linked list whose LAST node points back to the HEAD,
    so you can keep going around in a circle."""

    circular = True

    def __init__(self, values=None):
        self.head = None
        self.size = 0
        for v in (values or []):
            self.insert_tail(v)

    def _last(self):
        current = self.head
        while current.next is not self.head:
            current = current.next
        return current

    def insert_head(self, data):
        node = Node(data)
        if self.head is None:
            node.next = node
        else:
            last = self._last()
            node.next = self.head
            last.next = node
        self.head = node
        self.size += 1

    def insert_tail(self, data):
        if self.head is None:
            self.insert_head(data)
            return
        node = Node(data)
        last = self._last()
        node.next = self.head
        last.next = node
        self.size += 1

    def delete_value(self, data):
        if self.head is None:
            return False
        previous, current = self._last(), self.head
        for _ in range(self.size):
            if current.data == data:
                if self.size == 1:
                    self.head = None
                else:
                    previous.next = current.next
                    if current is self.head:
                        self.head = current.next
                self.size -= 1
                return True
            previous, current = current, current.next
        return False

    def find(self, data):
        current = self.head
        for position in range(self.size):
            if current.data == data:
                return position
            current = current.next
        return -1

    def to_list(self):
        out, current = [], self.head
        for _ in range(self.size):
            out.append(current.data)
            current = current.next
        return out
