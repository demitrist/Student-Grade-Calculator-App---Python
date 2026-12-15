"""
grade_calculator.py

This file works out a student's overall grade.
It uses the official Eduvos weighting for each module:

    Quiz        = 10%
    Project     = 20%
    Final Exam  = 50%
    Practical   = 20%

It also has a threaded function that can recalculate the grades
for many students at the same time. This is the "multi-threading"
part of the project, and it helps the program work faster when
there are a lot of student records to update.
"""

import threading

# The official weighting for each assessment.
# These numbers add up to 1.0 (which is 100%).
WEIGHTS = {
    "Quiz": 0.10,
    "Project": 0.20,
    "FinalExam": 0.50,
    "Practical": 0.20,
}


def safe_float(value):
    """
    Try to turn a value into a number.
    If the value is missing, blank, or not a number,
    this returns None instead of crashing the program.
    """
    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    try:
        number = float(value)
    except ValueError:
        return None

    return number


def calculate_overall_grade(quiz, project, final_exam, practical):
    """
    Calculate the overall grade for one student.

    Each mark is multiplied by its weight and then added together.
    If a mark is missing (None or blank), it is treated as 0 so the
    program does not crash. This is how the project handles
    incomplete data.

    Returns the overall grade rounded to 1 decimal place.
    """
    quiz = safe_float(quiz) or 0
    project = safe_float(project) or 0
    final_exam = safe_float(final_exam) or 0
    practical = safe_float(practical) or 0

    overall = (
        (quiz * WEIGHTS["Quiz"])
        + (project * WEIGHTS["Project"])
        + (final_exam * WEIGHTS["FinalExam"])
        + (practical * WEIGHTS["Practical"])
    )

    return round(overall, 1)


def _recalculate_one(student):
    """
    Helper function used by each thread.
    It updates the "OverallGrade" key on a single student record.
    """
    student["OverallGrade"] = calculate_overall_grade(
        student.get("Quiz"),
        student.get("Project"),
        student.get("FinalExam"),
        student.get("Practical"),
    )


def recalculate_all_grades_threaded(students):
    """
    Recalculate the overall grade for a list of students using
    multiple threads at the same time. Each student gets its own
    thread, and the program waits for all threads to finish before
    it carries on.

    This speeds things up when there are many student records,
    because the calculations do not have to happen one after another.
    """
    threads = []

    for student in students:
        thread = threading.Thread(target=_recalculate_one, args=(student,))
        threads.append(thread)
        thread.start()

    # Wait for every thread to finish before returning.
    for thread in threads:
        thread.join()

    return students
