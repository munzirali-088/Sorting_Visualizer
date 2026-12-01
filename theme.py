"""
theme.py - colours and small reusable widgets used by the whole project.
"""

import tkinter as tk

import settings

# ------------------------------------------------------------- colours
# Two palettes. The one chosen in settings.json is used (Theme button in the app).
DARK = dict(BG="#0b121b", PANEL="#131c28", PANEL_DARK="#0e1520", INPUT="#1c2533",
            BLUE="#4f94d8", TEXT="#d7dee8", MUTED="#7f8da0", DISABLED="#46536a",
            GREEN="#5fd37c", YELLOW="#f1c40f", RED="#ef5350", PURPLE="#b388ff",
            DONE="#2ecc71", ORANGE="#ff9f43", DIM="#2b4a6e", LINE="#8fa3bd",
            ON_YELLOW="#10161f")
LIGHT = dict(BG="#e9eef5", PANEL="#ffffff", PANEL_DARK="#f0f3f8", INPUT="#e3e9f1",
             BLUE="#2f7fd1", TEXT="#1c2733", MUTED="#667689", DISABLED="#b4bfcc",
             GREEN="#14893f", YELLOW="#f0b400", RED="#e0443f", PURPLE="#8a5cf5",
             DONE="#1fa75a", ORANGE="#e07b1a", DIM="#c3d2e5", LINE="#6f86a3",
             ON_YELLOW="#10161f")
IS_LIGHT = settings.get("theme") == "light"
_P = LIGHT if IS_LIGHT else DARK
BG, PANEL, PANEL_DARK, INPUT = _P["BG"], _P["PANEL"], _P["PANEL_DARK"], _P["INPUT"]
BLUE, TEXT, MUTED, DISABLED = _P["BLUE"], _P["TEXT"], _P["MUTED"], _P["DISABLED"]
GREEN, YELLOW, RED, PURPLE = _P["GREEN"], _P["YELLOW"], _P["RED"], _P["PURPLE"]
DONE, ORANGE, DIM, LINE = _P["DONE"], _P["ORANGE"], _P["DIM"], _P["LINE"]
ON_YELLOW = _P["ON_YELLOW"]
FONT = "Segoe UI"
MONO = "Consolas"


def lighten(color, amount=0.12):
    """Return a slightly lighter version of a #rrggbb colour."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (min(255, int(c + (255 - c) * amount)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    """Draw a rectangle with rounded corners on a canvas."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# ------------------------------------------------------------- widgets
class FlatButton(tk.Label):
    """A flat coloured button (a Label that reacts to clicks, so it looks the
    same on Windows, Mac and Linux)."""

    def __init__(self, master, text, command=None, bg=INPUT, fg=TEXT,
                 outline=None, font=(FONT, 10), padx=12, pady=7, anchor="center"):
        super().__init__(master, text=text, bg=bg, fg=fg, font=font,
                         padx=padx, pady=pady, cursor="hand2", anchor=anchor,
                         highlightthickness=1 if outline else 0,
                         highlightbackground=outline or bg,
                         highlightcolor=outline or bg)
        self.command = command
        self._bg, self._fg = bg, fg
        self._enabled = True
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", lambda e: self._enabled and self.config(bg=lighten(self._bg)))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))

    def _click(self, _event):
        if self._enabled and self.command:
            self.command()

    def set_colors(self, bg, fg):
        self._bg, self._fg = bg, fg
        self.config(bg=bg, fg=fg if self._enabled else DISABLED)

    def set_enabled(self, enabled):
        self._enabled = enabled
        self.config(fg=self._fg if enabled else DISABLED,
                    cursor="hand2" if enabled else "arrow")


class ItemButton(FlatButton):
    """Button for the right-hand list.
    single click  -> select the item
    double click  -> show its code
    hold 3 seconds -> show its code (the button slowly fills while you hold)"""

    HOLD_STEPS = 30          # 30 steps x 100 ms = 3 seconds

    def __init__(self, master, text, on_select, on_code, **kw):
        super().__init__(master, text, None, **kw)
        self.on_select, self.on_code = on_select, on_code
        self._hold_job = None
        self.bind("<ButtonPress-1>", self._press, add="+")
        self.bind("<ButtonRelease-1>", self._release, add="+")
        self.bind("<Double-Button-1>", self._double, add="+")

    def _press(self, _event):
        self.on_select()
        self._hold_tick(0)

    def _hold_tick(self, step):
        if step >= self.HOLD_STEPS:
            self._hold_job = None
            self.config(bg=self._bg)
            self.on_code()
            return
        self.config(bg=lighten(self._bg, 0.04 + 0.30 * step / self.HOLD_STEPS))
        self._hold_job = self.after(100, lambda: self._hold_tick(step + 1))

    def _cancel_hold(self):
        if self._hold_job is not None:
            self.after_cancel(self._hold_job)
            self._hold_job = None
        self.config(bg=self._bg)

    def _release(self, _event):
        self._cancel_hold()

    def _double(self, _event):
        self._cancel_hold()
        self.on_code()


class ScrollFrame(tk.Frame):
    """A frame that gets a vertical scrollbar when its content is too tall.
    Put your widgets in  .inner"""

    def __init__(self, master, bg=PANEL):
        super().__init__(master, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.vbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self._on_scroll)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.scrollable = False

    def _on_scroll(self, first, last):
        self.scrollable = not (float(first) <= 0.0 and float(last) >= 1.0)
        if self.scrollable:
            self.vbar.pack(side="right", fill="y")
        else:
            self.vbar.pack_forget()
        self.vbar.set(first, last)

    @staticmethod
    def install_wheel(root):
        """Mouse-wheel scrolling for whichever ScrollFrame is under the pointer."""
        def handler(event):
            widget = root.winfo_containing(event.x_root, event.y_root)
            while widget is not None and not isinstance(widget, ScrollFrame):
                widget = widget.master
            if widget is None or not widget.scrollable:
                return
            if getattr(event, "num", None) == 4:
                step = -1
            elif getattr(event, "num", None) == 5:
                step = 1
            else:
                step = -1 if event.delta > 0 else 1
            widget.canvas.yview_scroll(step, "units")

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            root.bind_all(seq, handler)


class Slider(tk.Canvas):
    """A simple horizontal slider (a round blue handle on a track) that looks right in both themes."""

    def __init__(self, master, from_=1, to=100, value=50, command=None, height=26):
        super().__init__(master, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.from_, self.to, self.value, self.command = from_, to, value, command
        self.bind("<Configure>", lambda e: self.redraw())
        self.bind("<Button-1>", self._drag)
        self.bind("<B1-Motion>", self._drag)

    def get(self):
        return self.value

    def set(self, value):
        self.value = max(self.from_, min(self.to, int(value)))
        self.redraw()

    def _drag(self, event):
        width = max(self.winfo_width() - 24, 1)
        fraction = min(1.0, max(0.0, (event.x - 12) / width))
        self.value = int(round(self.from_ + fraction * (self.to - self.from_)))
        self.redraw()
        if self.command:
            self.command(self.value)

    def redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 30:
            return
        y = h / 2
        x = 12 + (self.value - self.from_) / (self.to - self.from_) * (w - 24)
        self.create_line(12, y, w - 12, y, fill=INPUT, width=6, capstyle="round")
        self.create_line(12, y, x, y, fill=BLUE, width=6, capstyle="round")
        self.create_oval(x - 9, y - 9, x + 9, y + 9, fill=BLUE, outline=PANEL, width=2)
