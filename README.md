# Data Structures & Algorithms Visualizer

A pure-Python (Tkinter) DSA learning app by **Munzir Hussain** — Department of
Artificial Intelligence, University of Layyah. No installation needed: keep all
the files in one folder and run:

```bash
python app.py
```

Optional: `pip install pillow` (only to save pictures as PNG).
Linux, if Tkinter is missing: `sudo apt install python3-tk`.

## What's inside

- **Data structures:** Array, Linked List, Doubly / Circular Linked List,
  Stack, Queue, Deque, Priority Queue (heap), Hash Table (chaining / linear
  probing), BST, AVL Tree (rotations), Graph (BFS / DFS)
- **Searching:** Linear Search, Binary Search
- **Sorting:** Bubble, Selection, Insertion, Merge, Quick, Heap, Shell,
  Counting, Radix
- **Analysis:** Compare Performance charts, Race Mode (2–4 algorithms)
- **Study & Quiz:** 25 topics, 79 exam questions
- Pseudocode highlighting, step-by-step navigation, history export
  (.txt / .csv), picture export, sound, dark / light theme, guided tour

## 🆕 Real-World Campus Manager (v3.1)

Click **Real-World Campus** in the top bar. Instead of showing each data
structure alone, this puts them **all to work together in one real problem**:
running a university campus.

| DSA concept | Real-world job in the Campus Manager |
|---|---|
| 9 sorting algorithms | Rank real students by CGPA / marks / name / roll / semester — pick any algorithm and see its comparisons, swaps, writes and time on the actual data |
| Linear + Binary Search | Find a student by roll number, and compare how many checks each method needed |
| BST (Tree) | A balanced roll-number index; in-order traversal returns students in sorted roll order |
| Queue | Student help desk — tickets are served strictly first-come, first-served (FIFO) |
| Stack | Undo — the last action done is the first one undone (LIFO) |
| Graph + BFS | Shortest walking route between campus places (Main Gate → Hostel, …) |
| Graph + DFS | Explore every place reachable from one spot |
| SQLite (local storage) | Students, tickets, routes and activity are saved in `data/campus.db` and survive closing the app |
| Reports | One click writes a readable `.txt` report (summary, merit list, every sorting algorithm benchmarked on the real data) plus a `.csv` merit list for Excel, into `reports/` |

Sample students and campus places are created automatically the first time,
so it works immediately — then add your own students, tickets and paths.

## Files

| File | Purpose |
|---|---|
| `app.py` | Main window and controller (start here) |
| `project_info.py` | Your name, roll number, university, teacher (edit this) |
| `catalog.py` | Topic list: descriptions, complexities, source code to show |
| `sorting.py` | Sorting + searching algorithms (step-reporting generators) |
| `structures.py` | Stack, Queue, Deque, Priority Queue, Hash Table, BST, AVL, Graph |
| `linkedlist.py` | Singly, doubly and circular linked lists |
| `animations.py` / `views.py` | Step-by-step operations and all drawing code |
| `pseudocode.py` | Pseudocode of every algorithm |
| `race.py` / `analysis.py` | Race Mode and performance measurement |
| `study.py` / `study_content.py` / `quiz.py` | Study window and quiz questions |
| `windows.py` | Code viewer, Help / About, splash, welcome, tour |
| `real_world.py` | Smart Campus Manager logic (SQLite, sorting/searching real records, queue, undo stack, graph routes, reports) |
| `real_world_ui.py` | Smart Campus Manager window |
| `sound.py` / `settings.py` / `theme.py` | Sound, saved choices, colours + widgets |
| `tests/test_real_world.py` | Tests for the Campus Manager |

## Tests

```bash
python -m unittest discover -s tests -v
```

Covers: every sorting algorithm on real student records, Linear / Binary / BST
search, FIFO help-desk queue, LIFO undo stack, BFS shortest route + DFS,
report generation, validation, and that local storage survives a restart.
