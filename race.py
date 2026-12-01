"""
race.py - Race mode: several sorting algorithms sort the SAME data side by side.
Every racer does ONE step (a comparison, a swap or a write) per tick, so the
winner is the algorithm that needs the fewest steps.
"""

import tkinter as tk

import analysis
import views
from sorting import ALGORITHMS
from theme import DONE, FONT, MUTED, ORANGE, PANEL, PANEL_DARK, PURPLE, RED, TEXT, YELLOW

MEDALS = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}
SKIP = {"split", "merge_begin", "merge_end"}          # bookkeeping events of merge sort: not a step


class Racer:
    def __init__(self, name, values):
        self.name = name
        self.data = list(values)
        self.gen = ALGORITHMS[name](self.data)
        self.vs = {"hl": {}, "dim": set(), "fixed": set(), "labels": {}}
        self.comparisons = self.swaps = self.writes = self.steps = 0
        self.done = False
        self.rank = None
        # total number of steps (for the progress bar) and real running time
        self.total = analysis._drain_steps(ALGORITHMS[name], values)

    def advance(self):
        """Do one step. Returns False when the racer has finished."""
        if self.done:
            return False
        while True:
            try:
                ev = next(self.gen)
            except StopIteration:
                self.done = True
                self.vs["hl"] = {i: DONE for i in range(len(self.data))}
                return False
            kind = ev[0]
            if kind == "fixed":
                self.vs["fixed"].add(ev[1])
            elif kind == "range":
                _, lo, hi, pivot = ev
                self.vs["dim"] = {k for k in range(len(self.data)) if k < lo or k > hi}
                self.vs["labels"] = {pivot: "pivot"}
            elif kind in SKIP:
                continue
            else:
                break
        self.steps += 1
        if kind == "compare":
            self.comparisons += 1
            self.vs["hl"] = {k: YELLOW for k in (ev[1], ev[2]) if self.vs["labels"].get(k) != "pivot"}
        elif kind == "swap":
            self.swaps += 1
            self.vs["hl"] = {ev[1]: RED, ev[2]: RED}
        else:
            self.writes += 1
            self.vs["hl"] = {ev[1]: PURPLE}
        return True


class RaceView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=PANEL)
        self.racers, self.panels = [], []
        self.tick = 0
        self.finished_order = []

    def setup(self, names, values):
        for w in self.winfo_children():
            w.destroy()
        self.racers = [Racer(n, values) for n in names]
        self.panels = []
        self.tick = 0
        self.finished_order = []
        cols = 1 if len(names) == 1 else 2
        for i, racer in enumerate(self.racers):
            self.columnconfigure(i % cols, weight=1, uniform="r")
            self.rowconfigure(i // cols, weight=1, uniform="r")
            box = tk.Frame(self, bg=PANEL_DARK)
            box.grid(row=i // cols, column=i % cols, sticky="nsew", padx=5, pady=5)
            head = tk.Frame(box, bg=PANEL_DARK)
            head.pack(fill="x", padx=10, pady=(6, 0))
            tk.Label(head, text=racer.name, bg=PANEL_DARK, fg=TEXT, font=(FONT, 12, "bold")).pack(side="left")
            rank = tk.Label(head, text="", bg=PANEL_DARK, fg=DONE, font=(FONT, 12, "bold"))
            rank.pack(side="right")
            canvas = tk.Canvas(box, bg=PANEL_DARK, highlightthickness=0, height=120)
            canvas.pack(fill="both", expand=True, padx=6)
            canvas.bind("<Configure>", lambda e, r=racer: self.redraw_one(r))
            stats = tk.Label(box, text="", bg=PANEL_DARK, fg=MUTED, font=(FONT, 10), anchor="w")
            stats.pack(fill="x", padx=10, pady=(0, 6))
            self.panels.append((racer, canvas, rank, stats))
        self.update_labels()

    # ------------------------------------------------------------ drawing
    def redraw_one(self, racer):
        for r, canvas, rank, stats in self.panels:
            if r is racer:
                canvas.delete("all")
                w, h = canvas.winfo_width(), canvas.winfo_height()
                if w > 40 and h > 40:
                    views.draw_bars(canvas, w, h, racer.data, racer.vs)

    def redraw(self):
        for racer, *_ in self.panels:
            self.redraw_one(racer)

    def update_labels(self):
        for racer, canvas, rank, stats in self.panels:
            stats.config(text=f"steps {racer.steps}     comparisons {racer.comparisons}     "
                              f"swaps {racer.swaps}     writes {racer.writes}")
            if racer.rank:
                rank.config(text=MEDALS.get(racer.rank, f"{racer.rank}th") + (" 🏆" if racer.rank == 1 else ""),
                            fg=ORANGE if racer.rank == 1 else DONE)
            else:
                rank.config(text="racing ...", fg=MUTED)

    # ---------------------------------------------------------------- race
    def advance(self):
        """One tick for every racer. Returns True when everybody has finished."""
        self.tick += 1
        newly = []
        for racer in self.racers:
            was_done = racer.done
            racer.advance()
            if racer.done and not was_done:
                newly.append(racer)
        # racers that finished in the same tick tie (same number of steps => same rank)
        for racer in newly:
            better = [r for r in self.finished_order if r.steps < racer.steps]
            racer.rank = len(better) + 1 + sum(1 for r in newly if r.steps < racer.steps)
            self.finished_order.append(racer)
        for racer in newly:                             # make ties share the best rank
            for other in self.finished_order:
                if other is not racer and other.steps == racer.steps:
                    racer.rank = other.rank = min(racer.rank, other.rank)
        self.redraw()
        self.update_labels()
        return all(r.done for r in self.racers)

    def progress(self):
        return sum(min(r.steps / max(r.total, 1), 1.0) for r in self.racers) / max(len(self.racers), 1)

    def results(self):
        """Rows for the history / export: rank, algorithm, steps, comparisons, swaps, writes."""
        rows = sorted(self.racers, key=lambda r: (r.rank or 99, r.steps))
        return [dict(rank=r.rank or "-", algorithm=r.name, steps=r.steps, comparisons=r.comparisons,
                     swaps=r.swaps, writes=r.writes) for r in rows]
