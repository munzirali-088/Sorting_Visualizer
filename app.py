"""
app.py  -  Data Structures & Algorithms Visualizer
--------------------------------------------------
Run with:   python app.py
Needs only Python 3 (Tkinter comes with it). Keep all the .py files of this
folder together.

Layout:  LEFT   = input, controls, counters, complexity, export
         CENTRE = big visualization + pseudocode + history
         RIGHT  = every data structure / searching / sorting algorithm
                  (click = open it,  double-click or hold 3 s = see its code)
"""

import copy
import csv
import os
import random
import re
import subprocess
import sys
import time
import tkinter as tk
from tkinter import filedialog, messagebox

import analysis
import animations
import catalog
import race
import real_world_ui
import settings
import sound
import study
import views
import windows
from linkedlist import CircularLinkedList, DoublyLinkedList, LinkedList
from pseudocode import PSEUDO
from sorting import ALGORITHMS, SEARCHES
from structures import AVL, BST, Deque, Graph, HashTable, PriorityQueue, Queue, Stack
from theme import (BG, BLUE, DIM, DONE, FONT, GREEN, INPUT, IS_LIGHT, MONO, MUTED, ON_YELLOW, ORANGE,
                   PANEL, PANEL_DARK, PURPLE, RED, TEXT, YELLOW, FlatButton, ItemButton, ScrollFrame, Slider)

sys.setrecursionlimit(5000)

SPEED_LEVELS = {"Slow": 14, "Medium": 46, "Fast": 84}      # slider positions (1..100)
DEFAULT_NUMBERS = "10,10,49,87,45,68,81,47,97,18,23,95,91"
DS_DEFAULT = {"Array": "12,45,7,23,56", "Linked List": "10,20,30,40", "Doubly Linked List": "10,20,30,40",
              "Circular Linked List": "10,20,30,40", "Stack": "10,20,30", "Queue": "5,15,25",
              "Deque": "4,8,15", "Priority Queue": "9,4,7,1,6", "Hash Table": "12,22,5,17,32",
              "Binary Tree (BST)": "50,30,70,20,40,60,80", "AVL Tree": "30,20,40,10,25",
              "Graph": "A-B, A-C, B-D, C-D, C-E, D-F, E-F"}
DS_LIMIT = {"Array": animations.MAX_ARRAY, "Linked List": animations.MAX_LINKED,
            "Doubly Linked List": animations.MAX_LINKED, "Circular Linked List": animations.MAX_LINKED,
            "Stack": 8, "Queue": 10, "Deque": 10, "Priority Queue": 15, "Hash Table": 10,
            "Binary Tree (BST)": animations.MAX_TREE, "AVL Tree": animations.MAX_TREE}
META_EVENTS = {"fixed", "range", "bs_range", "merge_end"}      # applied without a pause
SNAPSHOT_LIMIT = 3000

LEGENDS = {
    "bars": [(BLUE, "Normal"), (YELLOW, "Comparing"), (RED, "Swapping"), (PURPLE, "Writing"),
             (DONE, "Final position / sorted")],
    "Quick Sort": [(BLUE, "Normal"), (ORANGE, "Pivot"), (YELLOW, "Comparing"), (RED, "Swapping"),
                   (DIM, "Outside current part"), (DONE, "Final position")],
    "Merge Sort": [(BLUE, "Element"), (YELLOW, "Comparing"), (PURPLE, "Writing (merge)"), (DONE, "Sorted")],
    "Linear Search": [(BLUE, "Not checked yet"), (YELLOW, "Checking"), (DONE, "Found")],
    "Binary Search": [(BLUE, "Search window"), (DIM, "Eliminated"), (YELLOW, "Middle (checking)"), (DONE, "Found")],
    "ds": [(BLUE, "Element"), (YELLOW, "Visiting / comparing"), (RED, "Removing / shifting"), (DONE, "New / found")],
    "Graph": [(BLUE, "Unvisited"), (PURPLE, "Waiting in Queue/Stack"), (YELLOW, "Current"), (DONE, "Visited")],
    "Hash Table": [(BLUE, "Key"), (YELLOW, "Looking at"), (RED, "Collision / removed"), (DONE, "Stored / found")],
    "AVL Tree": [(BLUE, "Node"), (YELLOW, "Visiting"), (RED, "Unbalanced / removing"), (DONE, "New / repaired")],
    "race": [(BLUE, "Normal"), (YELLOW, "Comparing"), (RED, "Swapping"), (PURPLE, "Writing"), (DONE, "Final position")],
}

DS_DRAW = {"Array": views.draw_array_ds, "Linked List": views.draw_linked_ds,
           "Doubly Linked List": views.draw_linked_ds, "Circular Linked List": views.draw_linked_ds,
           "Stack": views.draw_stack, "Queue": views.draw_queue, "Deque": views.draw_queue,
           "Priority Queue": views.draw_heap, "Hash Table": views.draw_hash,
           "Binary Tree (BST)": views.draw_tree, "AVL Tree": views.draw_tree, "Graph": views.draw_graph}

SORT_NAMES = list(ALGORITHMS)
SEARCH_NAMES = list(SEARCHES)
ALL_NAMES = SORT_NAMES + SEARCH_NAMES


def level_to_delay(level):
    """Slider position 1..100 -> milliseconds between two steps (100 = fastest)."""
    return int(15 + 900 * ((100 - level) / 99) ** 2)


def fmt_time(seconds):
    if seconds < 1e-6:
        return f"{seconds * 1e9:.0f} ns"
    return f"{seconds * 1e6:.0f} µs" if seconds < 1e-3 else f"{seconds * 1e3:.2f} ms"


CodeWindow = windows.CodeWindow          # kept for older imports


