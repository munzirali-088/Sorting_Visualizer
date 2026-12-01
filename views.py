"""
views.py - everything that is DRAWN on the big centre canvas.
Each function gets the canvas, its size and the data to draw.
"""

import math
import tkinter as tk

from theme import (BLUE, DIM, DONE, FONT, GREEN, INPUT, LINE, MUTED, ON_YELLOW, ORANGE,
                   PANEL_DARK, PURPLE, RED, TEXT, YELLOW, BG, round_rect)

CHART_COLORS = [BLUE, ORANGE, DONE, RED, PURPLE, YELLOW, "#1abc9c", "#ff6b9d", "#a0aec0"]


def _t(c, x, y, s, fill=TEXT, size=10, bold=False, anchor="center", **kw):
    font = (FONT, size, "bold") if bold else (FONT, size)
    return c.create_text(x, y, text=s, fill=fill, font=font, anchor=anchor, **kw)


def _color(k, vs):
    """Colour of element k, given the view state of the sort/search."""
    hl = vs.get("hl", {})
    if k in hl:
        return hl[k]
    if vs.get("labels", {}).get(k) == "pivot":
        return ORANGE
    if k in vs.get("fixed", ()):
        return DONE
    if k in vs.get("dim", ()):
        return DIM
    return BLUE


# ======================================================== sorting: bars
def draw_bars(c, w, h, vals, vs):
    n = len(vals)
    if n == 0:
        return
    labels = vs.get("labels", {})
    margin, top, label_h = 24, 38, 34
    slot = (w - 2 * margin) / n
    bar_w = min(64, slot * 0.72)
    base = h - label_h
    avail = base - top
    max_v = max(max(vals), 1)
    fs = 11 if n <= 15 else 9 if n <= 22 else 8
    for k, v in enumerate(vals):
        cx = margin + slot * (k + 0.5)
        bar_h = max(10, v / max_v * avail)
        round_rect(c, cx - bar_w / 2, base - bar_h, cx + bar_w / 2, base, 8,
                   fill=_color(k, vs), outline="")
        _t(c, cx, base + 17, str(v), size=fs)
        if k in labels:
            _t(c, cx, base - bar_h - 10, labels[k], fill=ORANGE, size=9, bold=True)


