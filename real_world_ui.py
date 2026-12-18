"""
real_world_ui.py - the Smart Campus Manager window
---------------------------------------------------
Four pages, one per real-world job (the logic is all in real_world.py):

    Students   add / delete records, sort them with any of the 9 sorting
               algorithms, search by roll (Linear / Binary / BST) or name
    Help Desk  a FIFO Queue of student tickets + a LIFO Stack for Undo
    Routes     the campus Graph: BFS shortest route, DFS exploration
    Reports    summary + one-click .txt / .csv report in the reports/ folder

Everything is stored locally in data/campus.db (SQLite), so closing and
reopening the app keeps the data.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import real_world
import sorting
from real_world import CampusManager, Student
from theme import (BG, BLUE, FONT, GREEN, INPUT, MONO, MUTED, PANEL, PANEL_DARK,
                   RED, TEXT, FlatButton)

FIELD_LABELS = {"cgpa": "CGPA", "marks": "Marks", "name": "Name",
                "roll": "Roll number", "semester": "Semester"}


class RealWorldWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Smart Campus Manager - DSA in the real world")
        self.configure(bg=BG)
        self.geometry("1120x720")
        self.minsize(940, 600)
        try:
            self.manager = CampusManager()
        except Exception as err:                      # never crash the main app
            messagebox.showerror("Smart Campus Manager",
                                 f"The local database could not be opened:\n{err}")
            self.destroy()
            return
        self.protocol("WM_DELETE_WINDOW", self._close)

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(header, text="Smart Campus Manager", bg=BG, fg=BLUE,
                 font=(FONT, 20, "bold")).pack(side="left")
        tk.Label(header, text="  sorting - searching - Stack - Queue - Tree - Graph, "
                              "solving one real problem",
                 bg=BG, fg=MUTED, font=(FONT, 10)).pack(side="left", pady=(8, 0))

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=8)
        nav = tk.Frame(body, bg=PANEL_DARK, width=170)
        nav.pack(side="left", fill="y", padx=(0, 12))
        nav.pack_propagate(False)
        self.pages, self.nav_btns = {}, {}
        for key, label in (("students", "Students\n(sort + search)"),
                           ("helpdesk", "Help Desk\n(Queue + Undo Stack)"),
                           ("routes", "Campus Routes\n(Graph BFS / DFS)"),
                           ("reports", "Reports\n(local storage)")):
            btn = FlatButton(nav, label, lambda k=key: self.show(k),
                             font=(FONT, 10, "bold"), padx=10, pady=12)
            btn.pack(fill="x", padx=8, pady=6)
            self.nav_btns[key] = btn
            self.pages[key] = tk.Frame(body, bg=PANEL)

        self.status = tk.StringVar(value=f"Local storage: {self.manager.db_path}")
        tk.Label(self, textvariable=self.status, bg=BG, fg=MUTED,
                 font=(FONT, 9), anchor="w").pack(fill="x", padx=16, pady=(0, 10))

        self._build_students(self.pages["students"])
        self._build_helpdesk(self.pages["helpdesk"])
        self._build_routes(self.pages["routes"])
        self._build_reports(self.pages["reports"])
        self.show("students")
        self.refresh_all()

    def _close(self):
        self.manager.close()
        self.destroy()

    def show(self, key):
        for name, page in self.pages.items():
            page.pack_forget()
            self.nav_btns[name].set_colors(INPUT, TEXT)
        self.pages[key].pack(side="left", fill="both", expand=True)
        self.nav_btns[key].set_colors(BLUE, "white")

    # ------------------------------------------------------------ helpers
    def _label(self, parent, text):
        tk.Label(parent, text=text, bg=PANEL, fg=MUTED,
                 font=(FONT, 9), anchor="w").pack(fill="x", pady=(6, 2))

    def _entry(self, parent, var, width=None):
        e = tk.Entry(parent, textvariable=var, bg=INPUT, fg=TEXT,
                     insertbackground=TEXT, relief="flat", font=(FONT, 11),
                     width=width or 0)
        e.pack(fill="x", ipady=6)
        return e

    def _combo(self, parent, var, values):
        box = ttk.Combobox(parent, textvariable=var, values=list(values),
                           state="readonly", font=(FONT, 10))
        box.pack(fill="x", ipady=4)
        return box

    def _listbox(self, parent, height=8):
        box = tk.Listbox(parent, bg=PANEL_DARK, fg=TEXT, relief="flat",
                         font=(MONO, 10), height=height, highlightthickness=0,
                         selectbackground=BLUE)
        box.pack(fill="both", expand=True, pady=4)
        return box

    def _say(self, text):
        self.status.set(text)

    def _fail(self, err):
        messagebox.showerror("Smart Campus Manager", str(err))

    # ------------------------------------------------------------ students
    def _build_students(self, page):
        left = tk.Frame(page, bg=PANEL, width=250)
        left.pack(side="left", fill="y", padx=(12, 8), pady=10)
        left.pack_propagate(False)
        right = tk.Frame(page, bg=PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=10)

        tk.Label(left, text="Add a student", bg=PANEL, fg=TEXT,
                 font=(FONT, 12, "bold"), anchor="w").pack(fill="x")
        self.f_roll = tk.StringVar()
        self.f_name = tk.StringVar()
        self.f_dept = tk.StringVar(value="Artificial Intelligence")
        self.f_sem = tk.StringVar(value="7")
        self.f_cgpa = tk.StringVar(value="3.50")
        self.f_marks = tk.StringVar(value="80")
        for label, var in (("Roll number", self.f_roll), ("Name", self.f_name),
                           ("Department", self.f_dept), ("Semester (1-8)", self.f_sem),
                           ("CGPA (0.00-4.00)", self.f_cgpa), ("Marks (0-100)", self.f_marks)):
            self._label(left, label)
            self._entry(left, var)
        FlatButton(left, "Add student", self.add_student, bg=BLUE, fg="white",
                   font=(FONT, 10, "bold"), pady=8).pack(fill="x", pady=(12, 4))
        FlatButton(left, "Delete selected", self.delete_student, bg=RED, fg="white",
                   pady=8).pack(fill="x", pady=4)
        FlatButton(left, "Show all (roll order)", lambda: self.show_students(
            self.manager.students(), "All students, roll order"), pady=8).pack(fill="x", pady=4)

        # sort + search controls
        controls = tk.Frame(right, bg=PANEL)
        controls.pack(fill="x")
        self.sort_field = tk.StringVar(value="CGPA")
        self.sort_algo = tk.StringVar(value="Merge Sort")
        self.sort_desc = tk.BooleanVar(value=True)
        for col, (label, var, values) in enumerate((
                ("Sort by", self.sort_field, FIELD_LABELS.values()),
                ("Algorithm", self.sort_algo, sorting.ALGORITHMS))):
            box = tk.Frame(controls, bg=PANEL)
            box.grid(row=0, column=col, sticky="ew", padx=4)
            controls.columnconfigure(col, weight=1)
            self._label(box, label)
            self._combo(box, var, values)
        tk.Checkbutton(controls, text="Highest first", variable=self.sort_desc,
                       bg=PANEL, fg=TEXT, selectcolor=INPUT,
                       font=(FONT, 10)).grid(row=1, column=0, sticky="w", padx=4)
        FlatButton(controls, "Sort students", self.sort_students, bg=GREEN,
                   fg="white", font=(FONT, 10, "bold"), pady=8).grid(
                       row=1, column=1, sticky="ew", padx=4, pady=6)

        search = tk.Frame(right, bg=PANEL)
        search.pack(fill="x", pady=(4, 0))
        self.search_text = tk.StringVar()
        self.search_method = tk.StringVar(value="Binary Search")
        box = tk.Frame(search, bg=PANEL)
        box.grid(row=0, column=0, sticky="ew", padx=4)
        search.columnconfigure(0, weight=2)
        search.columnconfigure(1, weight=1)
        search.columnconfigure(2, weight=1)
        self._label(box, "Search: roll number, or part of a name")
        self._entry(box, self.search_text)
        box = tk.Frame(search, bg=PANEL)
        box.grid(row=0, column=1, sticky="ew", padx=4)
        self._label(box, "Method (for roll)")
        self._combo(box, self.search_method, real_world.SEARCH_METHODS)
        FlatButton(search, "Search", self.search_student, bg=BLUE, fg="white",
                   font=(FONT, 10, "bold"), pady=8).grid(
                       row=0, column=2, sticky="ew", padx=4, pady=(22, 0))

        self.student_info = tk.StringVar(value="")
        tk.Label(right, textvariable=self.student_info, bg=PANEL, fg=MUTED,
                 font=(FONT, 9), anchor="w", wraplength=640,
                 justify="left").pack(fill="x", pady=6)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Campus.Treeview", background=PANEL_DARK, foreground=TEXT,
                        fieldbackground=PANEL_DARK, font=(FONT, 10), rowheight=24)
        style.configure("Campus.Treeview.Heading", background=INPUT, foreground=TEXT,
                        font=(FONT, 10, "bold"))
        cols = ("roll", "name", "department", "semester", "cgpa", "marks")
        self.table = ttk.Treeview(right, columns=cols, show="headings",
                                  style="Campus.Treeview", height=14)
        for col, title, width in (("roll", "Roll", 70), ("name", "Name", 190),
                                  ("department", "Department", 210),
                                  ("semester", "Sem", 55), ("cgpa", "CGPA", 70),
                                  ("marks", "Marks", 70)):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="center" if col != "name" else "w")
        self.table.pack(fill="both", expand=True)

    def show_students(self, students, info):
        self.table.delete(*self.table.get_children())
        for s in students:
            self.table.insert("", "end", iid=str(s.roll), values=s.as_row())
        self.student_info.set(info)

    def add_student(self):
        try:
            student = Student(roll=int(self.f_roll.get()), name=self.f_name.get(),
                              department=self.f_dept.get(),
                              semester=int(self.f_sem.get()),
                              cgpa=float(self.f_cgpa.get()),
                              marks=int(self.f_marks.get()))
            self.manager.add_student(student)
        except (ValueError, TypeError) as err:
            self._fail(err if str(err) else "Check the numbers you typed.")
            return
        self._say(f"Added {student.name} (roll {student.roll}) - saved in local storage.")
        self.refresh_all()

    def delete_student(self):
        selected = self.table.selection()
        if not selected:
            self._fail("Select a student in the table first.")
            return
        try:
            gone = self.manager.delete_student(int(selected[0]))
        except ValueError as err:
            self._fail(err)
            return
        self._say(f"Deleted {gone.name}. Undo (Help Desk page) can bring them back.")
        self.refresh_all()

    def sort_students(self):
        field = {v: k for k, v in FIELD_LABELS.items()}[self.sort_field.get()]
        try:
            result, stats = self.manager.sort_students(
                field, self.sort_algo.get(), descending=self.sort_desc.get())
        except ValueError as err:
            self._fail(err)
            return
        self.show_students(result,
                           f"{stats['algorithm']} by {FIELD_LABELS[field]}"
                           f"{' (highest first)' if stats['descending'] else ''}: "
                           f"{stats['comparisons']} comparisons, {stats['swaps']} swaps, "
                           f"{stats['writes']} writes, {stats['time_ms']:.3f} ms "
                           f"for {stats['n']} students.")
        self.refresh_helpdesk()

    def search_student(self):
        text = self.search_text.get().strip()
        if not text:
            self._fail("Type a roll number or part of a name first.")
            return
        if not text.isdigit():                      # name -> linear search
            found = self.manager.search_by_name(text)
            self.show_students(found, f"Linear search over names for '{text}': "
                                      f"{len(found)} match(es).")
            return
        result = self.manager.search_student(int(text), self.search_method.get())
        student = result["student"]
        path = " -> ".join(str(p) for p in result["path"]) or "-"
        if student:
            self.show_students([student],
                               f"{result['method']}: found {student.name} in "
                               f"{result['checks']} check(s). Visited: {path}")
        else:
            self.show_students([], f"{result['method']}: roll {text} not found "
                                   f"after {result['checks']} check(s). Visited: {path}")
        self.refresh_helpdesk()

    # ------------------------------------------------------------ help desk
    def _build_helpdesk(self, page):
        left = tk.Frame(page, bg=PANEL, width=300)
        left.pack(side="left", fill="y", padx=(12, 8), pady=10)
        left.pack_propagate(False)
        right = tk.Frame(page, bg=PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=10)

        tk.Label(left, text="Student help desk (Queue)", bg=PANEL, fg=TEXT,
                 font=(FONT, 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(left, text="First come, first served - exactly how a Queue works.",
                 bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w",
                 wraplength=280, justify="left").pack(fill="x", pady=4)
        self.t_roll = tk.StringVar()
        self.t_issue = tk.StringVar()
        self._label(left, "Student roll number")
        self._entry(left, self.t_roll)
        self._label(left, "Issue (e.g. Fee challan, Transcript)")
        self._entry(left, self.t_issue)
        FlatButton(left, "Join the queue", self.add_ticket, bg=BLUE, fg="white",
                   font=(FONT, 10, "bold"), pady=8).pack(fill="x", pady=(12, 4))
        FlatButton(left, "Serve next student (FIFO)", self.serve_next, bg=GREEN,
                   fg="white", font=(FONT, 10, "bold"), pady=8).pack(fill="x", pady=4)

        tk.Label(left, text="Undo (Stack)", bg=PANEL, fg=TEXT,
                 font=(FONT, 12, "bold"), anchor="w").pack(fill="x", pady=(18, 0))
        tk.Label(left, text="Last action done is the first one undone (LIFO).",
                 bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w").pack(fill="x", pady=4)
        FlatButton(left, "Undo last action", self.undo, pady=8).pack(fill="x", pady=4)

        tk.Label(right, text="Waiting now (front of the queue first)",
                 bg=PANEL, fg=TEXT, font=(FONT, 11, "bold"), anchor="w").pack(fill="x")
        self.queue_box = self._listbox(right, height=7)
        tk.Label(right, text="Undo stack (top first)", bg=PANEL, fg=TEXT,
                 font=(FONT, 11, "bold"), anchor="w").pack(fill="x", pady=(10, 0))
        self.undo_box = self._listbox(right, height=5)
        tk.Label(right, text="Recent activity (saved in local storage)",
                 bg=PANEL, fg=TEXT, font=(FONT, 11, "bold"), anchor="w").pack(
                     fill="x", pady=(10, 0))
        self.activity_box = self._listbox(right, height=7)

    def add_ticket(self):
        try:
            ticket_id = self.manager.add_ticket(int(self.t_roll.get()),
                                                self.t_issue.get())
        except (ValueError, TypeError) as err:
            self._fail(err if str(err) else "Roll number must be a number.")
            return
        self._say(f"Ticket #{ticket_id} joined the queue.")
        self.refresh_all()

    def serve_next(self):
        ticket = self.manager.serve_next()
        if ticket is None:
            self._say("The queue is empty - nobody is waiting.")
        else:
            student = self.manager.get_student(ticket["roll"])
            name = student.name if student else "?"
            self._say(f"Served ticket #{ticket['id']}: {name} - {ticket['issue']}")
        self.refresh_all()

    def undo(self):
        label = self.manager.undo()
        self._say(f"Undone: {label}" if label else "Nothing to undo.")
        self.refresh_all()

    def refresh_helpdesk(self):
        self.queue_box.delete(0, "end")
        waiting = self.manager.waiting_tickets()
        if not waiting:
            self.queue_box.insert("end", "  (queue is empty)")
        for i, t in enumerate(waiting):
            student = self.manager.get_student(t["roll"])
            name = student.name if student else "?"
            mark = "FRONT ->" if i == 0 else "       "
            self.queue_box.insert(
                "end", f"{mark} #{t['id']}  roll {t['roll']}  {name}  -  {t['issue']}")
        self.undo_box.delete(0, "end")
        labels = self.manager.undo_labels()
        if not labels:
            self.undo_box.insert("end", "  (nothing to undo yet)")
        for i, label in enumerate(labels):
            self.undo_box.insert("end", f"{'TOP ->' if i == 0 else '      '} {label}")
        self.activity_box.delete(0, "end")
        for a in self.manager.activity(12):
            self.activity_box.insert(
                "end", f"{a['created_at']}  {a['action']:<14} {a['detail']}")

    # ------------------------------------------------------------ routes
    def _build_routes(self, page):
        left = tk.Frame(page, bg=PANEL, width=300)
        left.pack(side="left", fill="y", padx=(12, 8), pady=10)
        left.pack_propagate(False)
        right = tk.Frame(page, bg=PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=10)

        tk.Label(left, text="Campus routes (Graph)", bg=PANEL, fg=TEXT,
                 font=(FONT, 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(left, text="Places are vertices, paths between them are edges. "
                            "BFS finds the shortest route; DFS explores deeply.",
                 bg=PANEL, fg=MUTED, font=(FONT, 9), anchor="w",
                 wraplength=280, justify="left").pack(fill="x", pady=4)
        self.r_from = tk.StringVar(value="Main Gate")
        self.r_to = tk.StringVar(value="Hostel")
        self._label(left, "From")
        self.from_box = self._combo(left, self.r_from, self.manager.locations())
        self._label(left, "To")
        self.to_box = self._combo(left, self.r_to, self.manager.locations())
        FlatButton(left, "Shortest route (BFS)", self.shortest_route, bg=BLUE,
                   fg="white", font=(FONT, 10, "bold"), pady=8).pack(
                       fill="x", pady=(12, 4))
        FlatButton(left, "Explore from here (DFS)", self.explore, pady=8).pack(
            fill="x", pady=4)

        tk.Label(left, text="Add a new path", bg=PANEL, fg=TEXT,
                 font=(FONT, 12, "bold"), anchor="w").pack(fill="x", pady=(18, 0))
        self.r_a = tk.StringVar()
        self.r_b = tk.StringVar()
        self._label(left, "Place A (new or existing)")
        self._entry(left, self.r_a)
        self._label(left, "Place B")
        self._entry(left, self.r_b)
        FlatButton(left, "Add path", self.add_route, bg=GREEN, fg="white",
                   pady=8).pack(fill="x", pady=(10, 4))

        self.route_info = tk.StringVar(value="Pick two places and ask for the route.")
        tk.Label(right, textvariable=self.route_info, bg=PANEL, fg=TEXT,
                 font=(FONT, 11), anchor="w", wraplength=620,
                 justify="left").pack(fill="x", pady=6)
        tk.Label(right, text="All paths on campus", bg=PANEL, fg=TEXT,
                 font=(FONT, 11, "bold"), anchor="w").pack(fill="x", pady=(12, 0))
        self.routes_box = self._listbox(right, height=16)

    def shortest_route(self):
        try:
            result = self.manager.shortest_route(self.r_from.get(), self.r_to.get())
        except ValueError as err:
            self._fail(err)
            return
        if result["path"]:
            self.route_info.set(
                "Shortest route (BFS):\n" + "  ->  ".join(result["path"]) +
                f"\n\n{result['stops']} path(s) to walk. BFS checked places in "
                f"this order: {', '.join(result['visited'])}")
        else:
            self.route_info.set("No route connects those places yet - add a path.")
        self.refresh_helpdesk()

    def explore(self):
        try:
            order = self.manager.explore_from(self.r_from.get())
        except ValueError as err:
            self._fail(err)
            return
        self.route_info.set(
            f"DFS exploration from {self.r_from.get()} (dives deep first):\n" +
            "  ->  ".join(order))

    def add_route(self):
        try:
            a, b = self.manager.add_route(self.r_a.get(), self.r_b.get())
        except ValueError as err:
            self._fail(err)
            return
        self._say(f"Path added: {a} - {b} (saved in local storage).")
        self.refresh_all()

    def refresh_routes(self):
        places = self.manager.locations()
        self.from_box.config(values=places)
        self.to_box.config(values=places)
        self.routes_box.delete(0, "end")
        for a, b in self.manager.routes():
            self.routes_box.insert("end", f"  {a}  <->  {b}")

    # ------------------------------------------------------------ reports
    def _build_reports(self, page):
        inner = tk.Frame(page, bg=PANEL)
        inner.pack(fill="both", expand=True, padx=14, pady=12)
        tk.Label(inner, text="Reports & local storage", bg=PANEL, fg=TEXT,
                 font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text="Students, tickets, routes and activity live in a "
                             "local SQLite database, so nothing is lost when "
                             "the app closes. A report writes a readable .txt "
                             "summary and a .csv merit list you can open in Excel.",
                 bg=PANEL, fg=MUTED, font=(FONT, 10), anchor="w",
                 wraplength=760, justify="left").pack(fill="x", pady=6)
        self.summary_text = tk.Text(inner, bg=PANEL_DARK, fg=TEXT, relief="flat",
                                    font=(MONO, 11), height=13,
                                    highlightthickness=0)
        self.summary_text.pack(fill="both", expand=True, pady=8)
        row = tk.Frame(inner, bg=PANEL)
        row.pack(fill="x")
        FlatButton(row, "Generate report (.txt + .csv)", self.generate_report,
                   bg=BLUE, fg="white", font=(FONT, 10, "bold"), pady=9).pack(
                       side="left", padx=(0, 8))
        FlatButton(row, "Choose report folder...", self.choose_folder,
                   pady=9).pack(side="left")
        self.report_folder = real_world.DEFAULT_REPORTS

    def refresh_reports(self):
        s = self.manager.summary()
        topper = s["topper"]
        lines = [
            f"Total students   : {s['total_students']}",
            f"Average CGPA     : {s['average_cgpa']:.2f}",
            f"Average marks    : {s['average_marks']:.1f}",
            f"Topper           : {topper.name} (roll {topper.roll}, "
            f"CGPA {topper.cgpa:.2f})" if topper else "Topper           : -",
            "",
            "Students per department:",
        ]
        lines += [f"  {d}: {n}" for d, n in sorted(s["departments"].items())]
        lines += [
            "",
            f"Help desk        : {s['waiting_tickets']} waiting, "
            f"{s['served_tickets']} served",
            f"Campus graph     : {s['locations']} places, {s['routes']} paths",
            f"BST roll index   : {self.manager.rolls_in_bst_order()}",
            f"Database         : {self.manager.db_path}",
            f"Report folder    : {self.report_folder}",
        ]
        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("1.0", "\n".join(lines))

    def choose_folder(self):
        folder = filedialog.askdirectory(title="Where should reports go?")
        if folder:
            self.report_folder = folder
            self.refresh_reports()

    def generate_report(self):
        try:
            txt_path, csv_path, _summary = self.manager.generate_report(
                self.report_folder)
        except OSError as err:
            self._fail(f"The report could not be written:\n{err}")
            return
        self._say(f"Report saved: {os.path.basename(txt_path)} + "
                  f"{os.path.basename(csv_path)}")
        messagebox.showinfo("Report ready",
                            f"Saved in {self.report_folder}:\n\n"
                            f"- {os.path.basename(txt_path)}\n"
                            f"- {os.path.basename(csv_path)}")
        self.refresh_all()

    # ------------------------------------------------------------ refresh
    def refresh_all(self):
        self.show_students(self.manager.students(),
                           "All students, roll order. Sort or search above.")
        self.refresh_helpdesk()
        self.refresh_routes()
        self.refresh_reports()