# ============================================================================ the app
class App:
    def __init__(self, root):
        self.root = root
        root.title("Data Structures & Algorithms Visualizer")
        root.configure(bg=BG)
        width = min(1560, root.winfo_screenwidth() - 30)          # fit smaller laptop screens
        height = min(920, root.winfo_screenheight() - 80)
        root.geometry(f"{width}x{height}+10+10")
        root.minsize(min(1180, width), min(640, height))

        # ---- selection state
        self.item, self.kind = "Bubble Sort", "sort"
        self.mode = "Array"                 # sorting / searching on: "Array" | "Linked List"
        self.speed, self.speed_level = "Medium", SPEED_LEVELS["Medium"]
        self.entry_group = "list"

        # ---- data state
        self.preview = [10, 10, 49, 87, 45, 68, 81, 47, 97, 18, 23, 95, 91]
        self.data = None                    # list / LinkedList being sorted or searched
        self.model = None                   # the data structure of a "ds" item
        self.hl = {}                        # highlights for ds drawings
        self.vs = {"hl": {}, "dim": set(), "fixed": set(), "labels": {}}
        self.mt = None                      # merge-sort tree state
        self.target = None
        self.windows = {}                   # open pop-up windows
        self.tour = None
        self.sound = sound.Sound()

        # ---- run state
        self.gen = None
        self.running = self.paused = self.is_ds_run = False
        self.after_id = None
        self.comparisons = self.swaps = self.writes = self.step_no = 0
        self.run_step, self.total_steps = 0, 1
        self.snaps, self.view_idx = [], None
        self.pc = {"main": None, "extra": set()}
        self.pc_map = {}
        self.records = []
        self.race_names = ["Bubble Sort", "Quick Sort"]
        self.race_rows = []

        # ---- compare-performance state
        self.cmp = {"group": "Sorting", "algos": {"Bubble Sort", "Selection Sort", "Merge Sort", "Quick Sort"},
                    "case": "Random input", "metric": "Comparisons", "log": False}
        self.cmp_results = {}
        self.cmp_jobs = []
        self.cmp_busy = False
        self.chart = {"title": "", "series": []}

        ScrollFrame.install_wheel(root)
        self._build_ui()
        self.select_item("Bubble Sort", force=True)

    # ============================================================== UI build
    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=16, pady=(10, 6))
        tk.Label(header, text="Data Structures & Algorithms Visualizer", bg=BG, fg=BLUE,
                 font=(FONT, 22, "bold")).pack(side="left")
        self.header_btns = tk.Frame(header, bg=BG)
        self.header_btns.pack(side="right")
        FlatButton(self.header_btns, "Real-World Campus", self.open_real_world,
                   bg=GREEN, fg="white", font=(FONT, 10, "bold"),
                   padx=16, pady=7).pack(side="left", padx=3)
        FlatButton(self.header_btns, "Study & Quiz", self.open_study, bg=BLUE, fg="white",
                   font=(FONT, 10, "bold"), padx=16, pady=7).pack(side="left", padx=3)
        FlatButton(self.header_btns, "Help / About", self.open_help, padx=12, pady=7).pack(side="left", padx=3)
        FlatButton(self.header_btns, "Tour", self.start_tour, padx=12, pady=7).pack(side="left", padx=3)
        self.theme_btn = FlatButton(self.header_btns, "Dark theme" if IS_LIGHT else "Light theme",
                                    self.toggle_theme, padx=12, pady=7)
        self.theme_btn.pack(side="left", padx=3)
        self.sound_btn = FlatButton(self.header_btns, "", self.toggle_sound, padx=12, pady=7)
        self.sound_btn.pack(side="left", padx=3)
        self._sound_label()

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        self.left = ScrollFrame(main)
        self.left.pack(side="left", fill="y", padx=(0, 12))
        self.left.canvas.config(width=318)
        self.right = ScrollFrame(main)
        self.right.pack(side="right", fill="y", padx=(12, 0))
        self.right.canvas.config(width=244)
        self.center = tk.Frame(main, bg=PANEL)
        self.center.pack(side="left", fill="both", expand=True)

        self._build_left(self.left.inner)
        self._build_center(self.center)
        self._build_right(self.right.inner)

    # ---- LEFT -------------------------------------------------------------
    def _lbl(self, parent, text, **kw):
        lbl = tk.Label(parent, text=text, bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w", **kw)
        lbl.pack(fill="x", pady=(0, 3))
        return lbl

    def _btn_row(self, parent, specs, pady=3):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=pady)
        buttons = []
        for i, (text, cmd) in enumerate(specs):
            row.columnconfigure(i, weight=1, uniform="b")
            b = FlatButton(row, text, cmd)
            b.grid(row=0, column=i, sticky="ew", padx=2)
            buttons.append(b)
        return buttons

    def _entry(self, parent, var):
        e = tk.Entry(parent, textvariable=var, bg=INPUT, fg=TEXT, insertbackground=TEXT,
                     relief="flat", font=(FONT, 11), highlightthickness=0,
                     disabledbackground=INPUT, disabledforeground=MUTED)
        e.pack(fill="x", ipady=8)
        return e

    def _build_left(self, parent):
        self.f = {}

        def frame(name):
            fr = tk.Frame(parent, bg=PANEL)
            self.f[name] = fr
            return fr

        # elements
        fr = frame("elements")
        self.elements_lbl = self._lbl(fr, "Elements")
        self.entry_var = tk.StringVar(value=DEFAULT_NUMBERS)
        self.entry = self._entry(fr, self.entry_var)
        self.entry.bind("<KeyRelease>", self._on_entry)
        self.entry.bind("<Return>", lambda e: self.start())
        self.gen_row = tk.Frame(fr, bg=PANEL)
        self.gen_row.pack(fill="x", pady=(8, 0))
        for i, (text, how) in enumerate((("Randomize", "random"), ("Sorted ↑", "sorted"),
                                         ("Reversed ↓", "reversed"))):
            self.gen_row.columnconfigure(i, weight=1, uniform="g")
            b = FlatButton(self.gen_row, text, lambda h=how: self.generate(h),
                           bg=BLUE if i == 0 else INPUT, fg="white" if i == 0 else TEXT, pady=7)
            b.grid(row=0, column=i, sticky="ew", padx=2)
        self.load_btn = FlatButton(fr, "Load numbers from a file (.txt / .csv)", self.load_file, pady=6,
                                   font=(FONT, 9))
        self.load_btn.pack(fill="x", pady=(5, 0), padx=2)

        # search target
        fr = frame("target")
        self._lbl(fr, "Search for this value (target)")
        self.target_var = tk.StringVar(value="47")
        self._entry(fr, self.target_var)

        # data structure toggle
        fr = frame("mode")
        self._lbl(fr, "Run it on")
        self.mode_btns = dict(zip(("Array", "Linked List"), self._btn_row(
            fr, [("Array", lambda: self.set_mode("Array")),
                 ("Linked List", lambda: self.set_mode("Linked List"))])))

        # data-structure operations (built per item)
        fr = frame("ops")
        self.ops_inner = tk.Frame(fr, bg=PANEL)
        self.ops_inner.pack(fill="x")
        self.val_var, self.idx_var = tk.StringVar(value="25"), tk.StringVar(value="1")
        self.op_buttons = []

        # compare panel (built when needed)
        fr = frame("compare")
        self.cmp_inner = tk.Frame(fr, bg=PANEL)
        self.cmp_inner.pack(fill="x")

        # race panel
        fr = frame("race")
        self.race_inner = tk.Frame(fr, bg=PANEL)
        self.race_inner.pack(fill="x")

        # speed: three buttons + slider
        fr = frame("speed")
        self._lbl(fr, "Speed")
        self.speed_btns = dict(zip(SPEED_LEVELS, self._btn_row(
            fr, [(s, (lambda s=s: self.set_speed(s))) for s in SPEED_LEVELS])))
        self.slider = Slider(fr, 1, 100, self.speed_level, self._on_slider)
        self.slider.pack(fill="x", padx=2, pady=(4, 0))
        row = tk.Frame(fr, bg=PANEL)
        row.pack(fill="x", padx=4)
        tk.Label(row, text="slower", bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(side="left")
        tk.Label(row, text="faster", bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(side="right")

        # controls
        fr = frame("ctrl")
        self.start_btn, self.pause_btn = self._btn_row(fr, [("Start", self.start), ("Pause", self.pause)], 3)
        self.prev_btn, self.step_btn = self._btn_row(fr, [("◀  Previous", self.prev_step), ("Next  ▶", self.step)], 3)
        self.stop_btn, self.reset_btn = self._btn_row(fr, [("Stop", self.stop), ("Reset", self.reset)], 3)
        self.start_btn.set_colors(BLUE, "white")

        # counters
        fr = frame("stats")
        box = tk.Frame(fr, bg=PANEL_DARK)
        box.pack(fill="x")
        self.stat_vars = {}
        for title in ("Comparisons", "Swaps", "Writes (moves)", "Steps", "Execution time"):
            line = tk.Frame(box, bg=PANEL_DARK)
            line.pack(fill="x", padx=12, pady=3)
            tk.Label(line, text=title + ":", bg=PANEL_DARK, fg=TEXT, font=(FONT, 11)).pack(side="left")
            var = tk.StringVar(value="0" if title != "Execution time" else "—")
            self.stat_vars[title] = var
            tk.Label(line, textvariable=var, bg=PANEL_DARK, fg=GREEN, font=(FONT, 11, "bold")).pack(side="left", padx=8)

        # status
        fr = frame("status")
        self.status_var = tk.StringVar(value="Ready")
        self.status_lbl = tk.Label(fr, textvariable=self.status_var, bg=PANEL, fg=BLUE, anchor="w",
                                   font=(FONT, 11, "bold"), wraplength=270, justify="left")
        self.status_lbl.pack(fill="x")

        # complexity / info / stable
        fr = frame("info")
        self.info_title = tk.Label(fr, text="", bg=PANEL, fg=TEXT, font=(FONT, 11, "bold"), anchor="w")
        self.info_title.pack(fill="x")
        self.info_grid = tk.Frame(fr, bg=PANEL)
        self.info_grid.pack(fill="x", pady=(4, 6))
        self.stable_lbl = tk.Label(fr, text="", bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w", justify="left",
                                   wraplength=270)
        self.stable_lbl.pack(fill="x", pady=(0, 6))
        self.mode_note = tk.Label(fr, text="", bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w",
                                  justify="left", wraplength=270)
        self.mode_note.pack(fill="x", pady=(0, 6))

        # export
        fr = frame("export")
        self._lbl(fr, "Export (for your report)")
        self._btn_row(fr, [("Save history…", self.export_history), ("Save picture…", self.save_picture)])

    # ---- CENTRE -----------------------------------------------------------
    def _build_center(self, center):
        head = tk.Frame(center, bg=PANEL)
        head.pack(fill="x", padx=18, pady=(12, 0))
        self.title_var, self.desc_var = tk.StringVar(), tk.StringVar()
        tk.Label(head, textvariable=self.title_var, bg=PANEL, fg=TEXT, font=(FONT, 17, "bold"),
                 anchor="w").pack(fill="x")
        self.desc_lbl = tk.Label(head, textvariable=self.desc_var, bg=PANEL, fg=MUTED, font=(FONT, 10),
                                 anchor="w", justify="left", wraplength=800)
        self.desc_lbl.pack(fill="x", pady=(2, 0))
        center.bind("<Configure>", lambda e: self.desc_lbl.config(wraplength=max(300, e.width - 50)))

        hist = tk.Frame(center, bg=PANEL)
        hist.pack(side="bottom", fill="x", padx=16, pady=(0, 14))
        tk.Label(hist, text="History of comparisons and swaps", bg=PANEL, fg=TEXT,
                 font=(FONT, 11, "bold"), anchor="w").pack(fill="x", pady=(0, 4))
        holder = tk.Frame(hist, bg=PANEL_DARK)
        holder.pack(fill="x")
        scroll = tk.Scrollbar(holder)
        scroll.pack(side="right", fill="y")
        self.history = tk.Text(holder, bg=PANEL_DARK, fg=TEXT, relief="flat", font=(MONO, 10),
                               wrap="word", state="disabled", yscrollcommand=scroll.set,
                               padx=10, pady=6, highlightthickness=0, height=8)
        self.history.pack(side="left", fill="x", expand=True)
        scroll.config(command=self.history.yview)
        for tag, color in (("compare", YELLOW), ("swap", RED), ("write", PURPLE), ("info", DONE),
                           ("split", ORANGE), ("plain", TEXT)):
            self.history.tag_config(tag, foreground=color)
        self.history.tag_config("cur", background=DIM)

        self.legend = tk.Frame(center, bg=PANEL)
        self.legend.pack(side="bottom", pady=(0, 4))

        prog = tk.Frame(center, bg=PANEL)
        prog.pack(side="bottom", fill="x", padx=18, pady=(2, 4))
        self.prog = tk.Canvas(prog, height=12, bg=INPUT, highlightthickness=0)
        self.prog.pack(side="left", fill="x", expand=True)
        self.prog_var = tk.StringVar()
        tk.Label(prog, textvariable=self.prog_var, bg=PANEL, fg=MUTED, font=(FONT, 9), width=24,
                 anchor="e").pack(side="right", padx=(8, 0))
        self.prog_frac = 0.0
        self.prog.bind("<Configure>", lambda e: self._draw_progress())
        self.prog_row = prog

        self.narr_var = tk.StringVar()
        self.narr_lbl = tk.Label(center, textvariable=self.narr_var, bg=PANEL, fg=TEXT, font=(FONT, 12, "bold"),
                                 wraplength=1000)
        self.narr_lbl.pack(side="bottom", pady=(2, 2))

        self.viz = tk.Frame(center, bg=PANEL)
        self.viz.pack(fill="both", expand=True, padx=16, pady=(6, 0))
        self.canvas_row = tk.Frame(self.viz, bg=PANEL)
        self.canvas_row.pack(fill="both", expand=True)
        self.pseudo_frame = tk.Frame(self.canvas_row, bg=PANEL_DARK, width=330)
        self.pseudo_frame.pack_propagate(False)
        tk.Label(self.pseudo_frame, text="PSEUDOCODE", bg=PANEL_DARK, fg=ORANGE, font=(FONT, 9, "bold"),
                 anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        self.pseudo = tk.Text(self.pseudo_frame, bg=PANEL_DARK, fg=TEXT, font=(MONO, 10), relief="flat",
                              wrap="word", width=36, height=14, padx=8, pady=2, highlightthickness=0,
                              state="disabled", cursor="arrow")
        self.pseudo.pack(fill="both", expand=True, padx=4)
        self.pseudo.tag_config("main", background=YELLOW, foreground=ON_YELLOW)
        self.pseudo.tag_config("extra", background=DIM)
        self.canvas = tk.Canvas(self.canvas_row, bg=PANEL, highlightthickness=0, height=360)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._redraw())
        self.race_view = race.RaceView(self.viz)

    # ---- RIGHT ------------------------------------------------------------
    def _build_right(self, parent):
        tk.Label(parent, text="EXPLORE", bg=PANEL, fg=TEXT, font=(FONT, 13, "bold"),
                 anchor="w").pack(fill="x", padx=14, pady=(14, 0))
        tk.Label(parent, text="Click  =  open it\nDouble-click or hold 3 s\n=  view its code", bg=PANEL,
                 fg=MUTED, font=(FONT, 9), justify="left", anchor="w").pack(fill="x", padx=14, pady=(0, 6))
        self.item_btns = {}
        for category, names in catalog.CATEGORIES:
            tk.Label(parent, text=category, bg=PANEL, fg=ORANGE, font=(FONT, 9, "bold"),
                     anchor="w").pack(fill="x", padx=14, pady=(12, 4))
            for name in names:
                b = ItemButton(parent, name, lambda n=name: self.select_item(n),
                               lambda n=name: self.show_code(n), bg=INPUT, fg=TEXT,
                               anchor="w", padx=14, pady=7)
                b.pack(fill="x", padx=12, pady=2)
                self.item_btns[name] = b
        tk.Frame(parent, bg=PANEL, height=14).pack()

    # ============================================================ selection
    def select_item(self, name, force=False):
        if name == self.item and not force:
            return
        self._stop_run()
        self._cancel_compare()
        self.item, self.kind = name, catalog.kind_of(name)
        if self.kind not in ("compare",):
            group = name if self.kind == "ds" else "list"
            if group != self.entry_group:
                self.entry_var.set(DS_DEFAULT[name] if self.kind == "ds" else DEFAULT_NUMBERS)
                self.entry_group = group
        self.entry.config(fg=TEXT)
        for n, b in self.item_btns.items():
            b.set_colors(BLUE if n == name else INPUT, "white" if n == name else TEXT)
        self.title_var.set(name)
        self.desc_var.set(catalog.ITEMS[name]["desc"])
        self.val_var.set("" if name == "Graph" else "25")
        self.pc_map = PSEUDO[name][1] if name in PSEUDO else {}
        self._layout_left()
        self._update_info()
        self._set_legend()
        self._show_viz()
        self._build_ops_panel()
        self._build_compare_panel()
        self._build_race_panel()
        self._clear_view()
        self._update_run_ui()

    def _show_viz(self):
        if self.kind == "race":
            self.canvas_row.pack_forget()
            self.race_view.pack(fill="both", expand=True)
        else:
            self.race_view.pack_forget()
            self.canvas_row.pack(fill="both", expand=True)
        if self.kind in ("sort", "search"):
            self.pseudo_frame.pack(side="right", fill="y", padx=(8, 0), before=self.canvas)
            lines = PSEUDO[self.item][0]
            self.pseudo.config(state="normal")
            self.pseudo.delete("1.0", "end")
            for i, line in enumerate(lines):
                self.pseudo.insert("end", f"{i + 1:>2}  {line}\n")
            self.pseudo.config(state="disabled", height=len(lines) + 1)
        else:
            self.pseudo_frame.pack_forget()
        if self.kind == "compare":
            self.prog_row.pack_forget()
        elif not self.prog_row.winfo_ismapped():
            self.prog_row.pack(side="bottom", fill="x", padx=18, pady=(2, 4), before=self.narr_lbl)

    def _layout_left(self):
        order = ["elements", "target", "mode", "ops", "compare", "race", "speed", "ctrl", "stats",
                 "status", "info", "export"]
        visible = {
            "sort": ["elements", "mode", "speed", "ctrl", "stats", "status", "info", "export"],
            "search": ["elements", "target", "mode", "speed", "ctrl", "stats", "status", "info", "export"],
            "ds": ["elements", "ops", "speed", "ctrl", "stats", "status", "info", "export"],
            "compare": ["compare", "status", "export"],
            "race": ["elements", "race", "speed", "ctrl", "status", "export"],
        }[self.kind]
        for name in order:
            self.f[name].pack_forget()
        for name in order:
            if name in visible:
                self.f[name].pack(fill="x", padx=14, pady=(10, 0))
        if self.item == "Graph":
            self.elements_lbl.config(text="Edges (like  A-B, A-C, B-D)")
            self.gen_row.pack_forget()
        else:
            self.elements_lbl.config(text="Initial elements" if self.kind == "ds"
                                     else "Elements (whole numbers 0-999, up to 30)")
            self.gen_row.pack(fill="x", pady=(8, 0), before=self.load_btn)
        self.start_btn.config(text="Run Demo" if self.kind == "ds" else "Start Race" if self.kind == "race" else "Start")
        self._style_toggles()

    def _style_toggles(self):
        for name, b in self.mode_btns.items():
            b.set_colors(BLUE if name == self.mode else INPUT, "white" if name == self.mode else TEXT)
        for name, b in self.speed_btns.items():
            on = SPEED_LEVELS[name] == self.speed_level
            b.set_colors(BLUE if on else INPUT, "white" if on else TEXT)

    def _update_info(self):
        for w in self.info_grid.winfo_children():
            w.destroy()
        info = catalog.ITEMS[self.item]
        self.info_title.config(text="Complexity" if info["kind"] != "ds" else "Operation cost")
        for r, (label, value) in enumerate(info["complexity"]):
            tk.Label(self.info_grid, text=label, bg=PANEL, fg=MUTED, font=(FONT, 10),
                     anchor="w").grid(row=r, column=0, sticky="w", pady=1)
            tk.Label(self.info_grid, text=value, bg=PANEL, fg=GREEN, font=(FONT, 10, "bold"),
                     anchor="w").grid(row=r, column=1, sticky="w", padx=(14, 0), pady=1)
        stable = catalog.STABILITY.get(self.item)
        if stable:
            self.stable_lbl.config(text=("STABLE.  " if stable[0] else "NOT STABLE.  ") + stable[1] + "\n" +
                                   catalog.STABLE_WHY, fg=DONE if stable[0] else ORANGE)
        else:
            self.stable_lbl.config(text="")
        self.mode_note.config(text=(
            "Linked list: every access walks node by node from the head, and a swap exchanges "
            "the data of two nodes." if self.kind in ("sort", "search") and self.mode == "Linked List" else ""))

    def _set_legend(self):
        for w in self.legend.winfo_children():
            w.destroy()
        if self.kind == "compare":
            return
        key = self.item if self.item in LEGENDS else ("race" if self.kind == "race" else
                                                       "ds" if self.kind == "ds" else "bars")
        for color, name in LEGENDS[key]:
            tk.Label(self.legend, text="■", bg=PANEL, fg=color, font=(FONT, 11)).pack(side="left", padx=(10, 2))
            tk.Label(self.legend, text=name, bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="left")

    # ===================================================== pop-up windows
    def _open(self, key, factory):
        win = self.windows.get(key)
        if win is not None:
            try:
                if win.winfo_exists():
                    win.destroy() if key == "code" else (win.lift(), win.focus_force())
                    if key != "code":
                        return win
            except tk.TclError:
                pass
        self.windows[key] = factory()
        return self.windows[key]

    def show_code(self, name):
        if catalog.ITEMS[name]["code"]:
            self._open("code", lambda: windows.CodeWindow(self.root, name))
        else:
            messagebox.showinfo("Code", "This part runs every algorithm; open any of them to see its code.")

    def open_study(self):
        return self._open("study", lambda: study.StudyWindow(self.root, self))

    def open_real_world(self):
        """Smart Campus Manager: every data structure solving one real
        problem, with local SQLite storage and reports."""
        return self._open("real_world", lambda: real_world_ui.RealWorldWindow(self.root))

    def open_help(self):
        return self._open("help", lambda: windows.HelpWindow(self.root))

    def start_tour(self):
        steps = [
            (self.left, "left", "1.  Enter your data here",
             ["Type your own numbers, press Start, and use", "Pause, Previous / Next Step and Stop.",
              "The counters show the work done, and the", "slider changes the speed."]),
            (self.center, "center", "2.  Watch it happen here",
             ["The big area animates every step. Next to it,", "the pseudocode line that is running lights up.",
              "Below, the history lists each comparison and swap."]),
            (self.right, "right", "3.  Pick anything to explore",
             ["Click an item to open it. Double-click, or hold", "for 3 seconds, to see its real source code.",
              "Try Race Mode and Compare Performance too!"]),
            (self.header_btns, "below", "4.  Study, practise, get help",
             ["Study & Quiz has every topic and 79 exam questions.", "Help explains each part of the screen."]),
        ]
        if self.tour is not None:
            self.tour.clear()
        self.tour = windows.Tour(self, steps)

    def toggle_theme(self):
        settings.put("theme", "dark" if IS_LIGHT else "light")
        self._relaunch()

    def _relaunch(self):
        """Colours are chosen when the program starts, so we simply start it again."""
        try:
            subprocess.Popen([sys.executable, os.path.abspath(sys.argv[0])])
            self.root.destroy()
        except Exception as err:
            messagebox.showinfo("Theme", f"The theme was saved. Please start the program again.\n({err})")

    def toggle_sound(self):
        self.sound.toggle()
        self._sound_label()
        self.sound.play("found")

    def _sound_label(self):
        self.sound_btn.config(text="Sound: ON" if self.sound.enabled else "Sound: OFF")

    # ===================================================== DS operation panel
    def _build_ops_panel(self):
        for w in self.ops_inner.winfo_children():
            w.destroy()
        self.op_buttons = []
        if self.kind != "ds":
            return
        ops = animations.OPS[self.item]
        needs = {n for _, _, nd in ops for n in nd}
        self._lbl(self.ops_inner, "Operations")
        fields = tk.Frame(self.ops_inner, bg=PANEL)
        fields.pack(fill="x")
        col = 0
        if needs & {"value", "text"}:
            label = {"Graph": "Edge A-G / start", "Hash Table": "Key"}.get(self.item, "Value")
            box = tk.Frame(fields, bg=PANEL)
            box.grid(row=0, column=col, sticky="ew", padx=(0, 4))
            self._lbl(box, label)
            self._entry(box, self.val_var)
            col += 1
        if "index" in needs:
            box = tk.Frame(fields, bg=PANEL)
            box.grid(row=0, column=col, sticky="ew", padx=(4, 0))
            self._lbl(box, "Index / position")
            self._entry(box, self.idx_var)
            col += 1
        for i in range(max(col, 1)):
            fields.columnconfigure(i, weight=1, uniform="f")
        grid = tk.Frame(self.ops_inner, bg=PANEL)
        grid.pack(fill="x", pady=(8, 0))
        for i, (text, func, nd) in enumerate(ops):
            grid.columnconfigure(i % 2, weight=1, uniform="o")
            b = FlatButton(grid, text, lambda f=func, n=nd, t=text: self._do_op(t, f, n), bg=INPUT, fg=TEXT, pady=7)
            b.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
            self.op_buttons.append(b)

    def _int(self, text, what):
        try:
            return int(text.strip())
        except ValueError:
            raise ValueError(f"{what} must be a whole number (you typed '{text.strip()}').")

    def _do_op(self, label, func, needs):
        if self.running:
            return
        try:
            args = []
            for need in needs:
                if need == "value":
                    args.append(self._int(self.val_var.get(), "Value"))
                elif need == "index":
                    args.append(self._int(self.idx_var.get(), "Index"))
                else:
                    args.append(self.val_var.get())
        except ValueError as err:
            messagebox.showerror("Check your input", str(err))
            return
        self._start_gen(lambda m: func(m, *args))

    # ============================================================ compare panel
    def _chip_row(self, parent, options, selected, on_click, multi=False, columns=2):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=2)
        for i, opt in enumerate(options):
            row.columnconfigure(i % columns, weight=1, uniform="c")
            on = (opt in selected) if multi else (opt == selected)
            b = FlatButton(row, opt, lambda o=opt: on_click(o), bg=BLUE if on else INPUT,
                           fg="white" if on else TEXT, pady=5, font=(FONT, 9))
            b.grid(row=i // columns, column=i % columns, sticky="ew", padx=2, pady=2)

    def _build_compare_panel(self):
        for w in self.cmp_inner.winfo_children():
            w.destroy()
        if self.kind != "compare":
            return
        st, p = self.cmp, self.cmp_inner
        self._lbl(p, "What to compare")
        self._chip_row(p, ["Sorting", "Searching"], st["group"], self._cmp_set_group)
        self._lbl(p, "Algorithms (click to add / remove)").pack_configure(pady=(10, 3))
        names = SORT_NAMES if st["group"] == "Sorting" else SEARCH_NAMES
        self._chip_row(p, names, st["algos"], self._cmp_toggle_algo, multi=True)
        self._lbl(p, "Input data").pack_configure(pady=(10, 3))
        cases = analysis.SORT_CASES if st["group"] == "Sorting" else analysis.SEARCH_CASES
        self._chip_row(p, cases, st["case"], self._cmp_set_case, columns=1)
        self._lbl(p, "Show on the chart").pack_configure(pady=(10, 3))
        self._chip_row(p, analysis.METRICS, st["metric"], self._cmp_set_metric, columns=1)
        self._chip_row(p, ["Log scale (y axis)"], ["Log scale (y axis)"] if st["log"] else [],
                       self._cmp_toggle_log, multi=True, columns=1)
        FlatButton(p, "Run Comparison", self._run_compare, bg=BLUE, fg="white",
                   font=(FONT, 11, "bold"), pady=9).pack(fill="x", pady=(12, 3), padx=2)
        FlatButton(p, "Clear results", self._cmp_clear, pady=6).pack(fill="x", pady=3, padx=2)
        n_note = ("Sizes tested: " + ", ".join(map(str, analysis.SORT_SIZES if st["group"] == "Sorting"
                                                  else analysis.SEARCH_SIZES)))
        tk.Label(p, text=n_note, bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w", wraplength=270,
                 justify="left").pack(fill="x", pady=(6, 0))

    def _cmp_set_group(self, group):
        self.cmp["group"] = group
        self.cmp["algos"] = ({"Bubble Sort", "Selection Sort", "Merge Sort", "Quick Sort"}
                             if group == "Sorting" else set(SEARCH_NAMES))
        self.cmp["case"] = analysis.SORT_CASES[0] if group == "Sorting" else analysis.SEARCH_CASES[0]
        if group == "Searching" and self.cmp["metric"] == "Data moves":
            self.cmp["metric"] = "Comparisons"
        self._build_compare_panel()
        self._refresh_chart()

    def _cmp_toggle_algo(self, name):
        self.cmp["algos"] ^= {name}
        self._build_compare_panel()
        self._refresh_chart()

    def _cmp_set_case(self, case):
        self.cmp["case"] = case
        self._build_compare_panel()
        self._refresh_chart()

    def _cmp_set_metric(self, metric):
        self.cmp["metric"] = metric
        self._build_compare_panel()
        self._refresh_chart()

    def _cmp_toggle_log(self, _):
        self.cmp["log"] = not self.cmp["log"]
        self._build_compare_panel()
        self._refresh_chart()

    def _cmp_clear(self):
        self._cancel_compare()
        self.cmp_results.clear()
        self.status_var.set("Results cleared")
        self._refresh_chart()

    def _cancel_compare(self):
        self.cmp_jobs = []
        self.cmp_busy = False
        if self.after_id is not None and self.kind == "compare":
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _cmp_algos(self):
        names = SORT_NAMES if self.cmp["group"] == "Sorting" else SEARCH_NAMES
        return [n for n in names if n in self.cmp["algos"]]

    def _cmp_sizes(self):
        return analysis.SORT_SIZES if self.cmp["group"] == "Sorting" else analysis.SEARCH_SIZES

    def _run_compare(self):
        if self.cmp_busy:
            return
        st = self.cmp
        if not st["algos"]:
            messagebox.showinfo("Compare", "Pick at least one algorithm.")
            return
        jobs = [(a, n) for a in self._cmp_algos() for n in self._cmp_sizes()
                if (st["group"], st["case"], a, n) not in self.cmp_results]
        if not jobs:
            self.status_var.set("Everything selected is already measured.")
            self._refresh_chart()
            return
        self.cmp_jobs, self.cmp_total, self.cmp_busy = jobs, len(jobs), True
        self._cmp_step()

    def _cmp_step(self):
        if not self.cmp_busy:
            return
        st = self.cmp
        if not self.cmp_jobs:
            self.cmp_busy = False
            self.status_var.set("Comparison finished ✓")
            self._set_progress(1.0, "done")
            self._refresh_chart()
            self.sound.play("done")
            return
        name, n = self.cmp_jobs.pop(0)
        self.cmp_results[(st["group"], st["case"], name, n)] = analysis.measure(
            st["group"], name, st["case"], n)
        done = self.cmp_total - len(self.cmp_jobs)
        self.status_var.set(f"Measuring {done} / {self.cmp_total}:  {name}, n = {n}")
        self._refresh_chart()
        self.root.update_idletasks()
        self.after_id = self.root.after(5, self._cmp_step)

    def _chart_series(self):
        st = self.cmp
        index = {"Comparisons": 0, "Data moves": 1, "Time (ms)": 2}[st["metric"]]
        series = []
        for name in self._cmp_algos():
            pts = [(n, self.cmp_results[(st["group"], st["case"], name, n)][index])
                   for n in self._cmp_sizes() if (st["group"], st["case"], name, n) in self.cmp_results]
            if pts:
                series.append((name, views.CHART_COLORS[ALL_NAMES.index(name) % len(views.CHART_COLORS)], pts))
        return series

    def _refresh_chart(self):
        if self.kind != "compare":
            return
        st = self.cmp
        self.chart = {"title": f"{st['metric']} vs number of elements   ({st['case']})",
                      "ylabel": st["metric"], "series": self._chart_series(), "log": st["log"]}
        self._redraw()
        self._compare_report()

    def _compare_report(self):
        st = self.cmp
        index = {"Comparisons": 0, "Data moves": 1, "Time (ms)": 2}[st["metric"]]
        sizes = self._cmp_sizes()
        self._clear_history()
        self._log(f"{st['metric']}  -  {st['case']}", "info")
        self._log("{:<16}".format("n =") + "".join(f"{n:>10}" for n in sizes), "plain")
        for name in self._cmp_algos():
            cells = []
            for n in sizes:
                r = self.cmp_results.get((st["group"], st["case"], name, n))
                cells.append("-" if r is None else (f"{r[index]:.3f}" if index == 2 else f"{r[index]:.0f}"))
            self._log("{:<16}".format(name) + "".join(f"{c:>10}" for c in cells), "write")
        self._log("", "plain")
        self._log("Theory (best / average / worst / space):", "info")
        for name in self._cmp_algos():
            vals = dict(catalog.ITEMS[name]["complexity"])
            self._log(f"  {name:<15} {vals['Best case']}  /  {vals['Average case']}  /  "
                      f"{vals['Worst case']}  /  {vals['Space']}", "plain")
        self.history.see("1.0")

    # ============================================================== race mode
    def _build_race_panel(self):
        for w in self.race_inner.winfo_children():
            w.destroy()
        if self.kind != "race":
            return
        p = self.race_inner
        self._lbl(p, "Pick 2 to 4 racers (click to add / remove)")
        self._chip_row(p, SORT_NAMES, self.race_names, self._race_toggle, multi=True)
        tk.Label(p, text="All racers sort the SAME numbers. Every tick each racer does one step "
                         "(a comparison, swap or write); the fewest steps wins.", bg=PANEL, fg=MUTED,
                 font=(FONT, 9), anchor="w", justify="left", wraplength=270).pack(fill="x", pady=(8, 0))

    def _race_toggle(self, name):
        if self.running:
            return
        if name in self.race_names:
            if len(self.race_names) <= 2:
                messagebox.showinfo("Race", "A race needs at least 2 racers.")
                return
            self.race_names.remove(name)
        else:
            if len(self.race_names) >= 4:
                messagebox.showinfo("Race", "At most 4 racers fit on the screen. Remove one first.")
                return
            self.race_names.append(name)
        self.race_names.sort(key=SORT_NAMES.index)
        self._build_race_panel()
        self._clear_view()

    def _setup_race(self, values):
        self.race_view.setup(self.race_names, values)
        self.race_rows = []
        self._set_progress(0.0, "")

    def _begin_race(self):
        try:
            values = self._parse_numbers(self.entry_var.get(), 2, 30)
        except ValueError as err:
            messagebox.showerror("Check your input", str(err))
            return False
        self.preview = values
        self._reset_stats()
        self._setup_race(values)
        self.running, self.paused, self.is_ds_run = True, False, False
        self._update_run_ui()
        self.status_lbl.config(fg=BLUE)
        self.status_var.set("Racing ...")
        self._log(f"Race: {', '.join(self.race_names)}   on   {values}", "info")
        self._log("Every tick each racer does one step (comparison, swap or write).", "plain")
        return True

    def _race_tick(self):
        finished = self.race_view.advance()
        self._set_progress(self.race_view.progress(), f"tick {self.race_view.tick}")
        if finished:
            self._finish_race()

    def _finish_race(self):
        self.running = self.paused = False
        self._update_run_ui()
        self.race_rows = self.race_view.results()
        for row in self.race_rows:
            self._log(f"{row['rank']}.  {row['algorithm']:<15} {row['steps']:>5} steps   "
                      f"{row['comparisons']:>5} comparisons   {row['swaps']:>5} swaps   {row['writes']:>5} writes",
                      "write" if row["rank"] != 1 else "info")
            self.records.append({"step": row["rank"], "type": "race", "text": row["algorithm"],
                                 "array": f"steps={row['steps']} comparisons={row['comparisons']} "
                                          f"swaps={row['swaps']} writes={row['writes']}"})
        winner = self.race_rows[0]["algorithm"]
        self.status_var.set(f"Winner: {winner}")
        self.narr_var.set(f"{winner} wins the race!")
        self._set_progress(1.0, "finished")
        self.sound.play("done")

    # ============================================================== input
    def _parse_numbers(self, text, minimum, maximum):
        parts = [p for p in re.split(r"[,\s;]+", text.strip()) if p]
        values = []
        for p in parts:
            if not re.fullmatch(r"[0-9]+", p) or int(p) > 999:
                raise ValueError(f"'{p}' is not valid. Use whole numbers from 0 to 999.")
            values.append(int(p))
        if len(values) < minimum:
            raise ValueError(f"Please enter at least {minimum} number(s).")
        if len(values) > maximum:
            raise ValueError(f"Please enter at most {maximum} numbers for this view.")
        return values

    def _build_model(self, text):
        item = self.item
        if item == "Graph":
            g = Graph()
            for part in re.split(r"[,;\n]+", text):
                part = part.strip()
                if not part:
                    continue
                m = re.fullmatch(r"([A-Za-z0-9]{1,3})\s*-\s*([A-Za-z0-9]{1,3})", part)
                if not m or m.group(1) == m.group(2):
                    raise ValueError(f"'{part}' is not an edge. Use the form  A-B")
                g.add_edge(m.group(1), m.group(2))
            if not g.adj:
                raise ValueError("Enter at least one edge, for example  A-B")
            if len(g.adj) > animations.MAX_VERTICES:
                raise ValueError(f"At most {animations.MAX_VERTICES} vertices for this demo.")
            return g
        values = self._parse_numbers(text, 0, DS_LIMIT[item])
        if item == "Array":
            return list(values)
        if item == "Linked List":
            return LinkedList(values)
        if item == "Doubly Linked List":
            return DoublyLinkedList(values)
        if item == "Circular Linked List":
            return CircularLinkedList(values)
        if item == "Stack":
            s = Stack()
            for v in values:
                s.push(v)
            return s
        if item == "Queue":
            q = Queue()
            for v in values:
                q.enqueue(v)
            return q
        if item == "Deque":
            d = Deque()
            for v in values:
                d.push_back(v)
            return d
        if item == "Priority Queue":
            pq = PriorityQueue()
            for v in values:
                pq.insert(v)
            return pq
        if item == "Hash Table":
            t = HashTable(10, getattr(self.model, "mode", "Chaining") if isinstance(self.model, HashTable)
                          else "Chaining")
            for v in values:
                t.insert(v)
            return t
        tree = AVL() if item == "AVL Tree" else BST()
        for v in values:
            tree.insert(v)
        return tree

    def _on_entry(self, _event=None):
        if self.running or self.kind == "compare":
            return
        try:
            self._load_from_entry()
        except ValueError as err:
            self.entry.config(fg="#ff8a80")
            self.status_var.set(str(err))
            return
        self.entry.config(fg=TEXT)
        self._clear_view()

    def _load_from_entry(self):
        text = self.entry_var.get()
        if self.kind == "ds":
            self.model = self._build_model(text)
        else:
            self.preview = self._parse_numbers(text, 1, 30)

    def generate(self, how):
        if self.kind == "compare":
            return
        self._stop_run()
        limit = DS_LIMIT.get(self.item, 30)
        try:
            current = self._parse_numbers(self.entry_var.get(), 1, limit)
        except ValueError:
            current = []
        if how == "random":
            count = len(current) if 2 <= len(current) <= limit else min(13, limit)
            values = random.sample(range(5, 100), count)
        else:
            values = sorted(current or random.sample(range(5, 100), min(13, limit)), reverse=(how == "reversed"))
        self.entry_var.set(",".join(map(str, values)))
        self._on_entry()

    def load_file(self, path=None):
        """Read numbers (or, for a graph, edges) from a .txt / .csv file."""
        if self.kind == "compare":
            return
        path = path or filedialog.askopenfilename(
            title="Choose a text or CSV file", filetypes=[("Text / CSV", "*.txt *.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except OSError as err:
            messagebox.showerror("Load file", f"The file could not be read:\n{err}")
            return
        self._stop_run()
        if self.item == "Graph":
            edges = re.findall(r"[A-Za-z0-9]{1,3}\s*-\s*[A-Za-z0-9]{1,3}", content)
            if not edges:
                messagebox.showinfo("Load file", "No edges like  A-B  were found in this file.")
                return
            self.entry_var.set(", ".join(edges))
            self._on_entry()
            return
        found = [int(x) for x in re.findall(r"\d+", content)]
        good = [x for x in found if x <= 999]
        limit = DS_LIMIT.get(self.item, 30)
        notes = []
        if len(good) < len(found):
            notes.append(f"{len(found) - len(good)} number(s) bigger than 999 were skipped.")
        if len(good) > limit:
            notes.append(f"Only the first {limit} numbers fit in this view; {len(good) - limit} were left out.")
            good = good[:limit]
        if not good:
            messagebox.showinfo("Load file", "No numbers between 0 and 999 were found in this file.")
            return
        self.entry_var.set(",".join(map(str, good)))
        self._on_entry()
        if notes:
            messagebox.showinfo("Load file", "\n".join(notes))

    def set_mode(self, mode):
        self._stop_run()
        self.mode = mode
        self._style_toggles()
        self._update_info()
        self._clear_view()

    def set_speed(self, speed):
        self.speed = speed
        self.speed_level = SPEED_LEVELS[speed]
        self.slider.set(self.speed_level)
        self._style_toggles()

    def _on_slider(self, value):
        self.speed_level = int(float(value))
        self._style_toggles()

    def _delay(self):
        return level_to_delay(self.speed_level)

    # ============================================================== state
    def _new_view_state(self):
        self.vs = {"hl": {}, "dim": set(), "fixed": set(), "labels": {}}
        self.mt = None
        self.hl = {}
        self.pc = {"main": None, "extra": set()}

    def _clear_view(self):
        """Back to the un-run picture of whatever is selected."""
        self._cancel_after()
        self._new_view_state()
        self.data = None
        self.snaps, self.view_idx = [], None
        self._reset_stats(clear_history=self.kind != "compare")
        self.narr_var.set("")
        self._set_progress(0.0, "")
        self._show_pc(self.pc)
        if self.kind == "compare":
            self._refresh_chart()
            self.status_var.set("Pick what to compare, then press Run Comparison")
            return
        self.status_lbl.config(fg=BLUE)
        try:
            if self.kind == "race":
                values = self._parse_numbers(self.entry_var.get(), 2, 30)
                self.preview = values
                self._setup_race(values)
            else:
                self._load_from_entry()
            self.status_var.set("Ready")
        except ValueError as err:
            if self.kind == "ds":
                self.model = self._build_model(DS_DEFAULT[self.item])
            self.status_var.set(str(err))
        if self.kind == "ds":
            self._push_snapshot()
        self._redraw()
        self._update_run_ui()

    def _reset_stats(self, clear_history=True):
        self.comparisons = self.swaps = self.writes = self.step_no = self.run_step = 0
        self._update_stats()
        self.stat_vars["Execution time"].set("—")
        if clear_history:
            self._clear_history()

    def _update_stats(self):
        self.stat_vars["Comparisons"].set(str(self.comparisons))
        self.stat_vars["Swaps"].set(str(self.swaps))
        self.stat_vars["Writes (moves)"].set(str(self.writes))
        self.stat_vars["Steps"].set(str(self.step_no))

    def _clear_history(self):
        self.history.config(state="normal")
        self.history.delete("1.0", "end")
        self.history.config(state="disabled")
        self.records = []

    def _log(self, text, tag, step=None, arr=None):
        self.history.config(state="normal")
        self.history.insert("end", text + "\n", tag)
        self.history.see("end")
        self.history.config(state="disabled")
        self.records.append({"step": step if step is not None else "", "type": tag, "text": text,
                             "array": arr if arr is not None else ""})

    def _last_line(self):
        return int(self.history.index("end-1c").split(".")[0]) - 1

    def _mark_history(self, line):
        self.history.tag_remove("cur", "1.0", "end")
        if line and line >= 1:
            self.history.tag_add("cur", f"{line}.0", f"{line}.end+1c")
            self.history.see(f"{line}.0")

    def _values(self):
        if self.data is None:
            return list(self.preview)
        return self.data.to_list() if isinstance(self.data, LinkedList) else list(self.data)

    def _update_run_ui(self):
        running, compare = self.running, self.kind == "compare"
        racing = self.kind == "race"
        self.start_btn.set_enabled(not running and not compare)
        self.pause_btn.set_enabled(running)
        self.pause_btn.config(text="Resume" if (running and self.paused) else "Pause")
        self.stop_btn.set_enabled(running)
        can_back = (not compare and not racing and len(self.snaps) > 1
                    and (self.view_idx is None or self.view_idx > 0))
        self.prev_btn.set_enabled(can_back)
        self.step_btn.set_enabled(not compare)
        self.entry.config(state="disabled" if running else "normal")
        for b in self.op_buttons:
            b.set_enabled(not running)

    # ======================================================= progress / pseudo
    def _draw_progress(self):
        c = self.prog
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w > 4 and self.prog_frac > 0:
            c.create_rectangle(0, 0, w * min(self.prog_frac, 1.0), h, fill=BLUE, outline="")

    def _set_progress(self, frac, label=""):
        self.prog_frac = frac
        self.prog_var.set(f"{int(frac * 100)}%   {label}".strip() if frac > 0 else "")
        self._draw_progress()

    def _show_pc(self, pc):
        t = self.pseudo
        t.tag_remove("main", "1.0", "end")
        t.tag_remove("extra", "1.0", "end")
        for line in pc.get("extra", ()):
            t.tag_add("extra", f"{line + 1}.0", f"{line + 1}.end+1c")
        if pc.get("main") is not None:
            t.tag_add("main", f"{pc['main'] + 1}.0", f"{pc['main'] + 1}.end+1c")
            t.see(f"{pc['main'] + 1}.0")

    # ============================================================== snapshots
    def _push_snapshot(self):
        """Remember what the screen looks like now, so Previous Step can come back to it."""
        snap = {"stats": (self.comparisons, self.swaps, self.writes, self.step_no),
                "narr": self.narr_var.get(), "status": self.status_var.get(), "line": self._last_line(),
                "pc": {"main": self.pc["main"], "extra": set(self.pc["extra"])},
                "prog": self.prog_frac, "prog_text": self.prog_var.get()}
        if self.kind == "ds":
            snap["model"], snap["hl"] = copy.deepcopy((self.model, self.hl))
        else:
            snap["vals"] = self._values()
            snap["vs"] = copy.deepcopy(self.vs)
            snap["mt"] = copy.deepcopy(self.mt)
        self.snaps.append(snap)
        if len(self.snaps) > SNAPSHOT_LIMIT:
            self.snaps.pop(0)
            if self.view_idx is not None:
                self.view_idx = max(0, self.view_idx - 1)

    def _go_live(self):
        """Leave the 'looking at the past' view and show the current state again."""
        if self.view_idx is None:
            return
        self.view_idx = None
        self._update_stats()
        self._mark_history(self._last_line())
        self._show_pc(self.pc)
        self._set_progress(self.prog_frac, "")
        self._redraw()
        self._update_run_ui()

    def _show_snapshot(self):
        snap = self.snaps[self.view_idx]
        c, s, w, st = snap["stats"]
        self.stat_vars["Comparisons"].set(str(c))
        self.stat_vars["Swaps"].set(str(s))
        self.stat_vars["Writes (moves)"].set(str(w))
        self.stat_vars["Steps"].set(str(st))
        self.narr_var.set(snap["narr"])
        self.status_var.set(f"Looking back: step {self.view_idx} of {len(self.snaps) - 1}")
        self._mark_history(snap["line"])
        self._show_pc(snap["pc"])
        self.prog_frac = snap["prog"]
        self._draw_progress()
        self.prog_var.set(snap["prog_text"])
        self._redraw()
        self._update_run_ui()

    def prev_step(self):
        """Go back one step (the animation is paused)."""
        if self.kind in ("compare", "race") or len(self.snaps) < 2:
            return
        if self.running and not self.paused:
            self.paused = True
            self._cancel_after()
            self._update_run_ui()
        current = self.view_idx if self.view_idx is not None else len(self.snaps) - 1
        if current <= 0:
            return
        self.view_idx = current - 1
        self._show_snapshot()

    # ============================================================= drawing
    def _redraw(self):
        c = self.canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 80 or h < 80:
            return
        snap = self.snaps[self.view_idx] if (self.view_idx is not None and self.snaps) else None
        if self.kind == "compare":
            views.draw_chart(c, w, h, self.chart)
        elif self.kind == "ds":
            model = snap["model"] if snap else self.model
            hl = snap["hl"] if snap else self.hl
            if model is not None:
                DS_DRAW[self.item](c, w, h, model, hl)
        elif self.kind == "race":
            pass
        else:
            vals = snap["vals"] if snap else self._values()
            vs = snap["vs"] if snap else self.vs
            mt = snap["mt"] if snap else self.mt
            if self.item == "Merge Sort" and mt is not None:
                views.draw_merge_tree(c, w, h, mt, self.mode == "Linked List")
            elif self.mode == "Linked List":
                views.draw_chain(c, w, h, vals, vs)
            elif self.kind == "search":
                views.draw_cells(c, w, h, vals, vs)
            else:
                views.draw_bars(c, w, h, vals, vs)

    # ============================================================== running
    def _cancel_after(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _stop_run(self, drain=False):
        """Stop whatever is running. drain=True lets a data-structure operation finish
        instantly so the structure is never left half-changed."""
        self._cancel_after()
        gen, was_ds = self.gen, self.is_ds_run
        self.gen = None
        self.running = self.paused = False
        if gen is not None:
            if drain and was_ds:
                for _ in gen:
                    pass
            else:
                gen.close()
        self._update_run_ui()

    def _count_steps(self, factory):
        """How many frames will this data-structure operation produce? (for the progress bar)"""
        try:
            return max(1, sum(1 for _ in factory(copy.deepcopy(self.model))))
        except Exception:
            return 1

    def _start_gen(self, factory):
        """Run a data-structure operation: factory(model) -> generator of frames."""
        self._cancel_after()
        self._go_live()
        self.total_steps, self.run_step = self._count_steps(factory), 0
        if not self.snaps:
            self._push_snapshot()
        self.gen, self.is_ds_run = factory(self.model), True
        self.running, self.paused = True, False
        self.status_lbl.config(fg=BLUE)
        self.status_var.set("Running ...")
        self._set_progress(0.0, "")
        self._update_run_ui()
        self._tick()

    def _measure(self, func, values, target):
        """(execution time, number of steps) of the algorithm alone: no animation delays, best of several runs."""
        def once():
            data = LinkedList(values) if self.mode == "Linked List" else list(values)
            gen = func(data) if target is None else func(data, target)
            steps = 0
            start = time.perf_counter()
            for ev in gen:
                if ev[0] not in META_EVENTS:
                    steps += 1
            return time.perf_counter() - start, steps

        best, steps = once()
        for _ in range(0 if best > 0.005 else min(100, max(1, int(0.02 / max(best, 1e-6))))):
            best = min(best, once()[0])
        return best, steps

    def _new_merge_state(self, values):
        def depth(lo, hi, d):
            if lo >= hi:
                return d
            mid = (lo + hi) // 2
            return max(depth(lo, mid, d + 1), depth(mid + 1, hi, d + 1))

        n = len(values)
        return {"n": n, "nodes": {(0, n - 1, 0): list(values)}, "maxd": depth(0, n - 1, 0),
                "phase": "DIVIDE: split every part in half until single elements remain",
                "cmp": None, "wr": None, "active": None, "final": {}, "mdepth": 0}

    def _begin_run(self):
        """Prepare a sort / search run. Returns False when the input is bad."""
        search = self.kind == "search"
        try:
            values = self._parse_numbers(self.entry_var.get(), 1 if search else 2, 30)
            target = None
            if search:
                try:
                    target = int(self.target_var.get().strip())
                except ValueError:
                    raise ValueError("The target must be a whole number.")
        except ValueError as err:
            messagebox.showerror("Check your input", str(err))
            return False
        self.entry.config(fg=TEXT)
        note = None
        if self.item == "Binary Search" and values != sorted(values):
            values = sorted(values)
            note = f"Binary Search needs SORTED data, so the input was sorted first: {values}"
        self.preview, self.target = values, target
        self.data = LinkedList(values) if self.mode == "Linked List" else list(values)
        self._new_view_state()
        self.mt = self._new_merge_state(values) if self.item == "Merge Sort" else None
        self._reset_stats()
        self.snaps, self.view_idx = [], None
        func = SEARCHES.get(self.item) or ALGORITHMS[self.item]
        elapsed, self.total_steps = self._measure(func, values, target)
        self.total_steps = max(1, self.total_steps)
        self.stat_vars["Execution time"].set(fmt_time(elapsed))
        self.gen = func(self.data, target) if search else func(self.data)
        self.is_ds_run = False
        self.running, self.paused = True, False
        self.status_lbl.config(fg=BLUE)
        self.status_var.set(f"{self.item} running ...")
        what = f"{self.item} on a {self.mode}: {values}" + (f"   target = {target}" if search else "")
        self._log("Started " + what, "info")
        if note:
            self._log(note, "info")
        self._set_progress(0.0, "")
        self._push_snapshot()
        self._update_run_ui()
        self._redraw()
        return True

    def _begin_demo(self):
        """Start button on a data-structure item: run an automatic demo."""
        self._log(f"--- {self.item} demo ---", "info")
        self._start_gen(lambda m: animations.DEMOS[self.item](m))

    def start(self):
        if self.kind == "compare":
            return
        if self.running:
            if self.paused:
                self._resume()
            return
        self._cancel_after()
        self._go_live()
        if self.kind == "ds":
            self._begin_demo()
        elif self.kind == "race":
            if self._begin_race():
                self._tick()
        elif self._begin_run():
            self._tick()

    def pause(self):
        if not self.running:
            return
        if self.paused:
            self._resume()
        else:
            self.paused = True
            self._cancel_after()
            self.status_var.set("Paused")
            self._update_run_ui()

    def _resume(self):
        self._go_live()
        self.paused = False
        self.status_var.set("Racing ..." if self.kind == "race" else "Running ...")
        self._update_run_ui()
        self._tick()

    def step(self):
        """Next step: forward through remembered steps, or run one new step."""
        if self.kind == "compare":
            return
        if self.view_idx is not None:                       # we are looking at the past
            if self.view_idx < len(self.snaps) - 2:
                self.view_idx += 1
                self._show_snapshot()
                return
            self._go_live()
            self.status_var.set("Paused (step mode)" if self.running else self.status_var.get())
            return
        if not self.running:
            self._cancel_after()
            if self.kind == "ds":
                self._log(f"--- {self.item} demo (step by step) ---", "info")
                factory = lambda m: animations.DEMOS[self.item](m)
                self.total_steps, self.run_step = self._count_steps(factory), 0
                if not self.snaps:
                    self._push_snapshot()
                self.gen, self.is_ds_run = factory(self.model), True
                self.running = True
            elif self.kind == "race":
                if not self._begin_race():
                    return
            elif not self._begin_run():
                return
        self.paused = True
        self._cancel_after()
        self.status_var.set("Paused (step mode)")
        self._update_run_ui()
        if self.kind == "race":
            self._race_tick()
        else:
            self._advance()

    def stop(self):
        if not self.running:
            return
        self._stop_run(drain=True)
        self.status_var.set("Stopped")
        self._redraw()
        self._update_run_ui()

    def reset(self):
        if self.kind == "compare":
            self._cmp_clear()
            return
        self._stop_run()
        try:
            self._load_from_entry() if self.kind != "race" else None
        except ValueError as err:
            messagebox.showerror("Check your input", str(err))
            return
        self.entry.config(fg=TEXT)
        self._clear_view()

    def _tick(self):
        self.after_id = None
        if not self.running or self.paused:
            return
        if self.kind == "race":
            self._race_tick()
        else:
            self._advance()
        if self.running and not self.paused:
            self.after_id = self.root.after(self._delay(), self._tick)

    def _advance(self):
        extra = set()
        while True:
            try:
                event = next(self.gen)
            except StopIteration:
                self._finish()
                return
            if event[0] in META_EVENTS:
                self._apply_meta(event)
                line = self.pc_map.get(event[0])
                if line is not None:
                    extra.add(line)
                continue
            break
        self._apply(event)
        self.run_step += 1
        self.pc = {"main": self.pc_map.get(event[0]) if event[0] != "ds" else None, "extra": extra}
        self._show_pc(self.pc)
        self._set_progress(min(self.run_step / self.total_steps, 1.0), f"step {self.run_step} of {self.total_steps}")
        self._push_snapshot()
        self._mark_history(self._last_line())
        self._update_run_ui()

    # ------------------------------------------------------------ events
    def _apply_meta(self, ev):
        kind, vs, n = ev[0], self.vs, len(self._values())
        if kind == "fixed":
            vs["fixed"].add(ev[1])
        elif kind == "range":
            _, lo, hi, pivot = ev
            vs["dim"] = {k for k in range(n) if k < lo or k > hi}
            vs["labels"] = {pivot: "pivot"}
        elif kind == "bs_range":
            _, low, mid, high = ev
            vs["dim"] = {k for k in range(n) if k < low or k > high}
            labels = {}
            for idx, text in ((low, "L"), (mid, "M"), (high, "H")):
                labels[idx] = f"{labels[idx]}/{text}" if idx in labels else text
            vs["labels"] = labels
        elif kind == "merge_end" and self.mt:
            self.mt["active"] = self.mt["wr"] = self.mt["cmp"] = None

    def _apply(self, ev):
        kind = ev[0]
        self.step_no += 1
        no = f"#{self.step_no:03d}"
        if kind == "ds":
            _, text, hl, k = ev
            self.hl = hl
            if k == "compare":
                self.comparisons += 1
            elif k == "write":
                self.writes += 1
            self._log(f"{no} {text}", {"compare": "compare", "write": "write"}.get(k, "info"), self.step_no)
            self.narr_var.set(text)
            self.sound.play("error" if hl.get("error") else k if k in ("compare", "write") else "found")
            self._update_stats()
            self._redraw()
            return
        vs, mt = self.vs, self.mt
        vals = self._values()
        if kind == "compare":
            _, i, j, vi, vj = ev
            self.comparisons += 1
            vs["hl"] = {k: YELLOW for k in (i, j) if vs["labels"].get(k) != "pivot"}
            if mt:
                mt["cmp"], mt["wr"] = (mt["mdepth"] + 1, (i, j)), None
            self._log(f"{no} COMPARE  [{i}]={vi}  with  [{j}]={vj}", "compare", self.step_no)
            self.narr_var.set(f"Comparing {vi} and {vj}")
            self.sound.play("compare")
        elif kind == "swap":
            _, i, j, vi, vj = ev
            self.swaps += 1
            vs["hl"] = {i: RED, j: RED}
            self._log(f"{no} SWAP     [{i}]={vi}  <->  [{j}]={vj}   ->  {vals}", "swap", self.step_no, str(vals))
            self.narr_var.set(f"Swapping {vi} and {vj}")
            self.sound.play("swap")
        elif kind == "write":
            _, i, value, note = ev
            self.writes += 1
            vs["hl"] = {i: PURPLE}
            if mt:
                lo, hi, d = mt["active"]
                mt["nodes"][(lo, hi, d)][i - lo] = value
                mt["wr"], mt["cmp"] = (i, d), None
            self._log(f"{no} WRITE    [{i}] <- {value}   ({note})   ->  {vals}", "write", self.step_no, str(vals))
            self.narr_var.set(f"Writing {value} at position {i}  ({note})")
            self.sound.play("write")
        elif kind == "split":
            _, lo, mid, hi, d = ev
            mt["phase"] = "DIVIDE: split every part in half until single elements remain"
            mt["nodes"][(lo, mid, d + 1)] = vals[lo:mid + 1]
            mt["nodes"][(mid + 1, hi, d + 1)] = vals[mid + 1:hi + 1]
            mt["active"] = (lo, hi, d)
            self._log(f"{no} DIVIDE   [{lo}..{hi}]  ->  [{lo}..{mid}]  and  [{mid + 1}..{hi}]", "split", self.step_no)
            self.narr_var.set(f"Dividing {vals[lo:hi + 1]} into {vals[lo:mid + 1]} and {vals[mid + 1:hi + 1]}")
        elif kind == "merge_begin":
            _, lo, mid, hi, d = ev
            mt["phase"] = "MERGE: combine sorted halves, smallest first"
            mt["nodes"][(lo, hi, d)] = [None] * (hi - lo + 1)
            mt["active"], mt["mdepth"], mt["cmp"], mt["wr"] = (lo, hi, d), d, None, None
            self._log(f"{no} MERGE    [{lo}..{mid}]  +  [{mid + 1}..{hi}]", "split", self.step_no)
            self.narr_var.set(f"Merging two sorted halves into positions {lo}..{hi}")
        elif kind == "search_check":
            _, i, value, target = ev
            self.comparisons += 1
            vs["hl"] = {i: YELLOW}
            hit = "MATCH!" if value == target else "no"
            self._log(f"{no} CHECK    [{i}]={value}  ==  {target} ?   {hit}", "compare", self.step_no)
            self.narr_var.set(f"Is {value} equal to {target}?  {hit}")
            self.sound.play("compare")
        elif kind == "found":
            vs["hl"] = {ev[1]: DONE}
            self.status_var.set(f"Found {self.target} at index {ev[1]}")
            self._log(f"{no} FOUND    {self.target} is at index {ev[1]}", "info", self.step_no)
            self.narr_var.set(f"Found {self.target} at index {ev[1]}!")
            self.sound.play("found")
        elif kind == "not_found":
            vs["hl"] = {}
            self.status_lbl.config(fg=RED)
            self.status_var.set(f"{self.target} was not found")
            self._log(f"{no} NOT FOUND  {self.target} is not in the data", "swap", self.step_no)
            self.narr_var.set(f"{self.target} is not in the data")
            self.sound.play("error")
        self._update_stats()
        self._redraw()

    def _finish(self):
        was_ds = self.is_ds_run
        self.gen = None
        self.running = self.paused = False
        self._set_progress(1.0, "finished")
        if was_ds:
            self.status_var.set("Done ✓")
            self._update_stats()
            self._update_run_ui()
            self.sound.play("done")
            return
        if self.kind == "search":
            self._log(f"Done: {self.comparisons} comparisons.", "info")
            self._update_run_ui()
            return
        vals = self._values()
        ok = vals == sorted(vals)
        self.status_var.set("Sorted ✓" if ok else "Finished (result is NOT sorted!)")
        self._log(f"Done: {self.comparisons} comparisons, {self.swaps} swaps, {self.writes} writes.  "
                  f"Result: {vals}", "info", arr=str(vals))
        self.narr_var.set("Sorted!" if ok else "")
        if self.mt:
            self.mt["phase"] = "SORTED"
            self.mt["active"] = self.mt["wr"] = self.mt["cmp"] = None
        self.sound.play("done")
        self._push_snapshot()
        self._update_run_ui()
        self._sweep(0, len(vals))

    def _sweep(self, i, n):
        """Small green animation marking every element as sorted."""
        if self.mt:
            self.mt["final"] = {k: DONE for k in range(i + 1)}
        else:
            self.vs["hl"] = {k: DONE for k in range(i + 1)}
        if self.view_idx is None:
            self._redraw()
        self.after_id = self.root.after(30, lambda: self._sweep(i + 1, n)) if i < n - 1 else None

    # ============================================================== export
    def _export_header(self):
        lines = ["Data Structures & Algorithms Visualizer - history",
                 f"Topic: {self.item}"]
        if self.kind in ("sort", "search"):
            lines.append(f"Run on: {self.mode}")
            lines.append(f"Input: {self.preview}" + (f"   target = {self.target}" if self.kind == "search" else ""))
            lines.append(f"Comparisons: {self.comparisons}   Swaps: {self.swaps}   Writes: {self.writes}   "
                         f"Execution time: {self.stat_vars['Execution time'].get()}")
        lines.append(time.strftime("Saved: %Y-%m-%d %H:%M"))
        return lines

    def export_history(self, path=None):
        """Save the history as .txt or .csv (choose the extension in the dialog)."""
        path = path or filedialog.asksaveasfilename(
            title="Save history", defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("CSV file (Excel)", "*.csv")],
            initialfile=f"{self.item.replace(' ', '_')}_history")
        if not path:
            return None
        try:
            if path.lower().endswith(".csv"):
                with open(path, "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    if self.kind == "compare":
                        w.writerow(["group", "input", "algorithm", "n", "comparisons", "data_moves", "time_ms"])
                        for (g, case, name, n), (c, m, t) in sorted(self.cmp_results.items(),
                                                                    key=lambda kv: (kv[0][1], kv[0][2], kv[0][3])):
                            w.writerow([g, case, name, n, c, m, round(t, 4)])
                    else:
                        w.writerow(["step", "type", "description", "array_after"])
                        for r in self.records:
                            w.writerow([r["step"], r["type"], r["text"], r["array"]])
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write("\n".join(self._export_header()) + "\n" + "-" * 60 + "\n")
                    f.write(self.history.get("1.0", "end-1c") + "\n")
        except OSError as err:
            messagebox.showerror("Save history", f"The file could not be saved:\n{err}")
            return None
        self.status_var.set(f"History saved: {os.path.basename(path)}")
        return path

    def save_picture(self, path=None):
        """Save the big picture (or the chart) as an image for your report."""
        path = path or filedialog.asksaveasfilename(
            title="Save picture", defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("PostScript (no extra software needed)", "*.ps")],
            initialfile=f"{self.item.replace(' ', '_')}")
        if not path:
            return None
        widget = self.race_view if self.kind == "race" else self.canvas
        self.root.update()
        try:
            if path.lower().endswith(".ps"):
                if self.kind == "race":
                    raise RuntimeError("PostScript export works for the single picture views; use PNG for Race Mode.")
                self.canvas.postscript(file=path, colormode="color")
            else:
                try:
                    from PIL import ImageGrab
                except ImportError:
                    fallback = os.path.splitext(path)[0] + ".ps"
                    if self.kind == "race":
                        raise RuntimeError("Saving PNG pictures needs the Pillow library:  pip install pillow")
                    self.canvas.postscript(file=fallback, colormode="color")
                    messagebox.showinfo("Save picture", "PNG export needs the Pillow library (pip install pillow).\n"
                                                        f"The picture was saved as PostScript instead:\n{fallback}")
                    return fallback
                x, y = widget.winfo_rootx(), widget.winfo_rooty()
                ImageGrab.grab(bbox=(x, y, x + widget.winfo_width(), y + widget.winfo_height())).save(path)
        except Exception as err:
            messagebox.showerror("Save picture", str(err))
            return None
        self.status_var.set(f"Picture saved: {os.path.basename(path)}")
        return path


def main():
    root = tk.Tk()
    root.withdraw()

    def launch():
        root.deiconify()
        app = App(root)
        if settings.get("show_intro"):
            root.after(300, lambda: windows.WelcomeWindow(root, app))

    if settings.get("show_intro"):
        windows.SplashScreen(root, launch)
    else:
        launch()
    root.mainloop()


if __name__ == "__main__":
    main()
