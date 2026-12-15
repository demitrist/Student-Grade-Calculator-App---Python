"""
gui.py

This file builds the whole user interface with Tkinter.

There are four windows:
    1. Main Menu           - lets the user pick what to do
    2. Capture Student Marks - add a new student record
    3. View / Delete Students - see every record, delete one
    4. Search & Update Marks  - find one student and change a mark

Every window talks to data_manager.py to read and write the CSV file,
and to grade_calculator.py to work out the overall grade.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import data_manager


# ---------------------------------------------------------------------
# Window 2: Capture Student Marks
# ---------------------------------------------------------------------
class CaptureWindow(tk.Toplevel):
    """Window used to type in a new student's details and marks."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Capture Student Marks")
        self.geometry("450x520")
        self.configure(bg="#f0f0f0")

        labels = ["Student No:", "Name:", "Surname:"]
        self.entries = {}

        row = 0
        for label_text in labels:
            tk.Label(self, text=label_text, bg="#f0f0f0",
                     font=("Segoe UI", 10)).grid(
                row=row, column=0, sticky="w", padx=20, pady=10)
            entry = tk.Entry(self, width=30)
            entry.grid(row=row, column=1, padx=10, pady=10)
            key = label_text.replace(":", "").replace(" ", "")
            self.entries[key] = entry
            row += 1

        # Module dropdown.
        tk.Label(self, text="Module:", bg="#f0f0f0",
                 font=("Segoe UI", 10)).grid(
            row=row, column=0, sticky="w", padx=20, pady=10)
        self.module_var = tk.StringVar(value=data_manager.MODULES[0])
        module_menu = ttk.Combobox(
            self, textvariable=self.module_var,
            values=data_manager.MODULES, state="readonly", width=28)
        module_menu.grid(row=row, column=1, padx=10, pady=10)
        row += 1

        mark_labels = [
            ("Quiz(10%):", "Quiz"),
            ("Project(20%):", "Project"),
            ("Final Exam(50%):", "FinalExam"),
            ("Practical(20%):", "Practical"),
        ]
        for label_text, key in mark_labels:
            tk.Label(self, text=label_text, bg="#f0f0f0",
                     font=("Segoe UI", 10)).grid(
                row=row, column=0, sticky="w", padx=20, pady=10)
            entry = tk.Entry(self, width=30)
            entry.grid(row=row, column=1, padx=10, pady=10)
            self.entries[key] = entry
            row += 1

        save_button = tk.Button(
            self, text="Save", bg="#c6f0c6", font=("Segoe UI", 11, "bold"),
            width=30, command=self.save_student)
        save_button.grid(row=row, column=0, columnspan=2, pady=20)
        row += 1

        self.status_label = tk.Label(
            self, text="", bg="#f0f0f0", fg="blue", font=("Segoe UI", 10))
        self.status_label.grid(row=row, column=0, columnspan=2, pady=5)

    def save_student(self):
        """Read the form, validate it, and save the new student."""
        record = {
            "StudentNo": self.entries["StudentNo"].get().strip(),
            "Name": self.entries["Name"].get().strip(),
            "Surname": self.entries["Surname"].get().strip(),
            "Module": self.module_var.get(),
            "Quiz": self.entries["Quiz"].get().strip(),
            "Project": self.entries["Project"].get().strip(),
            "FinalExam": self.entries["FinalExam"].get().strip(),
            "Practical": self.entries["Practical"].get().strip(),
        }

        success, message, overall_grade = data_manager.add_student(record)

        if success:
            self.status_label.config(
                text=f"Saved. Overall Grade : {overall_grade}", fg="blue")
        else:
            self.status_label.config(text=message, fg="red")
            messagebox.showerror("Error", message)


# ---------------------------------------------------------------------
# Window 3: View / Delete Students
# ---------------------------------------------------------------------
class ViewDeleteWindow(tk.Toplevel):
    """Window that lists every student and lets the user delete one."""

    COLUMNS = ("StudentNo", "Name", "Surname", "Module",
               "Quiz", "Project", "FinalExam", "Practical", "OverallGrade")

    HEADINGS = {
        "StudentNo": "Student No",
        "Name": "Name",
        "Surname": "Surname",
        "Module": "Module",
        "Quiz": "Quiz(10%)",
        "Project": "Project(20%)",
        "FinalExam": "Final Exam(50%)",
        "Practical": "Practical(20%)",
        "OverallGrade": "Overall Grade",
    }

    def __init__(self, parent):
        super().__init__(parent)
        self.title("View / Delete Students")
        self.geometry("1000x450")

        self.tree = ttk.Treeview(
            self, columns=self.COLUMNS, show="headings")
        for col in self.COLUMNS:
            self.tree.heading(col, text=self.HEADINGS[col])
            self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        delete_button = tk.Button(
            self, text="Delete", bg="#f4cccc",
            command=self.delete_selected)
        delete_button.pack(anchor="e", padx=10, pady=(0, 10))

        self.load_records()

    def load_records(self):
        """Clear the table and reload it from the CSV file."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        for student in data_manager.load_students():
            values = [student.get(col, "") for col in self.COLUMNS]
            self.tree.insert("", "end", values=values)

    def delete_selected(self):
        """Delete whichever row is currently selected in the table."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No Selection", "Please select a student to delete.")
            return

        student_no = self.tree.item(selected[0])["values"][0]

        confirm = messagebox.askyesno(
            "Confirm Delete", f"Delete student {student_no}?")
        if not confirm:
            return

        if data_manager.delete_student(str(student_no)):
            messagebox.showinfo("Deleted", "Student record deleted.")
            self.load_records()
        else:
            messagebox.showerror("Error", "Could not find that student.")


