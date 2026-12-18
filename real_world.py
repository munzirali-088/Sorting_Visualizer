"""
real_world.py - Smart Campus Manager (the real-world side of this project)
--------------------------------------------------------------------------

The visualizer teaches every data structure on its own. This module puts
them ALL to work together in one real problem: running a university campus.

    Sorting algorithms  -> rank students by CGPA / marks / name / roll no.
                           (any of the 9 algorithms from sorting.py can be
                           picked, and we count its comparisons / swaps)
    Linear + Binary     -> find a student by roll number
    BST (Tree)          -> a roll-number index; in-order traversal gives the
                           students in sorted roll order for free
    Queue               -> the student help-desk: first come, first served
    Stack               -> Undo: the last action done is the first one undone
    Graph + BFS         -> shortest walking route between campus places
    Graph + DFS         -> explore every place reachable from one spot
    SQLite              -> local storage: everything survives closing the app
    Reports             -> a .txt summary + a .csv of the students, including
                           how every sorting algorithm performed on real data

This file has NO Tkinter code, so it can be tested on its own
(see tests/test_real_world.py). The window lives in real_world_ui.py.
"""

import csv
import os
import sqlite3
import time
from dataclasses import asdict, dataclass

import sorting
from structures import BST, Graph, Queue, Stack

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "data", "campus.db")
DEFAULT_REPORTS = os.path.join(BASE_DIR, "reports")

SORT_FIELDS = ("cgpa", "marks", "name", "roll", "semester")
SEARCH_METHODS = ("Linear Search", "Binary Search", "BST Search")

# Sample campus so the system is useful the first time it is opened.
SEED_STUDENTS = [
    # roll, name, department, semester, cgpa, marks
    (101, "Munzir Hussain", "Artificial Intelligence", 7, 3.62, 88),
    (102, "Ayesha Khan", "Artificial Intelligence", 7, 3.91, 94),
    (103, "Bilal Ahmed", "Computer Science", 5, 3.25, 76),
    (104, "Fatima Noor", "Artificial Intelligence", 7, 3.78, 91),
    (105, "Hassan Raza", "Software Engineering", 3, 2.94, 68),
    (106, "Iqra Bibi", "Computer Science", 5, 3.54, 85),
    (107, "Usman Tariq", "Artificial Intelligence", 7, 3.10, 73),
    (108, "Zainab Ali", "Software Engineering", 3, 3.84, 92),
    (109, "Ali Hamza", "Computer Science", 1, 3.40, 81),
    (110, "Maryam Shahid", "Artificial Intelligence", 5, 3.67, 89),
]

SEED_ROUTES = [
    ("Main Gate", "Admin Block"), ("Main Gate", "Parking"),
    ("Admin Block", "Library"), ("Admin Block", "AI Department"),
    ("Library", "AI Department"), ("Library", "Cafeteria"),
    ("AI Department", "Computer Labs"), ("Computer Labs", "Hostel"),
    ("Cafeteria", "Hostel"), ("Cafeteria", "Sports Ground"),
    ("Parking", "Sports Ground"), ("Sports Ground", "Hostel"),
]


@dataclass
class Student:
    roll: int
    name: str
    department: str
    semester: int
    cgpa: float
    marks: int

    def as_row(self):
        return (self.roll, self.name, self.department,
                self.semester, f"{self.cgpa:.2f}", self.marks)


