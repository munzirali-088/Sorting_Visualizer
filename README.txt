DATA STRUCTURES & ALGORITHMS VISUALIZER  (pure Python + Tkinter)   -   version 3.1
================================================================================
HOW TO RUN
  1. Keep ALL the files in one folder.
  2. FIRST edit  project_info.py  and type your name, roll number, university, teacher.
  3. Open the folder in VS Code and run  app.py   (or:  python app.py)
  No extra installation is needed (Tkinter comes with Python 3).
  Optional:  pip install pillow   (only needed to save pictures as PNG)
  Linux only, if Tkinter is missing:  sudo apt install python3-tk

WHAT IS IN IT
  Data structures : Array, Linked List, Doubly Linked List, Circular Linked List, Stack, Queue, Deque,
                    Priority Queue (heap), Hash Table (chaining / linear probing), BST, AVL Tree
                    (rotations), Graph (BFS / DFS)
  Searching       : Linear Search, Binary Search
  Sorting         : Bubble, Selection, Insertion, Merge, Quick, Heap, Shell, Counting, Radix
  Analysis        : Compare Performance (charts), Race Mode (2-4 algorithms side by side)
  Study & Quiz    : 25 topics, 79 exam questions (28 are classic trap questions) + random quizzes
  Screen          : LEFT = controls | CENTRE = animation + pseudocode + history | RIGHT = list of topics
                    Double-click (or hold 3 seconds) any item on the right to see its real source code.
  Real-World      : "Real-World Campus" button (top bar) - a Smart Campus Manager where
                    sorting, searching, Stack (undo), Queue (help desk), BST (roll index)
                    and Graph BFS/DFS (campus routes) solve one real problem together.
                    Data is stored locally in data/campus.db (SQLite) and reports
                    (.txt + .csv) are written to the reports/ folder.
  Extras          : pseudocode line highlighting, Previous / Next step, progress bar, speed slider,
                    stable / not-stable label, load numbers from a file, export history (.txt / .csv)
                    and pictures (.png / .ps), sound effects (mute button), dark / light theme,
                    Help / About window, splash screen, welcome page and a guided tour.

FILES
  app.py          main window and the controller (start this file)
  project_info.py YOUR name, roll number, university ... (edit this)
  catalog.py      list on the right: descriptions, complexities, stable info, code to show
  sorting.py      sorting + searching algorithms (generators that report each step)
  structures.py   Stack, Queue, Deque, Priority Queue, Hash Table, BST, AVL Tree, Graph
  linkedlist.py   singly, doubly and circular linked lists
  animations.py   step-by-step operations and demos for every data structure
  views.py        all drawing code (bars, chains, merge tree, stack, tree, graph, charts ...)
  pseudocode.py   the pseudocode of every algorithm + which line belongs to which step
  race.py         Race Mode
  study.py, study_content.py, quiz.py   Study window, topics + questions, random quiz questions
  windows.py      code viewer, Help / About, splash screen, welcome page, guided tour
  analysis.py     measures the algorithms for the charts
  sound.py, settings.py, theme.py   sound effects, saved choices (settings.json), colours + widgets
  real_world.py   Smart Campus Manager logic (local SQLite storage, reports)
  real_world_ui.py Smart Campus Manager window
  tests/          tests:  python -m unittest discover -s tests -v
