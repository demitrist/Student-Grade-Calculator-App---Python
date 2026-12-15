"""
data_manager.py

This file handles everything to do with the CSV file.
It reads student records, writes them back, checks that the data
makes sense, and deals with any errors so the program never
just crashes on the user.

Each student record is stored as a Python dictionary, and all the
student records together are stored as a list of dictionaries.
This is an easy structure to search, sort, and update.
"""

import csv
import os

from grade_calculator import calculate_overall_grade

CSV_FILE = "students.csv"

FIELDNAMES = [
    "StudentNo",
    "Name",
    "Surname",
    "Module",
    "Quiz",
    "Project",
    "FinalExam",
    "Practical",
    "OverallGrade",
]

MODULES = [
    "Python Programming",
    "C++ Programming",
    "Database Systems",
    "Web Development",
    "Networks",
    "Information Systems",
]


def ensure_file_exists():
    """
    Make sure the CSV file exists before we try to read from it.
    If it is missing, create a new empty one with just the headings.
    This stops the program from crashing the first time it runs.
    """
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()


def validate_record(record):
    """
    Check that a student record has the information it needs.

    Returns a tuple: (is_valid, error_message)

    A record is only rejected if the Student No or Module is missing,
    since those are needed to identify and grade the student.
    Missing marks are allowed, because the project must be able to
    handle incomplete assessment data.
    """
    if not record.get("StudentNo") or not str(record.get("StudentNo")).strip():
        return False, "Student number is missing."

    if not record.get("Module") or not str(record.get("Module")).strip():
        return False, "Module is missing."

    # Check that any mark that was entered is actually a number.
    for field in ["Quiz", "Project", "FinalExam", "Practical"]:
        value = record.get(field)
        if value not in (None, ""):
            try:
                float(value)
            except ValueError:
                return False, f"{field} must be a number."

    return True, ""


def load_students():
    """
    Read all student records from the CSV file and return them as
    a list of dictionaries. If the file is missing or damaged, this
    returns an empty list instead of crashing the program.
    """
    ensure_file_exists()
    students = []

    try:
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Skip completely blank rows.
                if not row.get("StudentNo"):
                    continue
                students.append(row)
    except (FileNotFoundError, PermissionError, csv.Error) as error:
        print(f"Could not read the student file: {error}")
        return []

    return students


def save_all_students(students):
    """
    Write a full list of student dictionaries back to the CSV file.
    This overwrites the whole file with the new data.
    """
    try:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            for student in students:
                writer.writerow(student)
        return True, "Saved."
    except (PermissionError, OSError) as error:
        return False, f"Could not save the file: {error}"


def add_student(record):
    """
    Validate and add one new student record to the CSV file.
    Works out the overall grade automatically before saving.

    Returns a tuple: (success, message, overall_grade)
    """
    is_valid, error_message = validate_record(record)
    if not is_valid:
        return False, error_message, None

    overall_grade = calculate_overall_grade(
        record.get("Quiz"),
        record.get("Project"),
        record.get("FinalExam"),
        record.get("Practical"),
    )
    record["OverallGrade"] = overall_grade

    # Fill in any missing fields with blanks so the CSV stays lined up.
    for field in FIELDNAMES:
        record.setdefault(field, "")

    students = load_students()

    # If the student number already exists, do not add a duplicate.
    for existing in students:
        if existing.get("StudentNo") == record.get("StudentNo"):
            return False, "This student number already exists.", None

    students.append(record)
    success, message = save_all_students(students)

    if not success:
        return False, message, None

    return True, "Saved.", overall_grade


def delete_student(student_no):
    """
    Remove a student record by their student number.
    Returns True if a record was deleted, False if it was not found.
    """
    students = load_students()
    new_list = [s for s in students if s.get("StudentNo") != student_no]

    if len(new_list) == len(students):
        return False

    save_all_students(new_list)
    return True


def find_student(student_no):
    """
    Look for a single student by student number.
    Returns the matching record, or None if not found.
    """
    students = load_students()
    for student in students:
        if student.get("StudentNo") == student_no:
            return student
    return None


def update_student_mark(student_no, field_name, new_mark):
    """
    Update one assessment mark for a student, then recalculate
    that student's overall grade.

    Returns a tuple: (success, message)
    """
    try:
        float(new_mark)
    except ValueError:
        return False, "The new mark must be a number."

    students = load_students()
    found = False

    for student in students:
        if student.get("StudentNo") == student_no:
            student[field_name] = new_mark
            student["OverallGrade"] = calculate_overall_grade(
                student.get("Quiz"),
                student.get("Project"),
                student.get("FinalExam"),
                student.get("Practical"),
            )
            found = True
            break

    if not found:
        return False, "Student not found."

    save_all_students(students)
    return True, f"{field_name} updated successfully"
