"""
test_app.py

Unit tests for the Student Grade Calculator.

These tests check that the grade calculations work correctly,
and that they still work when the data is messy, missing, or wrong.

Run all tests from the project folder with:
    python -m unittest tests/test_app.py -v
"""

import os
import sys
import unittest

# Let the tests find the project files, since they live in a subfolder.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import grade_calculator
import data_manager


class TestGradeCalculator(unittest.TestCase):
    """Tests for the grade calculation logic."""

    def test_normal_calculation(self):
        """A normal set of marks should give the correct weighted grade."""
        result = grade_calculator.calculate_overall_grade(96, 85, 78, 85)
        self.assertEqual(result, 82.6)

    def test_another_normal_calculation(self):
        """Check the calculation against the second sample student."""
        result = grade_calculator.calculate_overall_grade(50, 66, 56, 45)
        self.assertEqual(result, 55.2)

    def test_all_zero_marks(self):
        """If every mark is 0, the overall grade must be 0."""
        result = grade_calculator.calculate_overall_grade(0, 0, 0, 0)
        self.assertEqual(result, 0.0)

    def test_all_full_marks(self):
        """If every mark is 100, the overall grade must be 100."""
        result = grade_calculator.calculate_overall_grade(100, 100, 100, 100)
        self.assertEqual(result, 100.0)

    def test_missing_mark_is_treated_as_zero(self):
        """A missing (None) mark should not crash the program."""
        result = grade_calculator.calculate_overall_grade(None, 85, 78, 85)
        self.assertEqual(result, 73.0)

    def test_blank_string_mark_is_treated_as_zero(self):
        """An empty string mark (from an empty CSV cell) should not crash."""
        result = grade_calculator.calculate_overall_grade("", "", "78", "85")
        self.assertEqual(result, 56.0)

    def test_invalid_text_mark_is_treated_as_zero(self):
        """A mark that is not a number at all should not crash the program."""
        result = grade_calculator.calculate_overall_grade("abc", 85, 78, 85)
        self.assertEqual(result, 73.0)

    def test_safe_float_with_valid_number(self):
        self.assertEqual(grade_calculator.safe_float("85"), 85.0)

    def test_safe_float_with_none(self):
        self.assertIsNone(grade_calculator.safe_float(None))

    def test_safe_float_with_invalid_text(self):
        self.assertIsNone(grade_calculator.safe_float("not a number"))

    def test_threaded_recalculation(self):
        """Threaded recalculation should update every student in the list."""
        students = [
            {"Quiz": "96", "Project": "85", "FinalExam": "78", "Practical": "85"},
            {"Quiz": "50", "Project": "66", "FinalExam": "56", "Practical": "45"},
        ]
        updated = grade_calculator.recalculate_all_grades_threaded(students)
        self.assertEqual(updated[0]["OverallGrade"], 82.6)
        self.assertEqual(updated[1]["OverallGrade"], 55.2)


