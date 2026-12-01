"""
study.py - the Study window: learn every topic and practise exam questions.
"""

import random
import tkinter as tk

import quiz
import study_content as content
from theme import (BG, BLUE, DONE, FONT, GREEN, INPUT, MUTED, ON_YELLOW, ORANGE, PANEL, PANEL_DARK,
                   RED, TEXT, YELLOW, FlatButton, ScrollFrame)

TOPIC_QUIZ = {          # topic -> kind of random question that fits it
    "Bubble Sort": "bubble", "Selection Sort": "selection", "Insertion Sort": "insertion",
    "Merge Sort": "merge", "Quick Sort": "quick", "Binary Search": "binary",
    "Binary Search Tree (BST)": "tree", "Stack": "stack", "Hash Table": "hash",
    "Priority Queue (Heap)": "heap",
}


class QuizPanel(tk.Frame):
    """Shows one question at a time, checks the answer, explains it, keeps the score."""

    def __init__(self, master):
        super().__init__(master, bg=PANEL)
        self.questions, self.index, self.score, self.answered, self.wrong = [], 0, 0, False, []
        self.title = ""
        self.on_back = None

        bar = tk.Frame(self, bg=PANEL)
        bar.pack(fill="x", padx=26, pady=(18, 0))
        self.title_lbl = tk.Label(bar, text="", bg=PANEL, fg=BLUE, font=(FONT, 17, "bold"))
        self.title_lbl.pack(side="left")
        self.score_lbl = tk.Label(bar, text="", bg=PANEL, fg=GREEN, font=(FONT, 12, "bold"))
        self.score_lbl.pack(side="right")
        self.prog_lbl = tk.Label(bar, text="", bg=PANEL, fg=MUTED, font=(FONT, 11))
        self.prog_lbl.pack(side="right", padx=18)

        self.meter = tk.Canvas(self, height=8, bg=PANEL_DARK, highlightthickness=0)
        self.meter.pack(fill="x", padx=26, pady=(10, 0))

        self.body = tk.Frame(self, bg=PANEL)
        self.body.pack(fill="both", expand=True, padx=26, pady=10)

    # ------------------------------------------------------------- flow
    def start(self, title, questions):
        self.title, self.questions = title, questions
        self.index = self.score = 0
        self.wrong = []
        self.title_lbl.config(text=title)
        self._show()

    def _clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

    def _meter(self):
        self.meter.update_idletasks()
        w = max(self.meter.winfo_width(), 10)
        self.meter.delete("all")
        done = self.index + (1 if self.answered else 0)
        self.meter.create_rectangle(0, 0, w * done / max(len(self.questions), 1), 8, fill=BLUE, outline="")

    def _show(self):
        self._clear_body()
        self.answered = False
        q = self.questions[self.index]
        self.prog_lbl.config(text=f"Question {self.index + 1} of {len(self.questions)}")
        self.score_lbl.config(text=f"Score: {self.score}")
        self._meter()
        tags = tk.Frame(self.body, bg=PANEL)
        tags.pack(fill="x")
        tk.Label(tags, text=q["topic"].upper(), bg=PANEL, fg=MUTED, font=(FONT, 9, "bold")).pack(side="left")
        if q.get("trap"):
            tk.Label(tags, text="  COMMON EXAM TRAP  ", bg=ORANGE, fg=ON_YELLOW, font=(FONT, 9, "bold")).pack(side="left", padx=10)
        if q.get("dynamic"):
            tk.Label(tags, text="  NEW RANDOM QUESTION  ", bg=BLUE, fg="white", font=(FONT, 9, "bold")).pack(side="left", padx=10)
        tk.Label(self.body, text=q["q"], bg=PANEL, fg=TEXT, font=(FONT, 15, "bold"), justify="left",
                 anchor="w", wraplength=760).pack(fill="x", pady=(10, 14))
        self.option_btns = []
        for i, opt in enumerate(q["options"]):
            b = FlatButton(self.body, f"{'ABCD'[i]})   {opt}", lambda i=i: self.answer(i), anchor="w",
                           padx=16, pady=11, font=(FONT, 12))
            b.config(justify="left", wraplength=740)
            b.pack(fill="x", pady=4)
            self.option_btns.append(b)
        self.feedback = tk.Frame(self.body, bg=PANEL)
        self.feedback.pack(fill="x", pady=(12, 0))
        tk.Label(self.body, text="Tip: press 1, 2, 3 or 4 to answer and Enter for the next question.",
                 bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="bottom", anchor="w")

    def answer(self, choice):
        if self.answered or not self.questions:
            return
        self.answered = True
        q = self.questions[self.index]
        right = choice == q["answer"]
        if right:
            self.score += 1
        else:
            self.wrong.append((q, choice))
        for i, b in enumerate(self.option_btns):
            b.command = None
            b.config(cursor="arrow")
            if i == q["answer"]:
                b.set_colors(DONE, "white")
            elif i == choice:
                b.set_colors(RED, "white")
        tk.Label(self.feedback, text="✔  Correct!" if right else "✘  Not quite.  The right answer is "
                 f"{'ABCD'[q['answer']]}.", bg=PANEL, fg=DONE if right else RED,
                 font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(self.feedback, text=q["why"], bg=PANEL, fg=TEXT, font=(FONT, 11), justify="left",
                 anchor="w", wraplength=760).pack(fill="x", pady=(4, 8))
        last = self.index == len(self.questions) - 1
        FlatButton(self.feedback, "See my result  →" if last else "Next question  →", self.next,
                   bg=BLUE, fg="white", font=(FONT, 12, "bold"), padx=22, pady=9).pack(anchor="w")
        self.score_lbl.config(text=f"Score: {self.score}")
        self._meter()

    def next(self):
        if not self.answered:
            return
        if self.index >= len(self.questions) - 1:
            self._result()
        else:
            self.index += 1
            self._show()

    def _result(self):
        self._clear_body()
        total = len(self.questions)
        percent = round(100 * self.score / total)
        self.prog_lbl.config(text="Finished")
        self.index = total
        self.answered = False
        self._meter()
        msg = ("Excellent! You are exam ready." if percent >= 90 else
               "Very good. Review the questions you missed." if percent >= 70 else
               "Keep practising. Read the topics again and retry." if percent >= 50 else
               "Do not worry: study the topics below and try again.")
        tk.Label(self.body, text=f"{self.score} / {total}   ({percent}%)", bg=PANEL,
                 fg=DONE if percent >= 70 else ORANGE, font=(FONT, 34, "bold")).pack(pady=(10, 0))
        tk.Label(self.body, text=msg, bg=PANEL, fg=TEXT, font=(FONT, 13)).pack(pady=(0, 12))
        row = tk.Frame(self.body, bg=PANEL)
        row.pack()
        FlatButton(row, "Try again (new questions)", self._again, bg=BLUE, fg="white", padx=18, pady=9).pack(side="left", padx=6)
        if self.on_back:
            FlatButton(row, "Back to topics", self.on_back, padx=18, pady=9).pack(side="left", padx=6)
        if self.wrong:
            tk.Label(self.body, text="Questions you missed:", bg=PANEL, fg=ORANGE, font=(FONT, 12, "bold"),
                     anchor="w").pack(fill="x", pady=(16, 4))
            box = tk.Text(self.body, bg=PANEL_DARK, fg=TEXT, relief="flat", wrap="word", font=(FONT, 10),
                          padx=12, pady=8, highlightthickness=0, height=10)
            box.pack(fill="both", expand=True)
            box.tag_config("q", foreground=YELLOW, font=(FONT, 10, "bold"))
            box.tag_config("a", foreground=DONE)
            for q, chosen in self.wrong:
                box.insert("end", q["q"].replace("\n", "  ") + "\n", "q")
                box.insert("end", f"Your answer: {q['options'][chosen]}\n")
                box.insert("end", f"Correct answer: {q['options'][q['answer']]}\n", "a")
                box.insert("end", q["why"] + "\n\n")
            box.config(state="disabled")

    def _again(self):
        if getattr(self, "regenerate", None):
            self.start(self.title, self.regenerate())
        else:
            qs = list(self.questions)
            random.shuffle(qs)
            self.start(self.title, qs)


class StudyWindow(tk.Toplevel):
    def __init__(self, master, app=None):
        super().__init__(master)
        self.app = app
        self.title("Study Guide & Exam Questions")
        self.configure(bg=BG)
        w, h = min(1220, self.winfo_screenwidth() - 40), min(800, self.winfo_screenheight() - 80)
        self.geometry(f"{w}x{h}+30+20")
        self.minsize(900, 560)
        self.topic_btns = {}
        self.current = None
        self.topics = {t[1]: t for t in content.TOPICS}
        self.order = [t[1] for t in content.TOPICS]

        tk.Label(self, text="Study Guide & Exam Questions", bg=BG, fg=BLUE, font=(FONT, 20, "bold")).pack(pady=(10, 6))
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        side = ScrollFrame(main)
        side.pack(side="left", fill="y", padx=(0, 12))
        side.canvas.config(width=262)
        self.right = tk.Frame(main, bg=PANEL)
        self.right.pack(side="left", fill="both", expand=True)

        self._build_sidebar(side.inner)
        self._build_topic_view()
        self.quiz = QuizPanel(self.right)
        self.quiz.on_back = self.show_home
        self.bind("<Key>", self._key)
        self.bind("<Escape>", lambda e: self.destroy())
        self.show_home()

    # ---------------------------------------------------------- sidebar
    def _build_sidebar(self, parent):
        def head(text, color=ORANGE):
            tk.Label(parent, text=text, bg=PANEL, fg=color, font=(FONT, 9, "bold"),
                     anchor="w").pack(fill="x", padx=14, pady=(14, 4))

        home = FlatButton(parent, "Home", self.show_home, anchor="w", padx=14, pady=8)
        home.pack(fill="x", padx=12, pady=(12, 2))
        head("QUIZ ZONE")
        for text, cmd, color in (
                ("Exam Quiz  (10 questions)", lambda: self.start_quiz("exam"), BLUE),
                ("Trap Questions", lambda: self.start_quiz("traps"), BLUE),
                ("Pass-by-Pass Quiz (random data)", lambda: self.start_quiz("pass"), BLUE),
                ("Mixed Challenge  (20)", lambda: self.start_quiz("mixed"), BLUE)):
            FlatButton(parent, text, cmd, bg=color, fg="white", anchor="w", padx=14, pady=8).pack(fill="x", padx=12, pady=2)
        group = None
        for g, name, item, sections in content.TOPICS:
            if g != group:
                head(g)
                group = g
            b = FlatButton(parent, name, lambda n=name: self.show_topic(n), anchor="w", padx=14, pady=7)
            b.pack(fill="x", padx=12, pady=1)
            self.topic_btns[name] = b
        tk.Frame(parent, bg=PANEL, height=14).pack()

    def _select(self, name):
        for n, b in self.topic_btns.items():
            b.set_colors(BLUE if n == name else INPUT, "white" if n == name else TEXT)

    # ------------------------------------------------------- topic view
    def _build_topic_view(self):
        self.topic_view = tk.Frame(self.right, bg=PANEL)
        self.btn_bar = tk.Frame(self.topic_view, bg=PANEL)           # packed first so it is never squeezed out
        self.btn_bar.pack(side="bottom", fill="x", padx=18, pady=12)
        holder = tk.Frame(self.topic_view, bg=PANEL)
        holder.pack(fill="both", expand=True, padx=14, pady=(12, 0))
        scroll = tk.Scrollbar(holder)
        scroll.pack(side="right", fill="y")
        self.text = tk.Text(holder, bg=PANEL, fg=TEXT, relief="flat", wrap="word", font=(FONT, 12),
                            padx=18, pady=8, highlightthickness=0, yscrollcommand=scroll.set,
                            spacing1=2, spacing3=4, cursor="arrow")
        self.text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.text.yview)
        t = self.text
        t.tag_config("title", font=(FONT, 24, "bold"), foreground=BLUE, spacing3=2)
        t.tag_config("group", font=(FONT, 10, "bold"), foreground=MUTED, spacing3=12)
        t.tag_config("heading", font=(FONT, 14, "bold"), foreground=ORANGE, spacing1=14, spacing3=4)
        t.tag_config("body", font=(FONT, 12), foreground=TEXT, lmargin1=4, lmargin2=4)
        t.tag_config("bullet", font=(FONT, 12), foreground=TEXT, lmargin1=14, lmargin2=34)
        t.tag_config("cx", font=(FONT, 12, "bold"), foreground=GREEN, lmargin1=4, lmargin2=4)
        t.tag_config("tip", font=(FONT, 12), foreground=YELLOW, lmargin1=14, lmargin2=34)
        t.tag_config("big", font=(FONT, 13), foreground=TEXT, lmargin1=4, lmargin2=4, spacing3=8)

    def _switch(self, which):
        self.topic_view.pack_forget()
        self.quiz.pack_forget()
        (self.topic_view if which == "topic" else self.quiz).pack(fill="both", expand=True)

    def _write(self, fn):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        fn(self.text)
        self.text.config(state="disabled")
        self.text.yview_moveto(0)

    def show_home(self):
        self.current = None
        self._select(None)
        self._switch("topic")
        n_trap = sum(1 for q in content.QUESTIONS if q["trap"])

        def fill(t):
            t.insert("end", "Welcome!\n", "title")
            t.insert("end", "LEARN, PRACTISE, PASS\n", "group")
            t.insert("end", f"This window has {len(content.TOPICS)} topics and {len(content.QUESTIONS)} built-in exam "
                            f"questions ({n_trap} of them are classic TRAP questions that students lose marks on), "
                            f"plus random questions that are different every time.\n\n", "big")
            t.insert("end", "How to use it\n", "heading")
            for line in ("• Pick a topic on the left to read what it is, how it works, its complexity and the exam tips.",
                         "• Press  'Open in visualizer'  to watch the same topic animated in the main window.",
                         "• Press  'Show code'  to see the real source code of the topic.",
                         "• Use the blue QUIZ ZONE buttons for an exam-style test with a score and explanations.",
                         "• 'Pass-by-Pass Quiz' asks things like: What will the array look like after pass 2?  "
                         "The data is random every time, and the answer is calculated by the real algorithm."):
                t.insert("end", line + "\n", "bullet")
            t.insert("end", "Where the exam questions come from\n", "heading")
            t.insert("end", "Stable or not stable? Balance factors and rotations? Why is the heap not sorted? Why does a "
                            "circular list loop forever? Where does a key go in linear probing? These are the questions "
                            "that cause problems for students all over the world, so they are all included, each one "
                            "with a full explanation.\n", "big")

        self._write(fill)
        for w in self.btn_bar.winfo_children():
            w.destroy()
        FlatButton(self.btn_bar, "Start an Exam Quiz", lambda: self.start_quiz("exam"), bg=BLUE, fg="white",
                   padx=18, pady=9).pack(side="left")
        FlatButton(self.btn_bar, "Read the first topic", lambda: self.show_topic(self.order[0]),
                   padx=18, pady=9).pack(side="left", padx=8)

    def show_topic(self, name):
        group, _, item, sections = self.topics[name]
        self.current = name
        self._select(name)
        self._switch("topic")

        def fill(t):
            t.insert("end", name + "\n", "title")
            t.insert("end", group + "\n", "group")
            for heading, lines in sections:
                t.insert("end", heading + "\n", "heading")
                for line in lines:
                    if heading == "Complexity":
                        tag = "cx"
                    elif heading.startswith("Exam"):
                        tag = "tip"
                    else:
                        tag = "bullet" if line.startswith(("•", "O(", "BFS", "DFS")) or line[:1] == "•" else "body"
                    t.insert("end", line + "\n", tag)

        self._write(fill)
        for w in self.btn_bar.winfo_children():
            w.destroy()
        count = sum(1 for q in content.QUESTIONS if q["topic"] == name) + (1 if name in TOPIC_QUIZ else 0)
        if count:
            FlatButton(self.btn_bar, f"Practice this topic  ({count} questions)", lambda: self.start_quiz("topic", name),
                       bg=BLUE, fg="white", padx=16, pady=9).pack(side="left")
        if item and self.app is not None:
            FlatButton(self.btn_bar, "Open in visualizer", lambda: self._open_in_app(item), padx=16, pady=9).pack(side="left", padx=8)
            FlatButton(self.btn_bar, "Show code", lambda: self.app.show_code(item), padx=16, pady=9).pack(side="left")
        i = self.order.index(name)
        FlatButton(self.btn_bar, "Next  ▶", lambda: self.show_topic(self.order[(i + 1) % len(self.order)]),
                   padx=14, pady=9).pack(side="right")
        FlatButton(self.btn_bar, "◀  Previous", lambda: self.show_topic(self.order[i - 1]),
                   padx=14, pady=9).pack(side="right", padx=8)

    def _open_in_app(self, item):
        self.app.select_item(item)
        self.app.root.lift()
        self.app.root.focus_force()

    # ------------------------------------------------------------ quizzes
    def start_quiz(self, kind, topic=None):
        self._select(topic)
        self._switch("quiz")
        bank = content.QUESTIONS
        rng = random.Random()

        def make():
            if kind == "exam":
                return rng.sample(bank, 10)
            if kind == "traps":
                return rng.sample([q for q in bank if q["trap"]], 15)
            if kind == "pass":
                return quiz.pass_quiz(8, rng)
            if kind == "mixed":
                return rng.sample(bank, 14) + [quiz.make_question(None, rng) for _ in range(6)]
            qs = [q for q in bank if q["topic"] == topic]
            if topic in TOPIC_QUIZ:
                qs.append(quiz.make_question(TOPIC_QUIZ[topic], rng))
            rng.shuffle(qs)
            return qs

        titles = {"exam": "Exam Quiz", "traps": "Trap Questions", "pass": "Pass-by-Pass Quiz",
                  "mixed": "Mixed Challenge", "topic": f"Practice: {topic}"}
        self.quiz.regenerate = make
        questions = make()
        if kind == "mixed":
            rng.shuffle(questions)
        self.quiz.start(titles[kind], questions)

    def _key(self, event):
        if not self.quiz.winfo_ismapped():
            return
        if event.char in "1234" and event.char:
            index = int(event.char) - 1
            if index < len(self.quiz.option_btns if self.quiz.index < len(self.quiz.questions) else []):
                self.quiz.answer(index)
        elif event.keysym in ("Return", "space", "Right"):
            self.quiz.next()
