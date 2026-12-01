"""
windows.py - pop-up windows: code viewer, Help / About, splash screen,
welcome page and the guided tour.
"""

import re
import tkinter as tk

import catalog
import settings
from project_info import PROJECT
from theme import (BG, BLUE, DIM, DONE, FONT, GREEN, INPUT, IS_LIGHT, LINE, MONO, MUTED,
                   ORANGE, PANEL, PANEL_DARK, PURPLE, RED, TEXT, YELLOW, FlatButton, round_rect)


# ================================================================= code viewer
class CodeWindow(tk.Toplevel):
    """Pop-up that shows the real source code of the selected item."""

    TOKEN = re.compile(
        r'(?P<doc>"""[\s\S]*?""")|(?P<comment>#[^\n]*)|(?P<string>f?"[^"\n]*"|f?\'[^\'\n]*\')'
        r'|(?P<kw>\b(?:def|class|return|yield|from|import|if|elif|else|for|while|in|not|and|or|is|'
        r'None|True|False|break|continue|raise|pass|lambda|with|as)\b)'
        r'|(?P<fn>(?<=def )\w+|(?<=class )\w+)|(?P<self>\bself\b)|(?P<num>\b\d+\b)')
    COLORS_DARK = dict(doc="#7d8da3", comment="#6a8a6a", string="#e5c07b", kw="#c678dd", fn="#61afef",
                       self="#e06c75", num="#d19a66")
    COLORS_LIGHT = dict(doc="#7a8696", comment="#3f7f3f", string="#a06a00", kw="#9b30c0", fn="#1f6fc0",
                        self="#c0392b", num="#b05a00")

    def __init__(self, master, name):
        super().__init__(master)
        info = catalog.ITEMS[name]
        self.title(f"Code  -  {name}")
        self.configure(bg=BG)
        self.geometry("920x760")
        self.bind("<Escape>", lambda e: self.destroy())
        self.code = catalog.source_code(name)

        head = tk.Frame(self, bg=PANEL)
        head.pack(fill="x", padx=14, pady=(14, 8))
        tk.Label(head, text=name, bg=PANEL, fg=BLUE, font=(FONT, 18, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
        tk.Label(head, text=info["desc"], bg=PANEL, fg=TEXT, font=(FONT, 10), wraplength=840,
                 justify="left").pack(anchor="w", padx=14, pady=(4, 0))
        if info["complexity"]:
            line = "     ".join(f"{k}: {v}" for k, v in info["complexity"])
            tk.Label(head, text=line, bg=PANEL, fg=GREEN, font=(FONT, 10, "bold"), wraplength=840,
                     justify="left").pack(anchor="w", padx=14, pady=(6, 0))
        stable = catalog.STABILITY.get(name)
        if stable:
            tk.Label(head, text=("STABLE: " if stable[0] else "NOT STABLE: ") + stable[1], bg=PANEL,
                     fg=DONE if stable[0] else ORANGE, font=(FONT, 10), wraplength=840,
                     justify="left").pack(anchor="w", padx=14, pady=(6, 0))
        tk.Label(head, text="This is the real code that runs the animation. Lines with  yield  only "
                            "report a step to the visualizer.", bg=PANEL, fg=MUTED,
                 font=(FONT, 9)).pack(anchor="w", padx=14, pady=(6, 10))

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=14)
        FlatButton(bar, "Copy code", self._copy, bg=BLUE, fg="white").pack(side="left")
        FlatButton(bar, "Close", self.destroy).pack(side="left", padx=8)

        holder = tk.Frame(self, bg=PANEL_DARK)
        holder.pack(fill="both", expand=True, padx=14, pady=12)
        scroll = tk.Scrollbar(holder)
        scroll.pack(side="right", fill="y")
        self.text = tk.Text(holder, bg=PANEL_DARK, fg=TEXT, font=(MONO, 11), relief="flat",
                            wrap="none", padx=14, pady=10, insertbackground=TEXT,
                            yscrollcommand=scroll.set, highlightthickness=0, tabs=("1c",))
        self.text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.text.yview)
        for tag, color in (self.COLORS_LIGHT if IS_LIGHT else self.COLORS_DARK).items():
            self.text.tag_config(tag, foreground=color)
        self.text.insert("1.0", self.code)
        for m in self.TOKEN.finditer(self.code):
            self.text.tag_add(m.lastgroup, f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        self.text.config(state="disabled")
        self.focus_set()

    def _copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.code)