class CampusManager:
    """One campus: students, help-desk queue, undo stack and route graph,
    all stored locally in SQLite."""

    def __init__(self, db_path=DEFAULT_DB):
        self.db_path = db_path
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row
        self._create_tables()
        self.undo_stack = Stack(capacity=200)   # LIFO: undo the latest first
        if self._count("students") == 0:
            self._seed()
        self._rebuild_indexes()

    # ---------------------------------------------------------- storage
    def _create_tables(self):
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                roll INTEGER PRIMARY KEY, name TEXT NOT NULL,
                department TEXT NOT NULL, semester INTEGER NOT NULL,
                cgpa REAL NOT NULL, marks INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT, roll INTEGER NOT NULL,
                issue TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting',
                created_at TEXT NOT NULL, served_at TEXT);
            CREATE TABLE IF NOT EXISTS routes (
                a TEXT NOT NULL, b TEXT NOT NULL, PRIMARY KEY (a, b));
            CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
                detail TEXT NOT NULL, created_at TEXT NOT NULL);
        """)
        self.db.commit()

    def _seed(self):
        self.db.executemany("INSERT INTO students VALUES (?,?,?,?,?,?)", SEED_STUDENTS)
        for a, b in SEED_ROUTES:
            self.db.execute("INSERT OR IGNORE INTO routes VALUES (?,?)", (a, b))
        self.db.commit()
        self._log("seed", "Sample campus data created")

    def _count(self, table):
        return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def _log(self, action, detail):
        self.db.execute(
            "INSERT INTO activity (action, detail, created_at) VALUES (?,?,?)",
            (action, detail, time.strftime("%Y-%m-%d %H:%M:%S")))
        self.db.commit()

    def activity(self, limit=30):
        rows = self.db.execute(
            "SELECT action, detail, created_at FROM activity "
            "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

    def close(self):
        self.db.close()

    # ------------------------------------------------- in-memory indexes
    def _rebuild_indexes(self):
        """Rebuild the BST index, help-desk Queue and campus Graph from the
        database, so memory and local storage always agree."""
        self.bst = BST()
        rolls = [s.roll for s in self.students()]
        # Insert middle-first so the tree stays balanced (inserting in roll
        # order would make a straight line - the classic BST worst case).
        def insert_balanced(values):
            if not values:
                return
            mid = len(values) // 2
            self.bst.insert(values[mid])
            insert_balanced(values[:mid])
            insert_balanced(values[mid + 1:])
        insert_balanced(rolls)

        self.queue = Queue(capacity=1000)
        for t in self.waiting_tickets():
            self.queue.enqueue(t["id"])

        self.graph = Graph()
        for a, b in self.routes():
            self.graph.add_edge(a, b)

    # ---------------------------------------------------------- students
    def students(self):
        rows = self.db.execute("SELECT * FROM students ORDER BY roll").fetchall()
        return [Student(**dict(r)) for r in rows]

    def get_student(self, roll):
        row = self.db.execute(
            "SELECT * FROM students WHERE roll = ?", (roll,)).fetchone()
        return Student(**dict(row)) if row else None

    @staticmethod
    def _validate(student):
        if student.roll <= 0:
            raise ValueError("Roll number must be positive.")
        if not student.name.strip():
            raise ValueError("Name cannot be empty.")
        if not 1 <= student.semester <= 8:
            raise ValueError("Semester must be between 1 and 8.")
        if not 0.0 <= student.cgpa <= 4.0:
            raise ValueError("CGPA must be between 0.00 and 4.00.")
        if not 0 <= student.marks <= 100:
            raise ValueError("Marks must be between 0 and 100.")

    def add_student(self, student, _undo=True):
        self._validate(student)
        if self.get_student(student.roll):
            raise ValueError(f"Roll number {student.roll} already exists.")
        self.db.execute("INSERT INTO students VALUES (?,?,?,?,?,?)",
                        (student.roll, student.name.strip(), student.department,
                         student.semester, student.cgpa, student.marks))
        self.db.commit()
        self.bst.insert(student.roll)
        if _undo:
            self.undo_stack.push(("add_student", asdict(student),
                                  f"Add student {student.roll} ({student.name})"))
        self._log("add_student", f"{student.roll} {student.name}")
        return student

    def delete_student(self, roll, _undo=True):
        student = self.get_student(roll)
        if student is None:
            raise ValueError(f"No student with roll number {roll}.")
        self.db.execute("DELETE FROM students WHERE roll = ?", (roll,))
        self.db.commit()
        self._rebuild_indexes()
        if _undo:
            self.undo_stack.push(("delete_student", asdict(student),
                                  f"Delete student {roll} ({student.name})"))
        self._log("delete_student", f"{roll} {student.name}")
        return student

    # ----------------------------------------------------------- sorting
    def sort_students(self, field="cgpa", algorithm="Merge Sort", descending=False):
        """Sort the real student records with one of the visualizer's own
        algorithms. Returns (sorted_students, stats).

        Comparison sorts run on (key, roll) pairs so equal keys still keep
        every student. Counting / Radix sort need plain non-negative ints,
        so numeric keys are scaled (CGPA x100) and given a unique
        tie-breaker; a name cannot be counting-sorted, and we say so."""
        if field not in SORT_FIELDS:
            raise ValueError(f"Cannot sort by {field!r}; use one of {SORT_FIELDS}.")
        if algorithm not in sorting.ALGORITHMS:
            raise ValueError(f"Unknown algorithm {algorithm!r}.")
        students = self.students()
        if not students:
            return [], {"algorithm": algorithm, "field": field, "comparisons": 0,
                        "swaps": 0, "writes": 0, "time_ms": 0.0, "n": 0}

        def key_of(s):
            return s.name.lower() if field == "name" else getattr(s, field)

        if algorithm in ("Counting Sort", "Radix Sort"):
            if field == "name":
                raise ValueError(
                    f"{algorithm} works on numbers only - pick a numeric field "
                    "(cgpa, marks, roll, semester) or a comparison sort for names.")
            scale = 100 if field == "cgpa" else 1
            ranks = {s.roll: i for i, s in enumerate(students)}
            data = [int(round(key_of(s) * scale)) * (len(students) + 1) + ranks[s.roll]
                    for s in students]
            by_rank = {ranks[s.roll]: s for s in students}
            decode = lambda values: [by_rank[v % (len(students) + 1)] for v in values]
        else:
            data = [(key_of(s), s.roll) for s in students]
            by_roll = {s.roll: s for s in students}
            decode = lambda pairs: [by_roll[roll] for _key, roll in pairs]

        stats = {"comparisons": 0, "swaps": 0, "writes": 0}
        start = time.perf_counter()
        for event in sorting.ALGORITHMS[algorithm](data):
            if event[0] == "compare":
                stats["comparisons"] += 1
            elif event[0] == "swap":
                stats["swaps"] += 1
            elif event[0] == "write":
                stats["writes"] += 1
        stats["time_ms"] = (time.perf_counter() - start) * 1000

        result = decode(data)
        if descending:
            result.reverse()
        stats.update(algorithm=algorithm, field=field, n=len(students),
                     descending=descending)
        self._log("sort", f"{algorithm} by {field}"
                          f"{' (desc)' if descending else ''}: "
                          f"{stats['comparisons']} comparisons")
        return result, stats

    def compare_sorting_algorithms(self, field="marks"):
        """Run every sorting algorithm on the same real data (for reports).
        Counting/Radix are skipped for names, with the reason kept."""
        rows = []
        for name in sorting.ALGORITHMS:
            try:
                _result, stats = self.sort_students(field, name)
                rows.append(stats)
            except ValueError as err:
                rows.append({"algorithm": name, "field": field, "error": str(err)})
        return rows

    # ---------------------------------------------------------- searching
    def search_student(self, roll, method="Binary Search"):
        """Find one student by roll number three ways, so the difference is
        visible: Linear (check everyone), Binary (halve a sorted list) and
        BST (walk down the tree). Returns a dict with the student (or None),
        how many checks it took, and the path that was visited."""
        if method not in SEARCH_METHODS:
            raise ValueError(f"Unknown search method {method!r}.")
        start = time.perf_counter()
        checks, path, found_roll = 0, [], None

        if method == "BST Search":
            path, found = self.bst.search(roll)
            checks = len(path)
            found_roll = roll if found else None
        else:
            rolls = [s.roll for s in self.students()]      # already roll-sorted
            for event in sorting.SEARCHES[method](rolls, roll):
                if event[0] == "search_check":
                    checks += 1
                    path.append(event[2])
                elif event[0] == "found":
                    found_roll = rolls[event[1]]

        return {"student": self.get_student(found_roll) if found_roll else None,
                "method": method, "checks": checks, "path": path,
                "time_ms": (time.perf_counter() - start) * 1000}

    def search_by_name(self, text):
        """Linear search over names (names are not sorted, so binary search
        and the BST cannot help here - that itself is the lesson)."""
        text = text.strip().lower()
        return [s for s in self.students() if text in s.name.lower()]

    def rolls_in_bst_order(self):
        """In-order traversal of the BST = roll numbers in sorted order."""
        return self.bst.inorder()

    # ------------------------------------------------- help desk (Queue)
    def waiting_tickets(self):
        rows = self.db.execute(
            "SELECT * FROM tickets WHERE status = 'waiting' ORDER BY id").fetchall()
        return [dict(r) for r in rows]

    def add_ticket(self, roll, issue, _undo=True):
        if self.get_student(roll) is None:
            raise ValueError(f"No student with roll number {roll}.")
        if not issue.strip():
            raise ValueError("Write the issue first (e.g. 'Fee challan').")
        cur = self.db.execute(
            "INSERT INTO tickets (roll, issue, created_at) VALUES (?,?,?)",
            (roll, issue.strip(), time.strftime("%Y-%m-%d %H:%M:%S")))
        self.db.commit()
        ticket_id = cur.lastrowid
        self.queue.enqueue(ticket_id)
        if _undo:
            self.undo_stack.push(("add_ticket", ticket_id,
                                  f"Help-desk ticket #{ticket_id} for roll {roll}"))
        self._log("add_ticket", f"#{ticket_id} roll {roll}: {issue.strip()}")
        return ticket_id

    def serve_next(self, _undo=True):
        """FIFO: the student who came first is served first."""
        if self.queue.is_empty():
            return None
        ticket_id = self.queue.dequeue()
        row = self.db.execute(
            "SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        self.db.execute(
            "UPDATE tickets SET status = 'served', served_at = ? WHERE id = ?",
            (time.strftime("%Y-%m-%d %H:%M:%S"), ticket_id))
        self.db.commit()
        if _undo:
            self.undo_stack.push(("serve_ticket", ticket_id,
                                  f"Serve ticket #{ticket_id} (roll {row['roll']})"))
        self._log("serve_ticket", f"#{ticket_id} roll {row['roll']}: {row['issue']}")
        return dict(row)

    # ------------------------------------------------------------ routes
    def routes(self):
        rows = self.db.execute("SELECT a, b FROM routes ORDER BY a, b").fetchall()
        return [(r["a"], r["b"]) for r in rows]

    def locations(self):
        return self.graph.vertices()

    def add_route(self, a, b, _undo=True):
        a, b = a.strip(), b.strip()
        if not a or not b or a == b:
            raise ValueError("Give two different places.")
        pair = tuple(sorted((a, b)))
        if pair in [tuple(sorted(r)) for r in self.routes()]:
            raise ValueError(f"{a} and {b} are already connected.")
        self.db.execute("INSERT INTO routes VALUES (?,?)", pair)
        self.db.commit()
        self.graph.add_edge(a, b)
        if _undo:
            self.undo_stack.push(("add_route", pair, f"Add route {a} - {b}"))
        self._log("add_route", f"{a} - {b}")
        return pair

    def shortest_route(self, start, goal):
        """BFS over the campus graph (a Queue explores level by level, so the
        first time we reach the goal it is by the shortest path)."""
        if start not in self.graph.adj or goal not in self.graph.adj:
            raise ValueError("Pick both places from the campus list.")
        parents = {start: None}
        visited_order = []
        queue = Queue(capacity=1000)
        queue.enqueue(start)
        while not queue.is_empty():
            place = queue.dequeue()
            visited_order.append(place)
            if place == goal:
                break
            for nxt in sorted(self.graph.adj[place]):
                if nxt not in parents:
                    parents[nxt] = place
                    queue.enqueue(nxt)
        if goal not in parents:
            return {"path": [], "visited": visited_order, "stops": None}
        path, place = [], goal
        while place is not None:
            path.append(place)
            place = parents[place]
        path.reverse()
        return {"path": path, "visited": visited_order, "stops": len(path) - 1}

    def explore_from(self, start):
        """DFS order (a Stack dives deep first) - every reachable place."""
        if start not in self.graph.adj:
            raise ValueError("Pick a place from the campus list.")
        return [v for kind, v, _s, _o in self.graph.dfs(start) if kind == "visit"]

    # -------------------------------------------------------- undo (Stack)
    def undo_labels(self):
        """What is on the undo stack, top (next to undo) first."""
        return [label for _kind, _data, label in reversed(self.undo_stack.items)]

    def undo(self):
        """LIFO: reverse the most recent action. Returns its label, or None
        when there is nothing to undo."""
        if self.undo_stack.is_empty():
            return None
        kind, data, label = self.undo_stack.pop()
        if kind == "add_student":
            self.delete_student(data["roll"], _undo=False)
        elif kind == "delete_student":
            self.add_student(Student(**data), _undo=False)
        elif kind == "add_ticket":
            self.db.execute("DELETE FROM tickets WHERE id = ?", (data,))
            self.db.commit()
            self._rebuild_indexes()
        elif kind == "serve_ticket":
            self.db.execute(
                "UPDATE tickets SET status = 'waiting', served_at = NULL "
                "WHERE id = ?", (data,))
            self.db.commit()
            self._rebuild_indexes()
        elif kind == "add_route":
            self.db.execute("DELETE FROM routes WHERE a = ? AND b = ?", data)
            self.db.commit()
            self._rebuild_indexes()
        self._log("undo", label)
        return label

    # ------------------------------------------------------------ reports
    def summary(self):
        students = self.students()
        departments = {}
        for s in students:
            departments[s.department] = departments.get(s.department, 0) + 1
        topper = max(students, key=lambda s: s.cgpa) if students else None
        return {
            "total_students": len(students),
            "average_cgpa": round(sum(s.cgpa for s in students) / len(students), 2)
                            if students else 0.0,
            "average_marks": round(sum(s.marks for s in students) / len(students), 1)
                             if students else 0.0,
            "topper": topper,
            "departments": departments,
            "waiting_tickets": len(self.waiting_tickets()),
            "served_tickets": self.db.execute(
                "SELECT COUNT(*) FROM tickets WHERE status = 'served'").fetchone()[0],
            "locations": len(self.locations()),
            "routes": len(self.routes()),
        }

    def generate_report(self, folder=DEFAULT_REPORTS):
        """Write a human-readable .txt report and a students .csv into
        `folder` (created if needed). Returns (txt_path, csv_path, summary)."""
        os.makedirs(folder, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        txt_path = os.path.join(folder, f"campus_report_{stamp}.txt")
        csv_path = os.path.join(folder, f"students_{stamp}.csv")
        summary = self.summary()
        ranked, _stats = self.sort_students("cgpa", "Merge Sort", descending=True)

        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["rank", "roll", "name", "department",
                             "semester", "cgpa", "marks"])
            for rank, s in enumerate(ranked, 1):
                writer.writerow([rank, s.roll, s.name, s.department,
                                 s.semester, f"{s.cgpa:.2f}", s.marks])

        lines = [
            "SMART CAMPUS MANAGER - REPORT",
            "=" * 60,
            f"Generated : {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Database  : {self.db_path}",
            "",
            f"Total students   : {summary['total_students']}",
            f"Average CGPA     : {summary['average_cgpa']:.2f}",
            f"Average marks    : {summary['average_marks']:.1f}",
        ]
        if summary["topper"]:
            t = summary["topper"]
            lines.append(f"Topper           : {t.name} (roll {t.roll}, CGPA {t.cgpa:.2f})")
        lines += ["", "Students per department:"]
        lines += [f"  {dept}: {n}" for dept, n in sorted(summary["departments"].items())]
        lines += [
            "",
            f"Help desk        : {summary['waiting_tickets']} waiting, "
            f"{summary['served_tickets']} served",
            f"Campus graph     : {summary['locations']} places, "
            f"{summary['routes']} routes",
            "",
            "MERIT LIST (Merge Sort by CGPA, highest first)",
            "-" * 60,
        ]
        lines += [f"{rank:>3}. roll {s.roll:<5} {s.name:<22} "
                  f"CGPA {s.cgpa:.2f}  marks {s.marks}"
                  for rank, s in enumerate(ranked, 1)]
        lines += ["", "SORTING ALGORITHMS ON THIS REAL DATA (by marks)", "-" * 60,
                  f"{'algorithm':<18}{'comparisons':>13}{'swaps':>8}"
                  f"{'writes':>8}{'time (ms)':>11}"]
        for row in self.compare_sorting_algorithms("marks"):
            if "error" in row:
                lines.append(f"{row['algorithm']:<18}  {row['error']}")
            else:
                lines.append(f"{row['algorithm']:<18}{row['comparisons']:>13}"
                             f"{row['swaps']:>8}{row['writes']:>8}"
                             f"{row['time_ms']:>11.3f}")
        lines += ["", "RECENT ACTIVITY", "-" * 60]
        lines += [f"{a['created_at']}  {a['action']:<14} {a['detail']}"
                  for a in self.activity(15)]

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        self._log("report", os.path.basename(txt_path))
        return txt_path, csv_path, summary