# ---------------------------------------------------------------------
# Window 4: Search & Update Marks
# ---------------------------------------------------------------------
class SearchUpdateWindow(tk.Toplevel):
    """Window used to find one student and change one of their marks."""

    COLUMNS = ViewDeleteWindow.COLUMNS
    HEADINGS = ViewDeleteWindow.HEADINGS

    ASSESSMENTS = [
        ("Quiz(10%)", "Quiz"),
        ("Project(20%)", "Project"),
        ("Final Exam(50%)", "FinalExam"),
        ("Practical(20%)", "Practical"),
    ]

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Search & Update Marks")
        self.geometry("1000x500")

        # --- Search bar ---
        top_frame = tk.Frame(self)
        top_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(top_frame, text="Search by Student No:",
                 font=("Segoe UI", 10)).pack(side="left")
        self.search_entry = tk.Entry(top_frame, width=30)
        self.search_entry.pack(side="left", padx=10)
        tk.Button(top_frame, text="Search",
                  command=self.search_student).pack(side="left")

        # --- Results table ---
        self.tree = ttk.Treeview(self, columns=self.COLUMNS, show="headings", height=6)
        for col in self.COLUMNS:
            self.tree.heading(col, text=self.HEADINGS[col])
            self.tree.column(col, width=100)
        self.tree.pack(fill="x", padx=10, pady=10)

        # --- Update controls ---
        bottom_frame = tk.Frame(self)
        bottom_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(bottom_frame, text="Select Assessment:",
                 font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=10)
        self.assessment_var = tk.StringVar(value=self.ASSESSMENTS[0][0])
        assessment_menu = ttk.Combobox(
            bottom_frame, textvariable=self.assessment_var,
            values=[label for label, key in self.ASSESSMENTS],
            state="readonly", width=25)
        assessment_menu.grid(row=0, column=1, padx=10)

        tk.Label(bottom_frame, text="New Mark:",
                 font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=10)
        self.new_mark_entry = tk.Entry(bottom_frame, width=27)
        self.new_mark_entry.grid(row=1, column=1, padx=10)

        tk.Button(bottom_frame, text="Update Mark", bg="#c6f0c6",
                  command=self.update_mark).grid(row=2, column=0, pady=10, sticky="w")

        self.current_student_no = None

    def search_student(self):
        """Look up a student number and show it in the table."""
        student_no = self.search_entry.get().strip()

        for row in self.tree.get_children():
            self.tree.delete(row)

        student = data_manager.find_student(student_no)

        if student is None:
            self.current_student_no = None
            messagebox.showinfo("Not Found", "Student not found")
            return

        self.current_student_no = student_no
        values = [student.get(col, "") for col in self.COLUMNS]
        self.tree.insert("", "end", values=values)

    def update_mark(self):
        """Send the new mark to data_manager and refresh the table."""
        if not self.current_student_no:
            messagebox.showinfo("No Student", "Please search for a student first.")
            return

        new_mark = self.new_mark_entry.get().strip()

        # Turn the friendly label (e.g. "Quiz(10%)") into the field key ("Quiz").
        field_key = None
        for label, key in self.ASSESSMENTS:
            if label == self.assessment_var.get():
                field_key = key
                break

        success, message = data_manager.update_student_mark(
            self.current_student_no, field_key, new_mark)

        if success:
            messagebox.showinfo("Success", message)
            self.search_student()
        else:
            messagebox.showerror("Error", message)


# ---------------------------------------------------------------------
# Window 1: Main Menu
# ---------------------------------------------------------------------
class MainMenu(tk.Tk):
    """The first window the user sees when the app opens."""

    def __init__(self):
        super().__init__()
        self.title("Eduvos Student Grade Calculator")
        self.geometry("570x520")
        self.configure(bg="#f0f0f0")

        tk.Label(
            self, text="Student Grade Calculator",
            font=("Segoe UI", 18, "bold"), bg="#f0f0f0", fg="#1f3864"
        ).pack(pady=(30, 0))

        tk.Label(
            self, text="(2026 Final Project 2)",
            font=("Segoe UI", 18, "bold"), bg="#f0f0f0", fg="#1f3864"
        ).pack()

        tk.Label(
            self, text="Manage Student Marks Easily",
            font=("Segoe UI", 10), bg="#f0f0f0", fg="grey"
        ).pack(pady=(10, 30))

        button_settings = [
            ("Capture Student Marks", "#3fa34d", "white", self.open_capture),
            ("View / Delete Records", "#8ecae6", "black", self.open_view_delete),
            ("Search / Update Records", "#e08e00", "white", self.open_search_update),
            ("Close Application", "#c0392b", "white", self.close_app),
        ]

        for text, bg, fg, command in button_settings:
            tk.Button(
                self, text=text, bg=bg, fg=fg,
                font=("Segoe UI", 11, "bold"),
                width=35, height=2, command=command
            ).pack(pady=10)

    def open_capture(self):
        CaptureWindow(self)

    def open_view_delete(self):
        ViewDeleteWindow(self)

    def open_search_update(self):
        SearchUpdateWindow(self)

    def close_app(self):
        self.destroy()


def run_app():
    """Start the whole application."""
    data_manager.ensure_file_exists()
    app = MainMenu()
    app.mainloop()