# ===================================================================== help
HELP = [
    ("Quick start", [
        "1.  Pick something in the RIGHT column (for example  Bubble Sort).",
        "2.  Type your own numbers in the LEFT column, or press Randomize / Load file.",
        "3.  Press Start and watch the animation in the middle. The pseudocode line that is running lights up.",
        "4.  Use Pause, Previous Step, Next Step, Stop and Reset, and move the speed slider.",
        "5.  Double-click (or hold for 3 seconds) any item on the right to see its real source code."]),
    ("Left column: your controls", [
        "• Elements: your own numbers (0 to 999). For a Graph you type edges like  A-B, A-C.",
        "• Randomize / Sorted / Reversed: quick test data. Sorted and Reversed show best and worst cases.",
        "• Load file: reads numbers from a .txt or .csv file.",
        "• Run it on: the same algorithm on an Array or on a Linked List.",
        "• Speed: Slow / Medium / Fast buttons or the slider.",
        "• Start, Pause, Previous Step, Next Step, Stop, Reset.  Previous Step goes BACK one step so you can explain it again.",
        "• Counters: comparisons, swaps, writes, steps and the real execution time of the algorithm.",
        "• Stable label: tells if equal values keep their order, and why that matters.",
        "• Export: save the history as .txt / .csv, or the picture as an image."]),
    ("Centre: what you see", [
        "• The big picture is animated for the selected topic (bars, chains, tree, stack, graph ...).",
        "• Pseudocode panel (right of the picture): the current line is highlighted.",
        "• Progress bar: how far the algorithm has run.",
        "• History: every comparison and swap, with step numbers. The line of the step you are looking at is marked."]),
    ("Right column: what you can explore", [
        "• Data Structures: Array, Linked lists (singly, doubly, circular), Stack, Queue, Deque, Priority Queue, "
        "Hash Table, BST, AVL Tree, Graph. Each one has its own operation buttons (push, pop, insert ...). "
        "'Run Demo' performs an automatic demonstration.",
        "• Searching: Linear Search and Binary Search (type the target value).",
        "• Sorting: 9 algorithms.",
        "• Compare Performance: charts of comparisons, data moves and time for growing input sizes.",
        "• Race Mode: 2 to 4 sorting algorithms race on the same data."]),
    ("Study Guide & Quiz", [
        "• The  Study  button opens a window with every topic explained and 79 built-in exam questions.",
        "• Trap Questions: the classic mistakes students make in exams, each with an explanation.",
        "• Pass-by-Pass Quiz: 'What will the array look like after pass 2?' with random data and a score."]),
    ("Other buttons at the top", [
        "• Study: study guide and quizzes.   • Help: this window.",
        "• Theme: switch between dark and light (the app restarts to apply it).",
        "• Sound: turns the sound effects for compare / swap / found / done on or off.",
        "• Tour: the 4-step guided tour of the screen."]),
]


class HelpWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Help / About")
        self.configure(bg=BG)
        self.geometry("900x740")
        self.bind("<Escape>", lambda e: self.destroy())
        tabs = tk.Frame(self, bg=BG)
        tabs.pack(fill="x", padx=14, pady=(12, 0))
        self.tab_help = FlatButton(tabs, "Help", lambda: self.show("help"), padx=22, pady=8)
        self.tab_help.pack(side="left")
        self.tab_about = FlatButton(tabs, "About", lambda: self.show("about"), padx=22, pady=8)
        self.tab_about.pack(side="left", padx=6)
        holder = tk.Frame(self, bg=PANEL)
        holder.pack(fill="both", expand=True, padx=14, pady=12)
        scroll = tk.Scrollbar(holder)
        scroll.pack(side="right", fill="y")
        self.text = tk.Text(holder, bg=PANEL, fg=TEXT, relief="flat", wrap="word", font=(FONT, 12), padx=22,
                            pady=14, highlightthickness=0, yscrollcommand=scroll.set, cursor="arrow",
                            spacing3=4)
        self.text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.text.yview)
        t = self.text
        t.tag_config("h1", font=(FONT, 22, "bold"), foreground=BLUE, spacing3=6)
        t.tag_config("h2", font=(FONT, 14, "bold"), foreground=ORANGE, spacing1=14, spacing3=4)
        t.tag_config("li", lmargin1=14, lmargin2=34)
        t.tag_config("key", font=(FONT, 12, "bold"), foreground=GREEN)
        self.show("help")

    def show(self, which):
        self.tab_help.set_colors(BLUE if which == "help" else INPUT, "white" if which == "help" else TEXT)
        self.tab_about.set_colors(BLUE if which == "about" else INPUT, "white" if which == "about" else TEXT)
        t = self.text
        t.config(state="normal")
        t.delete("1.0", "end")
        if which == "help":
            t.insert("end", "How to use each part\n", "h1")
            for heading, lines in HELP:
                t.insert("end", heading + "\n", "h2")
                for line in lines:
                    t.insert("end", line + "\n", "li")
        else:
            t.insert("end", PROJECT["title"] + "\n", "h1")
            for label, key in (("Developed by", "student"), ("Roll number", "roll_no"), ("University", "university"),
                               ("Department", "department"), ("Submitted to", "teacher"), ("Version", "version")):
                t.insert("end", f"{label}:  ", "key")
                t.insert("end", PROJECT[key] + "\n", "li")
            t.insert("end", "\nWhat this project does\n", "h2")
            for line in ("• Shows how searching and sorting algorithms work, step by step, with animations.",
                         "• Shows how the main data structures work: arrays, linked lists, stacks, queues, "
                         "hash tables, trees and graphs.",
                         "• Measures the real number of comparisons, swaps and the execution time, and compares "
                         "the algorithms with charts and races.",
                         "• Contains a Study Guide with exam questions."):
                t.insert("end", line + "\n", "li")
            t.insert("end", "\nTechnology\n", "h2")
            t.insert("end", "• Python 3 with Tkinter only. No extra libraries are needed "
                            "(Pillow is optional: it is only used to save pictures as PNG).\n", "li")
            t.insert("end", "• Every algorithm is a Python generator that reports each step; the animation, the "
                            "history, the pseudocode highlighting and the step-back feature all use those steps.\n", "li")
            t.insert("end", "\nTo put your own name here, edit the file  project_info.py .\n", "li")
        t.config(state="disabled")
        t.yview_moveto(0)


# ================================================================== splash
class SplashScreen(tk.Toplevel):
    def __init__(self, master, on_done, duration_ms=2600):
        super().__init__(master)
        self.on_done, self.duration, self.t = on_done, duration_ms, 0
        self.overrideredirect(True)
        w, h = 780, 470
        x, y = (self.winfo_screenwidth() - w) // 2, (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.configure(bg=BG)
        self.c = tk.Canvas(self, width=w, height=h, bg=BG, highlightthickness=0)
        self.c.pack()
        self.lift()
        self._tick()

    def _tick(self):
        c, p = self.c, min(self.t / self.duration, 1.0)
        c.delete("all")
        round_rect(c, 14, 14, 766, 456, 22, fill=PANEL, outline=DIM, width=2)
        heights = [40, 78, 56, 108, 70, 92, 48]
        colors = [BLUE, BLUE, YELLOW, BLUE, RED, BLUE, DONE]
        for i, (hh, col) in enumerate(zip(heights, colors)):                    # bars grow in
            grow = min(1.0, max(0.0, p * 2.2 - i * 0.12))
            x = 301 + i * 24
            if grow > 0:
                round_rect(c, x, 150 - hh * grow, x + 18, 150, 6, fill=col, outline="")
        c.create_text(390, 190, text="Data Structures & Algorithms", fill=BLUE, font=(FONT, 26, "bold"))
        c.create_text(390, 228, text="VISUALIZER", fill=TEXT, font=(FONT, 22, "bold"))
        c.create_text(390, 262, text="Learn sorting, searching and data structures step by step", fill=MUTED,
                      font=(FONT, 11))
        c.create_line(250, 288, 530, 288, fill=DIM, width=2)
        c.create_text(390, 312, text=f"Developed by:  {PROJECT['student']}   -   Roll No:  {PROJECT['roll_no']}",
                      fill=TEXT, font=(FONT, 11))
        c.create_text(390, 336, text=f"{PROJECT['university']}   |   {PROJECT['department']}", fill=MUTED, font=(FONT, 10))
        c.create_text(390, 358, text=f"Submitted to:  {PROJECT['teacher']}", fill=MUTED, font=(FONT, 10))
        round_rect(c, 250, 392, 530, 402, 5, fill=INPUT, outline="")
        if p > 0.01:
            round_rect(c, 250, 392, 250 + 280 * p, 402, 5, fill=BLUE, outline="")
        msg = ("Loading algorithms ..." if p < 0.4 else "Loading data structures ..." if p < 0.75
               else "Preparing the visualizer ..." if p < 1 else "Ready!")
        c.create_text(390, 422, text=f"{msg}  {int(p * 100)}%", fill=MUTED, font=(FONT, 10))
        c.create_text(748, 440, text=f"Version {PROJECT['version']}", fill=DIM, font=(FONT, 9), anchor="e")
        if p >= 1.0:
            self.after(250, self._finish)
            return
        self.t += 40
        self.after(40, self._tick)

    def _finish(self):
        self.destroy()
        self.on_done()


