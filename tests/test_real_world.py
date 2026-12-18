"""
Tests for the Smart Campus Manager (real_world.py).

Run from the project folder:
    python -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sorting
from real_world import CampusManager, Student


class CampusManagerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "campus.db")
        self.m = CampusManager(self.db)

    def tearDown(self):
        self.m.close()
        self.tmp.cleanup()

    def test_seed_data_and_local_storage_persistence(self):
        self.assertEqual(len(self.m.students()), 10)
        self.m.add_student(Student(111, "Test Student", "Computer Science", 2, 3.33, 77))
        self.m.close()
        self.m = CampusManager(self.db)          # reopen: data must survive
        self.assertIsNotNone(self.m.get_student(111))
        self.assertEqual(len(self.m.students()), 11)

    def test_every_sorting_algorithm_sorts_real_students(self):
        for algorithm in sorting.ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                result, stats = self.m.sort_students("cgpa", algorithm, descending=True)
                cgpas = [s.cgpa for s in result]
                self.assertEqual(cgpas, sorted(cgpas, reverse=True))
                self.assertEqual(len(result), 10)
                self.assertEqual(stats["algorithm"], algorithm)
        result, _ = self.m.sort_students("name", "Quick Sort")
        names = [s.name.lower() for s in result]
        self.assertEqual(names, sorted(names))
        with self.assertRaises(ValueError):      # counting sort needs numbers
            self.m.sort_students("name", "Counting Sort")

    def test_searching_three_ways(self):
        for method in ("Linear Search", "Binary Search", "BST Search"):
            with self.subTest(method=method):
                found = self.m.search_student(107, method)
                self.assertEqual(found["student"].name, "Usman Tariq")
                self.assertGreater(found["checks"], 0)
                missing = self.m.search_student(999, method)
                self.assertIsNone(missing["student"])
        # BST is balanced, so it must beat checking everyone one by one.
        self.assertLess(self.m.search_student(110, "BST Search")["checks"],
                        self.m.search_student(110, "Linear Search")["checks"])
        self.assertEqual(self.m.rolls_in_bst_order(),
                         sorted(s.roll for s in self.m.students()))
        self.assertEqual([s.roll for s in self.m.search_by_name("munzir")], [101])

    def test_help_desk_queue_is_fifo(self):
        first = self.m.add_ticket(101, "Fee challan")
        second = self.m.add_ticket(102, "Transcript")
        self.assertEqual([t["id"] for t in self.m.waiting_tickets()], [first, second])
        served = self.m.serve_next()
        self.assertEqual(served["id"], first)    # first come, first served
        self.assertEqual([t["id"] for t in self.m.waiting_tickets()], [second])

    def test_undo_stack_is_lifo(self):
        self.m.add_student(Student(111, "Temp", "Computer Science", 1, 3.0, 70))
        self.m.add_ticket(111, "Library card")
        self.assertIn("ticket", self.m.undo_labels()[0].lower())
        self.m.undo()                            # undoes the ticket first
        self.assertEqual(self.m.waiting_tickets(), [])
        self.m.undo()                            # then the student
        self.assertIsNone(self.m.get_student(111))
        self.assertIsNone(self.m.undo())

    def test_graph_shortest_route_and_dfs(self):
        route = self.m.shortest_route("Main Gate", "Hostel")
        self.assertEqual(route["path"][0], "Main Gate")
        self.assertEqual(route["path"][-1], "Hostel")
        self.assertEqual(route["stops"], 3)
        explored = self.m.explore_from("Main Gate")
        self.assertEqual(sorted(explored), sorted(self.m.locations()))
        self.m.add_route("Main Gate", "Hostel")
        self.assertEqual(self.m.shortest_route("Main Gate", "Hostel")["stops"], 1)
        self.m.undo()
        self.assertEqual(self.m.shortest_route("Main Gate", "Hostel")["stops"], 3)

    def test_report_files_are_generated(self):
        folder = os.path.join(self.tmp.name, "reports")
        txt_path, csv_path, summary = self.m.generate_report(folder)
        self.assertTrue(os.path.exists(txt_path))
        self.assertTrue(os.path.exists(csv_path))
        self.assertEqual(summary["total_students"], 10)
        with open(txt_path, encoding="utf-8") as f:
            report = f.read()
        self.assertIn("MERIT LIST", report)
        self.assertIn("Ayesha Khan", report)     # topper of the seed data
        with open(csv_path, encoding="utf-8-sig") as f:
            rows = f.read().strip().splitlines()
        self.assertEqual(len(rows), 11)          # header + 10 students
        self.assertIn("102", rows[1])            # rank 1 = highest CGPA

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.m.add_student(Student(101, "Duplicate", "CS", 1, 3.0, 50))
        with self.assertRaises(ValueError):
            self.m.add_student(Student(112, "Bad CGPA", "CS", 1, 4.5, 50))
        with self.assertRaises(ValueError):
            self.m.add_ticket(999, "No such student")


if __name__ == "__main__":
    unittest.main()