class TestDataManager(unittest.TestCase):
    """Tests for reading, writing, and validating student records."""

    def setUp(self):
        """Use a separate test CSV file so we never touch real data."""
        self.original_csv_file = data_manager.CSV_FILE
        data_manager.CSV_FILE = "test_students.csv"
        if os.path.exists(data_manager.CSV_FILE):
            os.remove(data_manager.CSV_FILE)
        data_manager.ensure_file_exists()

    def tearDown(self):
        """Clean up the test file and restore the real file name."""
        if os.path.exists(data_manager.CSV_FILE):
            os.remove(data_manager.CSV_FILE)
        data_manager.CSV_FILE = self.original_csv_file

    def test_add_valid_student(self):
        record = {
            "StudentNo": "Eduv1111", "Name": "Thabo", "Surname": "Nkosi",
            "Module": "Python Programming",
            "Quiz": "90", "Project": "80", "FinalExam": "70", "Practical": "60",
        }
        success, message, grade = data_manager.add_student(record)
        self.assertTrue(success)
        self.assertEqual(grade, 72.0)

    def test_add_student_missing_student_no_fails(self):
        """A student number is required, so this should be rejected."""
        record = {"StudentNo": "", "Module": "Python Programming"}
        success, message, grade = data_manager.add_student(record)
        self.assertFalse(success)

    def test_add_duplicate_student_fails(self):
        record = {
            "StudentNo": "Eduv2222", "Name": "Lerato", "Surname": "Dube",
            "Module": "Python Programming",
            "Quiz": "50", "Project": "50", "FinalExam": "50", "Practical": "50",
        }
        data_manager.add_student(record)
        success, message, grade = data_manager.add_student(record)
        self.assertFalse(success)

    def test_add_student_with_missing_marks_still_works(self):
        """Marks can be left blank, since real data is often incomplete."""
        record = {
            "StudentNo": "Eduv3333", "Name": "Kelly", "Surname": "Moyo",
            "Module": "Web Development",
            "Quiz": "", "Project": "80", "FinalExam": "", "Practical": "60",
        }
        success, message, grade = data_manager.add_student(record)
        self.assertTrue(success)
        self.assertEqual(grade, 28.0)

    def test_find_student_that_exists(self):
        record = {
            "StudentNo": "Eduv4444", "Name": "Jason", "Surname": "Pillay",
            "Module": "Networks",
            "Quiz": "70", "Project": "70", "FinalExam": "70", "Practical": "70",
        }
        data_manager.add_student(record)
        found = data_manager.find_student("Eduv4444")
        self.assertIsNotNone(found)
        self.assertEqual(found["Name"], "Jason")

    def test_find_student_that_does_not_exist(self):
        found = data_manager.find_student("Eduv0000")
        self.assertIsNone(found)

    def test_delete_existing_student(self):
        record = {
            "StudentNo": "Eduv5555", "Name": "Ayanda", "Surname": "Zulu",
            "Module": "Database Systems",
            "Quiz": "60", "Project": "60", "FinalExam": "60", "Practical": "60",
        }
        data_manager.add_student(record)
        result = data_manager.delete_student("Eduv5555")
        self.assertTrue(result)
        self.assertIsNone(data_manager.find_student("Eduv5555"))

    def test_delete_student_that_does_not_exist(self):
        result = data_manager.delete_student("EduvDoesNotExist")
        self.assertFalse(result)

    def test_update_mark_recalculates_overall_grade(self):
        record = {
            "StudentNo": "Eduv6666", "Name": "Zanele", "Surname": "Khumalo",
            "Module": "Python Programming",
            "Quiz": "65", "Project": "85", "FinalExam": "78", "Practical": "85",
        }
        data_manager.add_student(record)
        success, message = data_manager.update_student_mark("Eduv6666", "Quiz", "96")
        self.assertTrue(success)
        updated = data_manager.find_student("Eduv6666")
        self.assertEqual(float(updated["OverallGrade"]), 82.6)

    def test_update_mark_on_missing_student_fails(self):
        success, message = data_manager.update_student_mark("EduvGhost", "Quiz", "50")
        self.assertFalse(success)
        self.assertEqual(message, "Student not found.")

    def test_update_mark_with_invalid_text_fails(self):
        record = {
            "StudentNo": "Eduv7777", "Name": "Sipho", "Surname": "Ngwenya",
            "Module": "Python Programming",
            "Quiz": "50", "Project": "50", "FinalExam": "50", "Practical": "50",
        }
        data_manager.add_student(record)
        success, message = data_manager.update_student_mark("Eduv7777", "Quiz", "not a number")
        self.assertFalse(success)

    def test_validate_record_rejects_bad_mark(self):
        record = {"StudentNo": "Eduv8888", "Module": "Python Programming", "Quiz": "abc"}
        is_valid, message = data_manager.validate_record(record)
        self.assertFalse(is_valid)


if __name__ == "__main__":
    unittest.main()