# ================================================================ welcome
class WelcomeWindow(tk.Toplevel):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.title("Welcome")
        self.configure(bg=BG)
        w, h = 1040, 640
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth() - w) // 2}+{max(10, (self.winfo_screenheight() - h) // 2 - 20)}")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._close)
        card = tk.Frame(self, bg=PANEL)
        card.place(x=14, y=14, width=w - 28, height=h - 28)
        tk.Label(card, text="Welcome", bg=PANEL, fg=MUTED, font=(FONT, 15)).place(x=44, y=36)
        tk.Label(card, text="Data Structures &\nAlgorithms Visualizer", bg=PANEL, fg=BLUE, justify="left",
                 font=(FONT, 28, "bold")).place(x=44, y=70)
        tk.Label(card, text="See how every algorithm really works.\nWatch each comparison and swap, read the real code,\n"
                            "and compare their speed with charts.", bg=PANEL, fg=MUTED, justify="left",
                 font=(FONT, 12)).place(x=44, y=190)
        tk.Label(card, text="WHAT YOU CAN DO", bg=PANEL, fg=ORANGE, font=(FONT, 9, "bold")).place(x=44, y=275)
        for i, line in enumerate(("Run 9 sorting and 2 searching algorithms",
                                  "Race algorithms against each other",
                                  "See 12 data structures work step by step",
                                  "Study every topic and test yourself with exam questions")):
            tk.Label(card, text="●", bg=PANEL, fg=DONE, font=(FONT, 8)).place(x=46, y=302 + i * 30)
            tk.Label(card, text=line, bg=PANEL, fg=TEXT, font=(FONT, 11)).place(x=68, y=298 + i * 30)
        FlatButton(card, "Start Exploring  →", self._close, bg=BLUE, fg="white", font=(FONT, 12, "bold"),
                   padx=26, pady=12).place(x=44, y=450)
        FlatButton(card, "Take a Quick Tour", self._tour, font=(FONT, 11), padx=20, pady=12).place(x=250, y=450)
        self.dont = tk.BooleanVar(value=False)
        tk.Checkbutton(card, text="Don't show this again", variable=self.dont, bg=PANEL, fg=MUTED,
                       activebackground=PANEL, activeforeground=TEXT, selectcolor=INPUT, font=(FONT, 10),
                       highlightthickness=0, bd=0).place(x=40, y=520)
        tk.Label(card, text=f"{PROJECT['student']}   |   {PROJECT['university']}   |   v{PROJECT['version']}",
                 bg=PANEL, fg=MUTED, font=(FONT, 9)).place(x=44, y=560)
        self._cards(card)
        self.grab_set()
        self.focus_set()

    def _cards(self, parent):
        c = tk.Canvas(parent, width=420, height=540, bg=PANEL, highlightthickness=0)
        c.place(x=545, y=30)
        data = (("Sorting", "9 algorithms", "sort"), ("Searching", "Linear and Binary", "search"),
                ("Data Structures", "12 structures", "ds"), ("Study & Quiz", "79 exam questions", "study"))
        for i, (title, sub, icon) in enumerate(data):
            x0, y0 = (i % 2) * 212, (i // 2) * 270
            round_rect(c, x0, y0, x0 + 200, y0 + 255, 16, fill=PANEL_DARK, outline="")
            ix, iy = x0 + 100, y0 + 85
            if icon == "sort":
                for k, (hh, col) in enumerate(zip([30, 56, 42, 76, 50], [BLUE, BLUE, YELLOW, BLUE, DONE])):
                    round_rect(c, ix - 54 + k * 22, iy + 36 - hh, ix - 54 + k * 22 + 16, iy + 36, 4, fill=col, outline="")
            elif icon == "search":
                for k, col in enumerate([DIM, DIM, BLUE, DONE, BLUE]):
                    round_rect(c, ix - 56 + k * 23, iy - 12, ix - 56 + k * 23 + 20, iy + 16, 4, fill=col, outline="")
                c.create_oval(ix + 6, iy + 6, ix + 40, iy + 40, outline=YELLOW, width=4)
                c.create_line(ix + 36, iy + 36, ix + 52, iy + 52, fill=YELLOW, width=5)
            elif icon == "ds":
                for k in range(3):
                    xx = ix - 70 + k * 30
                    round_rect(c, xx, iy - 14, xx + 22, iy + 8, 4, fill=BLUE, outline="")
                    if k < 2:
                        c.create_line(xx + 22, iy - 3, xx + 30, iy - 3, fill=LINE, width=2, arrow=tk.LAST)
                for k in range(3):
                    round_rect(c, ix + 22, iy + 36 - (k + 1) * 16, ix + 70, iy + 36 - k * 16 - 2, 3,
                               fill=[BLUE, PURPLE, DONE][k], outline="")
            else:
                round_rect(c, ix - 40, iy - 34, ix + 40, iy + 36, 8, fill=BLUE, outline="")
                c.create_text(ix, iy + 1, text="?", fill="white", font=(FONT, 40, "bold"))
            c.create_text(x0 + 100, y0 + 175, text=title, fill=TEXT, font=(FONT, 14, "bold"))
            c.create_text(x0 + 100, y0 + 205, text=sub, fill=MUTED, font=(FONT, 10))

    def _close(self):
        settings.put("show_intro", not self.dont.get())
        self.grab_release()
        self.destroy()

    def _tour(self):
        self._close()
        self.app.start_tour()


# ==================================================================== tour
class Tour:
    """Highlights a part of the window and explains it. Steps: (widget, side, title, lines)."""

    def __init__(self, app, steps):
        self.app, self.steps, self.i = app, steps, 0
        self.pieces = []
        self.show()

    def clear(self):
        for p in self.pieces:
            p.destroy()
        self.pieces = []

    def show(self):
        self.clear()
        root = self.app.root
        widget, side, title, lines = self.steps[self.i]
        root.update_idletasks()
        x, y = widget.winfo_rootx() - root.winfo_rootx(), widget.winfo_rooty() - root.winfo_rooty()
        w, h = widget.winfo_width(), widget.winfo_height()
        t = 4
        for fx, fy, fw, fh in ((x - t, y - t, w + 2 * t, t), (x - t, y + h, w + 2 * t, t),
                               (x - t, y, t, h), (x + w, y, t, h)):
            f = tk.Frame(root, bg=YELLOW)
            f.place(x=fx, y=fy, width=fw, height=fh)
            self.pieces.append(f)
        bubble = tk.Frame(root, bg=PANEL, highlightthickness=3, highlightbackground=BLUE)
        tk.Label(bubble, text=f"Step {self.i + 1} of {len(self.steps)}", bg=PANEL, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w", padx=20, pady=(14, 0))
        tk.Label(bubble, text=title, bg=PANEL, fg=TEXT, font=(FONT, 16, "bold")).pack(anchor="w", padx=20, pady=(2, 6))
        for line in lines:
            tk.Label(bubble, text=line, bg=PANEL, fg=TEXT, font=(FONT, 11), justify="left",
                     anchor="w", wraplength=355).pack(anchor="w", padx=20)
        bar = tk.Frame(bubble, bg=PANEL)
        bar.pack(fill="x", padx=20, pady=16)
        FlatButton(bar, "Skip", self.finish, padx=16, pady=7).pack(side="left")
        last = self.i == len(self.steps) - 1
        FlatButton(bar, "Finish" if last else "Next  →", self.finish if last else self.next, bg=BLUE, fg="white",
                   font=(FONT, 11, "bold"), padx=18, pady=7).pack(side="right")
        bw = 400
        bx = {"left": x + w + 24, "right": x - bw - 24, "center": x + w / 2 - bw / 2,
              "below": x + w - bw}[side]
        by = {"left": y + 80, "right": y + 80, "center": y + h * 0.5, "below": y + h + 14}[side]
        bx = max(10, min(bx, root.winfo_width() - bw - 10))
        bubble.place(x=bx, y=by, width=bw)
        self.pieces.append(bubble)
        for p in self.pieces:
            p.lift()

    def next(self):
        self.i += 1
        self.show()

    def finish(self):
        self.clear()