# ===================================================== search: cell row
def draw_cells(c, w, h, vals, vs):
    n = len(vals)
    if n == 0:
        return
    labels = vs.get("labels", {})
    per_row = min(n, 15)
    rows = -(-n // per_row)
    cell = min(62.0, (w - 60) / per_row)
    row_h = min(130.0, (h - 40) / rows)
    x0 = (w - per_row * cell) / 2
    y0 = (h - ((rows - 1) * row_h + cell * 0.8)) / 2
    for k, v in enumerate(vals):
        r, col = divmod(k, per_row)
        x, y = x0 + col * cell, y0 + r * row_h
        round_rect(c, x + 2, y, x + cell - 2, y + cell * 0.8, 6, fill=_color(k, vs), outline="")
        _t(c, x + cell / 2, y + cell * 0.4, str(v), "white", 11 if cell > 36 else 9, True)
        _t(c, x + cell / 2, y + cell * 0.8 + 12, str(k), MUTED, 8)
        if k in labels:
            _t(c, x + cell / 2, y - 12, labels[k], ORANGE, 10, True)


# ============================================ linked list: chained nodes
def draw_chain(c, w, h, vals, vs):
    """Linked list drawn as boxes with arrows. Rows snake left->right, then
    right->left, so the arrow between two rows is a short vertical one."""
    n = len(vals)
    if n == 0:
        return
    labels = vs.get("labels", {})
    box_w, box_h, gap, ptr_w = 54, 36, 28, 16
    step = box_w + gap
    per_row = max(1, int((w - 90 + gap) // step))
    rows = -(-n // per_row)
    row_h = min(100.0, (h - 60) / rows)
    total_w = min(n, per_row) * step - gap
    x_start = (w - total_w) / 2
    y_top = (h - ((rows - 1) * row_h + box_h)) / 2 + 8

    def place(k):
        row, col = divmod(k, per_row)
        direction = 1
        if row % 2 == 1:
            col, direction = per_row - 1 - col, -1
        return x_start + col * step, y_top + row * row_h, direction

    for k, v in enumerate(vals):
        x, y, d = place(k)
        cy = y + box_h / 2
        round_rect(c, x, y, x + box_w, y + box_h, 6, fill=_color(k, vs), outline="")
        if d == 1:
            data_x, div_x, ptr_cx = x + (box_w - ptr_w) / 2, x + box_w - ptr_w, x + box_w - ptr_w / 2
        else:
            data_x, div_x, ptr_cx = x + ptr_w + (box_w - ptr_w) / 2, x + ptr_w, x + ptr_w / 2
        c.create_line(div_x, y + 4, div_x, y + box_h - 4, fill=BG)
        _t(c, data_x, cy, str(v), "white", 11, True)
        c.create_oval(ptr_cx - 3, cy - 3, ptr_cx + 3, cy + 3, fill=BG, outline="")
        _t(c, x + box_w / 2, y + box_h + 12, str(k), MUTED, 8)
        if k == 0:
            _t(c, x + box_w / 2, y - 12, "HEAD", GREEN, 8, True)
        if k in labels:
            _t(c, x + box_w / 2, y - (26 if k == 0 else 12), labels[k], ORANGE, 9, True)
        if k < n - 1:
            nx, ny, _ = place(k + 1)
            if abs(ny - y) < 1:
                end_x = nx if d == 1 else nx + box_w
                c.create_line(ptr_cx, cy, end_x, cy, fill=LINE, width=2, arrow=tk.LAST)
            else:
                c.create_line(ptr_cx, y + box_h, ptr_cx, ny, fill=LINE, width=2, arrow=tk.LAST)
        else:
            if d == 1:
                _t(c, x + box_w + 5, cy, "NULL", MUTED, 8, True, anchor="w")
            else:
                _t(c, x - 5, cy, "NULL", MUTED, 8, True, anchor="e")


# ===================================================== merge sort: tree
def draw_merge_tree(c, w, h, mt, linked):
    """Rows = recursion depth. Row 0 is the whole list, every row below shows the
    pieces after splitting in half, down to single elements."""
    n, nodes = mt["n"], mt["nodes"]
    rows = mt["maxd"] + 1
    margin, top = 24, 52
    slot = (w - 2 * margin) / n
    row_h = min(80.0, (h - top - 24) / rows)
    cell_w = min(48.0, slot * (0.6 if linked else 0.86))
    cell_h = min(34.0, row_h * 0.62)
    fs = 10 if cell_w >= 30 else 8

    def cx(col):
        return margin + slot * (col + 0.5)

    _t(c, margin, 22, mt["phase"], ORANGE if mt["phase"].startswith("DIVIDE") else DONE,
       12, True, anchor="w")
    for (lo, hi, d) in nodes:                                   # connector lines
        mid = (lo + hi) // 2
        kids = [(lo, mid, d + 1), (mid + 1, hi, d + 1)]
        if lo < hi and all(k in nodes for k in kids):
            px, py = (cx(lo) + cx(hi)) / 2, top + d * row_h + cell_h + 5
            for (a, b, dd) in kids:
                c.create_line(px, py, (cx(a) + cx(b)) / 2, top + dd * row_h - 5, fill=DIM, width=2)

    active, cmp_, wr = mt.get("active"), mt.get("cmp"), mt.get("wr")
    for (lo, hi, d), vals in nodes.items():
        y = top + d * row_h
        outline = YELLOW if active == (lo, hi, d) else LINE
        round_rect(c, cx(lo) - cell_w / 2 - 5, y - 5, cx(hi) + cell_w / 2 + 5, y + cell_h + 5, 8,
                   fill="", outline=outline, width=2)
        for i, v in enumerate(vals):
            col = lo + i
            x = cx(col)
            if v is None:
                c.create_rectangle(x - cell_w / 2, y, x + cell_w / 2, y + cell_h,
                                   outline=DIM, dash=(3, 3))
                continue
            color = BLUE
            if d == 0 and col in mt["final"]:
                color = mt["final"][col]
            if wr == (col, d):
                color = PURPLE
            if cmp_ and cmp_[0] == d and col in cmp_[1]:
                color = YELLOW
            round_rect(c, x - cell_w / 2, y, x + cell_w / 2, y + cell_h, 5, fill=color, outline="")
            _t(c, x, y + cell_h / 2, str(v), "white", fs, True)
            if linked and i < len(vals) - 1:
                c.create_line(x + cell_w / 2, y + cell_h / 2, cx(col + 1) - cell_w / 2,
                              y + cell_h / 2, fill=LINE, width=1, arrow=tk.LAST, arrowshape=(6, 7, 3))


# ============================================================== array DS
def draw_array_ds(c, w, h, arr, hl):
    cells = hl.get("cells", {})
    n = len(arr)
    _t(c, 24, 22, f"length = {n}", MUTED, 11, True, anchor="w")
    if n == 0:
        _t(c, w / 2, h / 2, "Empty array: use Append or Insert", MUTED, 14)
        return
    per_row = min(n, 10)
    rows = -(-n // per_row)
    cell = min(74.0, (w - 60) / per_row)
    row_h = min(130.0, (h - 80) / rows)
    x0 = (w - per_row * cell) / 2
    y0 = (h - ((rows - 1) * row_h + cell * 0.8)) / 2
    for k, v in enumerate(arr):
        r, col = divmod(k, per_row)
        x, y = x0 + col * cell, y0 + r * row_h
        color = cells.get(k, BLUE) if v is not None else INPUT
        round_rect(c, x + 3, y, x + cell - 3, y + cell * 0.8, 6, fill=color, outline=LINE if v is None else "")
        _t(c, x + cell / 2, y + cell * 0.4, "" if v is None else str(v), "white", 14, True)
        _t(c, x + cell / 2, y + cell * 0.8 + 14, f"[{k}]", MUTED, 9)


# ======================================================== linked list DS
def _chain_nodes(ll):
    out, node = [], ll.head
    for _ in range(ll.size):
        if node is None:
            break
        out.append(node)
        node = node.next
    return out


def draw_linked_ds(c, w, h, ll, hl):
    """Singly, doubly and circular linked lists. Arrows follow the REAL pointers,
    so half-finished pointer changes are visible while an operation runs."""
    order = hl.get("order") or _chain_nodes(ll)
    cells, labels, raised = hl.get("cells", {}), hl.get("labels", {}), hl.get("raised", set())
    dbl, circ = getattr(ll, "doubly", False), getattr(ll, "circular", False)
    n = len(order)
    cy = h / 2 + 20
    note = f"size = {ll.size}" + ("   (circular: the last node points back to HEAD)" if circ else "")
    _t(c, 24, 22, note, MUTED, 11, True, anchor="w")
    if dbl:
        c.create_line(24, 46, 50, 46, fill=LINE, width=2, arrow=tk.LAST)
        _t(c, 56, 46, "next", MUTED, 9, anchor="w")
        c.create_line(112, 46, 86, 46, fill=ORANGE, width=2, arrow=tk.LAST)
        _t(c, 118, 46, "prev", MUTED, 9, anchor="w")
    if n == 0:
        _t(c, w / 2, h / 2, "HEAD  →  NULL   (empty list)", MUTED, 15, True)
        return
    step = min(110.0, (w - 80) / n)
    box_w = max(40.0, min(80.0 if dbl else 62.0, step * 0.70))
    box_h = 44.0
    ptr_w = max(11.0, box_w * (0.24 if dbl else 0.3))
    x0 = (w - ((n - 1) * step + box_w)) / 2
    pos = {node: i for i, node in enumerate(order)}
    off = 8 if dbl else 0

    def geom(node):
        x = x0 + pos[node] * step
        return x, cy - box_h / 2 - (70 if node in raised else 0)

    def link(node, target, which):
        x, y = geom(node)
        tx, ty = geom(target)
        i, j = pos[node], pos[target]
        color = LINE if which == "next" else ORANGE
        if which == "next":
            sx, sy = x + box_w - ptr_w / 2, y + box_h / 2 - off
            if j == i + 1:
                c.create_line(sx, sy, tx, ty + box_h / 2 - off, fill=color, width=2, arrow=tk.LAST)
                return
        else:
            sx, sy = x + ptr_w / 2, y + box_h / 2 + off
            if j == i - 1:
                c.create_line(sx, sy, tx + box_w, ty + box_h / 2 + off, fill=color, width=2, arrow=tk.LAST)
                return
        spread = 4 * abs(i - j) + (22 if which == "prev" else 0)
        if (j > i) == (which == "next") and j != i:      # arcs above the row
            top_y = min(y, ty) - 30 - spread
            c.create_line(sx, y, sx, top_y, tx + box_w / 2, top_y, tx + box_w / 2, ty, fill=color,
                          width=2, smooth=True, arrow=tk.LAST)
        else:                                              # arcs below the row
            bot_y = max(y, ty) + box_h + 34 + spread
            c.create_line(sx, y + box_h, sx, bot_y, tx + box_w / 2, bot_y, tx + box_w / 2, ty + box_h,
                          fill=color, width=2, smooth=True, arrow=tk.LAST)

    for node in order:                                     # arrows first, nodes on top
        x, y = geom(node)
        cyy = y + box_h / 2
        nxt = node.next
        if nxt is None:
            sx = x + box_w - ptr_w / 2
            c.create_line(sx, cyy - off, sx + 20, cyy - off, fill=LINE, width=2)
            _t(c, sx + 24, cyy - off, "NULL", MUTED, 9, True, anchor="w")
        elif nxt in pos:
            link(node, nxt, "next")
        if dbl:
            prv = node.prev
            if prv is None:
                sx = x + ptr_w / 2
                c.create_line(sx, cyy + off, sx - 20, cyy + off, fill=ORANGE, width=2)
                _t(c, sx - 24, cyy + off, "NULL", MUTED, 9, True, anchor="e")
            elif prv in pos:
                link(node, prv, "prev")
    for node in order:
        x, y = geom(node)
        round_rect(c, x, y, x + box_w, y + box_h, 7, fill=cells.get(node, BLUE), outline="")
        c.create_line(x + box_w - ptr_w, y + 5, x + box_w - ptr_w, y + box_h - 5, fill=BG)
        px, py = x + box_w - ptr_w / 2, y + box_h / 2 - off
        c.create_oval(px - 3, py - 3, px + 3, py + 3, fill=BG, outline="")
        if dbl:
            c.create_line(x + ptr_w, y + 5, x + ptr_w, y + box_h - 5, fill=BG)
            qx, qy = x + ptr_w / 2, y + box_h / 2 + off
            c.create_oval(qx - 3, qy - 3, qx + 3, qy + 3, fill=BG, outline="")
            _t(c, x + box_w / 2, y + box_h / 2, str(node.data), "white", 13, True)
        else:
            _t(c, x + (box_w - ptr_w) / 2, y + box_h / 2, str(node.data), "white", 13, True)
        if node in labels:
            _t(c, x + box_w / 2, y + box_h + 14, labels[node], ORANGE, 10, True)
    ends = {}
    if ll.head is not None and ll.head in pos:
        ends.setdefault(ll.head, []).append("HEAD")
    if dbl and getattr(ll, "tail", None) is not None and ll.tail in pos:
        ends.setdefault(ll.tail, []).append("TAIL")
    for node, names in ends.items():
        hx, hy = geom(node)
        c.create_line(hx + box_w / 2, hy - 26, hx + box_w / 2, hy - 2, fill=GREEN, width=2, arrow=tk.LAST)
        _t(c, hx + box_w / 2, hy - 36, " / ".join(names), GREEN, 10, True)
    if ll.head is None:
        _t(c, 24, cy - 50, "HEAD → NULL", GREEN, 11, True, anchor="w")


# ================================================================= stack
def draw_stack(c, w, h, st, hl):
    cap, items, n = st.capacity, st.items, len(st.items)
    cells = hl.get("cells", {})
    slot = min(44.0, (h - 150) / cap)
    bw = 210
    cx = w / 2 - 30
    bottom = h - 48
    top = bottom - cap * slot
    c.create_line(cx - bw / 2, top - 8, cx - bw / 2, bottom, cx + bw / 2, bottom, cx + bw / 2, top - 8,
                  fill=LINE, width=4, joinstyle="round")
    for k in range(n, cap):
        y = bottom - (k + 1) * slot
        c.create_line(cx - bw / 2 + 4, y, cx + bw / 2 - 4, y, fill=PANEL_DARK)
    for k, v in enumerate(items):
        y2 = bottom - k * slot
        round_rect(c, cx - bw / 2 + 8, y2 - slot + 4, cx + bw / 2 - 8, y2 - 2, 6,
                   fill=cells.get(k, BLUE), outline="")
        _t(c, cx, y2 - slot / 2 + 1, str(v), "white", 14, True)
        _t(c, cx - bw / 2 - 16, y2 - slot / 2 + 1, str(k), MUTED, 9)
    if n:
        ty = bottom - n * slot + slot / 2
        c.create_line(cx + bw / 2 + 70, ty, cx + bw / 2 + 12, ty, fill=GREEN, width=3, arrow=tk.LAST)
        _t(c, cx + bw / 2 + 78, ty, "TOP", GREEN, 12, True, anchor="w")
    else:
        _t(c, cx, bottom - slot, "EMPTY", MUTED, 13, True)
    if "incoming" in hl:
        y = top - slot - 22
        round_rect(c, cx - bw / 2 + 8, y, cx + bw / 2 - 8, y + slot - 4, 6, fill=YELLOW, outline="")
        _t(c, cx, y + slot / 2 - 2, str(hl["incoming"]), ON_YELLOW, 14, True)
        c.create_line(cx, y + slot - 2, cx, top + 6, fill=YELLOW, width=3, arrow=tk.LAST)
        _t(c, cx + bw / 2 + 12, y + slot / 2, "push", YELLOW, 11, True, anchor="w")
    if "outgoing" in hl:
        y = top - slot - 22
        round_rect(c, cx - bw / 2 + 8, y, cx + bw / 2 - 8, y + slot - 4, 6, fill=RED, outline="")
        _t(c, cx, y + slot / 2 - 2, str(hl["outgoing"]), "white", 14, True)
        _t(c, cx + bw / 2 + 12, y + slot / 2, "popped", RED, 11, True, anchor="w")
    if hl.get("error"):
        _t(c, cx, 20, "STACK OVERFLOW!" if n >= cap else "STACK UNDERFLOW!", RED, 15, True)
    _t(c, cx, bottom + 24, f"size = {n} / {cap}", MUTED, 11)


# ================================================================= queue
def draw_queue(c, w, h, q, hl):
    cap, items = q.capacity, list(q.items)
    n = len(items)
    cells = hl.get("cells", {})
    dbl = getattr(q, "double_ended", False)
    slot = min(76.0, (w - 220) / cap)
    bh = 60.0
    x0 = (w - cap * slot) / 2
    y = h / 2 - bh / 2
    c.create_rectangle(x0, y - 4, x0 + cap * slot, y + bh + 4, outline=LINE, width=3)
    for k in range(1, cap):
        c.create_line(x0 + k * slot, y, x0 + k * slot, y + bh, fill=PANEL_DARK)
    for k, v in enumerate(items):
        xx = x0 + k * slot
        round_rect(c, xx + 4, y + 4, xx + slot - 4, y + bh - 4, 6, fill=cells.get(k, BLUE), outline="")
        _t(c, xx + slot / 2, y + bh / 2, str(v), "white", 14, True)
    if n:
        fx, rx = x0 + slot / 2, x0 + (n - 1) * slot + slot / 2
        c.create_line(fx, y + bh + 44, fx, y + bh + 8, fill=GREEN, width=3, arrow=tk.LAST)
        _t(c, fx, y + bh + 56, "FRONT", GREEN, 11, True)
        c.create_line(rx, y + bh + 44, rx, y + bh + 8, fill=ORANGE, width=3, arrow=tk.LAST)
        _t(c, rx, y + bh + 56 + (14 if n == 1 else 0), "BACK" if dbl else "REAR", ORANGE, 11, True)
    else:
        _t(c, w / 2, y + bh / 2, "EMPTY", MUTED, 13, True)
    dbl = getattr(q, "double_ended", False)
    _t(c, x0 - 12, y + bh / 2, "⇄ front" if dbl else "dequeue  ←", RED, 11, True, anchor="e")
    _t(c, x0 + cap * slot + 12, y + bh / 2, "back ⇄" if dbl else "←  enqueue", DONE, 11, True, anchor="w")
    if "incoming" in hl:
        xx = x0 + (0 if hl.get("side") == "front" else min(n, cap - 1)) * slot
        round_rect(c, xx + 4, y - 76, xx + slot - 4, y - 24, 6, fill=YELLOW, outline="")
        _t(c, xx + slot / 2, y - 50, str(hl["incoming"]), ON_YELLOW, 14, True)
        c.create_line(xx + slot / 2, y - 22, xx + slot / 2, y + 2, fill=YELLOW, width=3, arrow=tk.LAST)
    if "outgoing" in hl:
        ox = x0 + (min(n, cap - 1) * slot if hl.get("side") == "back" else 0)
        round_rect(c, ox + 4, y - 76, ox + slot - 4, y - 24, 6, fill=RED, outline="")
        _t(c, ox + slot / 2, y - 50, str(hl["outgoing"]), "white", 14, True)
        _t(c, ox + slot + 8, y - 50, "removed", RED, 11, True, anchor="w")
    if hl.get("error"):
        _t(c, w / 2, 26, ("DEQUE" if dbl else "QUEUE") + (" FULL!" if n >= cap else " EMPTY!"), RED, 15, True)
    _t(c, w / 2, y + bh + 100, f"size = {n} / {cap}", MUTED, 11)


# ================================================================== tree
def draw_tree(c, w, h, t, hl):
    if t.root is None:
        _t(c, w / 2, h / 2, "Empty tree: use Insert", MUTED, 15)
        return
    pos, counter, by_value = {}, [0], {}
    avl = getattr(t, "is_avl", False)

    def assign(node, depth):
        if node is None:
            return
        assign(node.left, depth + 1)
        pos[node.value] = (counter[0], depth)
        by_value[node.value] = node
        counter[0] += 1
        assign(node.right, depth + 1)

    assign(t.root, 0)
    n = counter[0]
    max_d = max(d for _, d in pos.values())
    mx, top = 50, 44
    xs = (w - 2 * mx) / (n - 1) if n > 1 else 0
    ys = min(78.0, (h - 120) / max(max_d, 1))

    def xy(v):
        i, d = pos[v]
        return (w / 2 if n == 1 else mx + i * xs), top + d * ys

    nodes = hl.get("nodes", {})

    def edges(node):
        for child in (node.left, node.right):
            if child is not None:
                x1, y1 = xy(node.value)
                x2, y2 = xy(child.value)
                c.create_line(x1, y1, x2, y2, fill=LINE, width=2)
                edges(child)

    edges(t.root)
    r = 20
    for v in pos:
        x, y = xy(v)
        c.create_oval(x - r, y - r, x + r, y + r, fill=nodes.get(v, BLUE), outline=BG, width=2)
        _t(c, x, y, str(v), "white" if nodes.get(v, BLUE) != YELLOW else ON_YELLOW, 12, True)
        if avl:
            node = by_value[v]
            bf = (node.left.height if node.left else 0) - (node.right.height if node.right else 0)
            _t(c, x + r + 3, y - r + 2, f"{bf:+d}", RED if abs(bf) > 1 else MUTED, 10, True, anchor="w")
    _t(c, 24, 22, f"nodes = {t.size}" + ("     (small number = balance factor = height(left) - height(right); must be -1, 0 or +1)"
                                       if avl else ""), MUTED, 11, True, anchor="w")
    visited = hl.get("visited")
    if visited is not None:
        _t(c, w / 2, h - 22, "Visited:  " + "  →  ".join(map(str, visited)), DONE, 12, True)


# ========================================================= priority queue
def draw_heap(c, w, h, pq, hl):
    heap, cells = pq.heap, hl.get("cells", {})
    n = len(heap)
    _t(c, 24, 22, f"min-heap: every parent <= its children      size = {n} / {pq.capacity}", MUTED, 11, True, anchor="w")
    if "outgoing" in hl:
        _t(c, w - 24, 22, f"extracted: {hl['outgoing']}", RED, 13, True, anchor="e")
    if hl.get("error"):
        _t(c, w / 2, 56, "PRIORITY QUEUE EMPTY!", RED, 15, True)
    if n == 0:
        _t(c, w / 2, h / 2, "Empty: use Insert", MUTED, 15)
        return
    levels = int(math.log2(n)) + 1
    top, ys, r = 56, min(78.0, (h - 170) / max(levels - 1, 1)), 20

    def xy(i):
        lvl = int(math.log2(i + 1))
        k, count = i - (2 ** lvl - 1), 2 ** lvl
        return 30 + (k + 0.5) / count * (w - 60), top + lvl * ys

    for i in range(n):
        for child in (2 * i + 1, 2 * i + 2):
            if child < n:
                c.create_line(*xy(i), *xy(child), fill=LINE, width=2)
    for i, value in enumerate(heap):
        x, y = xy(i)
        color = cells.get(i, BLUE)
        c.create_oval(x - r, y - r, x + r, y + r, fill=color, outline=BG, width=2)
        _t(c, x, y, str(value), ON_YELLOW if color == YELLOW else "white", 12, True)
    cw = min(54.0, (w - 60) / max(n, 1))
    x0, y0 = (w - n * cw) / 2, h - 66
    _t(c, 24, y0 - 16, "the same heap stored in a list:", MUTED, 10, anchor="w")
    for i, value in enumerate(heap):
        x = x0 + i * cw
        round_rect(c, x + 2, y0, x + cw - 2, y0 + 34, 5, fill=cells.get(i, BLUE), outline="")
        _t(c, x + cw / 2, y0 + 17, str(value), ON_YELLOW if cells.get(i) == YELLOW else "white", 11, True)
        _t(c, x + cw / 2, y0 + 48, str(i), MUTED, 9)


# ============================================================ hash table
def draw_hash(c, w, h, t, hl):
    n, cells = t.size, hl.get("cells", {})
    cw = min(88.0, (w - 60) / n)
    x0, ytop, ch = (w - n * cw) / 2, 100.0, 46.0
    _t(c, 24, 22, f"hash(key) = key % {n}", TEXT, 12, True, anchor="w")
    _t(c, 24, 46, f"collision method: {t.mode}      load factor = {t.count} / {n} = {t.load_factor():.2f}",
       MUTED, 11, True, anchor="w")
    if t.mode == "Chaining":
        longest = max([len(b) for b in t.buckets] + [1])
        node_h = max(18.0, min(34.0, (h - ytop - ch - 36) / longest / 1.5))
        gap = node_h * 0.5
        for i in range(n):
            x = x0 + i * cw
            _t(c, x + cw / 2, ytop - 14, str(i), MUTED, 10, True)
            round_rect(c, x + 5, ytop, x + cw - 5, ytop + ch, 6, fill=cells.get(i, INPUT), outline=LINE)
            bucket = t.buckets[i]
            if not bucket:
                _t(c, x + cw / 2, ytop + ch / 2, "empty", MUTED, 9)
            prev_bottom = ytop + ch
            for j, key in enumerate(bucket):
                y = ytop + ch + gap * (j + 1) + node_h * j
                c.create_line(x + cw / 2, prev_bottom, x + cw / 2, y, fill=LINE, width=2, arrow=tk.LAST)
                color = cells.get((i, j), BLUE)
                round_rect(c, x + 8, y, x + cw - 8, y + node_h, 5, fill=color, outline="")
                _t(c, x + cw / 2, y + node_h / 2, str(key), ON_YELLOW if color == YELLOW else "white", 11, True)
                prev_bottom = y + node_h
    else:
        probes = hl.get("probes", [])
        for i in range(n):
            x = x0 + i * cw
            _t(c, x + cw / 2, ytop - 14, str(i), MUTED, 10, True)
            slot = t.slots[i]
            if slot is None:
                round_rect(c, x + 3, ytop, x + cw - 3, ytop + ch, 6, fill=cells.get(i, INPUT), outline=LINE)
                _t(c, x + cw / 2, ytop + ch / 2, "empty", MUTED, 9)
            elif slot == "X":
                round_rect(c, x + 3, ytop, x + cw - 3, ytop + ch, 6, fill=cells.get(i, DIM), outline=RED)
                _t(c, x + cw / 2, ytop + ch / 2, "X", RED, 14, True)
            else:
                color = cells.get(i, BLUE)
                round_rect(c, x + 3, ytop, x + cw - 3, ytop + ch, 6, fill=color, outline="")
                _t(c, x + cw / 2, ytop + ch / 2, str(slot), ON_YELLOW if color == YELLOW else "white", 13, True)
        for a, b in zip(probes, probes[1:]):                 # the probe path
            ax, bx = x0 + a * cw + cw / 2, x0 + b * cw + cw / 2
            y2 = ytop + ch + 34
            c.create_line(ax, ytop + ch, ax, y2, bx, y2, bx, ytop + ch, fill=ORANGE, width=2, smooth=True, arrow=tk.LAST)
        if probes:
            _t(c, w / 2, ytop + ch + 66, "probe path:  " + "  →  ".join(map(str, probes)), ORANGE, 12, True)
        _t(c, w / 2, h - 24, "X = tombstone (a deleted key: searches must keep going past it)", MUTED, 10)


# ================================================================= graph
def draw_graph(c, w, h, g, hl):
    verts = g.vertices()
    n = len(verts)
    if n == 0:
        _t(c, w / 2, h / 2, "Empty graph: add edges like  A-B", MUTED, 15)
        return
    cx, cy = w / 2, (h - 70) / 2 + 14
    radius = max(40.0, min(w / 2 - 80, (h - 70) / 2 - 40))
    pos = {v: (cx + radius * math.cos(2 * math.pi * k / n - math.pi / 2),
               cy + radius * math.sin(2 * math.pi * k / n - math.pi / 2)) for k, v in enumerate(verts)}
    edge = hl.get("edge")
    for u, v in g.edges():
        hot = edge is not None and set(edge) == {u, v}
        c.create_line(*pos[u], *pos[v], fill=YELLOW if hot else LINE, width=4 if hot else 2)
    cur, visited, frontier = hl.get("cur"), hl.get("visited", set()), hl.get("frontier", [])
    for v in verts:
        x, y = pos[v]
        color = YELLOW if v == cur else DONE if v in visited else PURPLE if v in frontier else BLUE
        c.create_oval(x - 22, y - 22, x + 22, y + 22, fill=color, outline=BG, width=2)
        _t(c, x, y, v, ON_YELLOW if color == YELLOW else "white", 12, True)
    label = hl.get("label")
    if label:
        _t(c, w / 2, h - 44, f"{label}: {frontier}", PURPLE, 12, True)
        _t(c, w / 2, h - 20, "Visit order:  " + "  →  ".join(hl.get("order", [])), DONE, 12, True)
    _t(c, 24, 22, f"vertices = {n}   edges = {len(g.edges())}", MUTED, 11, True, anchor="w")


# ================================================================= chart
def _nice(v):
    if v <= 0:
        return 1.0
    e = 10 ** math.floor(math.log10(v))
    f = v / e
    for m in (1, 2, 2.5, 5, 10):
        if f <= m:
            return m * e
    return 10 * e


def _fmt(v):
    if v >= 1e6:
        return f"{v / 1e6:.1f}M".replace(".0M", "M")
    if v >= 1e3:
        return f"{v / 1e3:.1f}k".replace(".0k", "k")
    if v >= 100 or float(v).is_integer():
        return f"{v:.0f}"
    return f"{v:.1f}" if v >= 10 else f"{v:.2f}"


def draw_chart(c, w, h, chart):
    left, right, top, bottom = 78, 34, 78, 58
    series = chart.get("series", [])
    _t(c, w / 2, 24, chart.get("title", ""), TEXT, 14, True)
    if not series:
        _t(c, w / 2, h / 2, "Choose algorithms and input on the left, then press  Run Comparison",
           MUTED, 13)
        return
    log = chart.get("log", False)
    xs = [x for _, _, pts in series for x, _ in pts]
    ys = [y for _, _, pts in series for _, y in pts]
    x_max = max(xs)
    pw, ph = w - left - right, h - top - bottom

    def fx(x):
        return left + x / x_max * pw

    if log:
        positives = [y for y in ys if y > 0]
        y_lo = 10 ** math.floor(math.log10(min(positives))) if positives else 0.1
        y_hi = 10 ** math.ceil(math.log10(max(max(ys), y_lo * 10)))
        floor_v = y_lo

        def fy(y):
            y = max(y, floor_v)
            return top + ph - (math.log10(y) - math.log10(y_lo)) / (math.log10(y_hi) - math.log10(y_lo)) * ph

        ticks = []
        e = math.log10(y_lo)
        while e <= math.log10(y_hi) + 1e-9:
            ticks.append(10 ** e)
            e += 1
    else:
        y_hi = _nice(max(ys) * 1.05)

        def fy(y):
            return top + ph - y / y_hi * ph

        ticks = [y_hi * i / 5 for i in range(6)]
    for tv in ticks:
        y = fy(tv)
        c.create_line(left, y, left + pw, y, fill=PANEL_DARK)
        _t(c, left - 8, y, _fmt(tv), MUTED, 9, anchor="e")
    last_label_x = -100
    for xv in sorted(set(xs)):
        x = fx(xv)
        c.create_line(x, top, x, top + ph, fill=PANEL_DARK)
        if x - last_label_x >= 42:                       # skip labels that would overlap
            _t(c, x, top + ph + 14, _fmt(xv), MUTED, 9)
            last_label_x = x
    c.create_line(left, top, left, top + ph, fill=LINE, width=2)
    c.create_line(left, top + ph, left + pw, top + ph, fill=LINE, width=2)
    _t(c, left + pw / 2, h - 16, "number of elements (n)", MUTED, 10)
    _t(c, 18, top + ph / 2, chart.get("ylabel", ""), MUTED, 10, angle=90)
    lx = left
    for name, color, pts in series:                      # legend
        c.create_line(lx, 52, lx + 22, 52, fill=color, width=3)
        _t(c, lx + 28, 52, name, TEXT, 10, anchor="w")
        lx += 28 + 8 * len(name) + 24
    for idx, (name, color, pts) in enumerate(series):    # lines (first series = thickest)
        coords = [(fx(x), fy(y)) for x, y in pts]
        if len(coords) > 1:
            width = min(9, 3 + 2 * (len(series) - 1 - idx))
            c.create_line(*[v for p in coords for v in p], fill=color, width=width)
        for (px, py), (_, y) in zip(coords, pts):
            c.create_oval(px - 4, py - 4, px + 4, py + 4, fill=color, outline=BG)
        if coords:
            _t(c, coords[-1][0] - 6, coords[-1][1] - 12, _fmt(pts[-1][1]), color, 9, True, anchor="e")
