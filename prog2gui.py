import json
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, filedialog, ttk

# -------- REQUIRED VARIABLE TYPES --------
version_float = 1.1
allowed_ext = {".json"}
used_files = set()
student_record = {}

# -------- QUESTIONS --------
questions = [
    {
        "q": "How often do you feel overwhelmed by your responsibilities?",
        "opts": [("Never",0),("Rarely",1),("Sometimes",2),("Often",3),("Always",4)]
    },
    {
        "q": "How well do you sleep at night?",
        "opts": [("Very well",0),("Fairly well",1),("Occasionally restless",2),("Often restless",3),("Very poorly",4)]
    }
]

psych_states = {
    "Very Low Stress": (0, 15),
    "Low Stress": (16, 30),
    "Moderate Stress": (31, 45),
    "High Stress": (46, 60),
    "Very High Stress": (61, 75),
    "Severe Stress": (76, 90),
    "Critical State": (91, 200)
}

# -------- VALIDATION --------
def validate_name(name: str) -> bool:
    return name.strip() != "" and not any(c.isdigit() for c in name)

def validate_dob(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except:
        return False

def interpret_score(score):
    for state, (low, high) in psych_states.items():
        if low <= score <= high:
            return state
    return "Unknown"

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# --------- GUI APP ---------
class SurveyApp:
    def __init__(self, root):
        self.root = root
        root.title("Psychological Survey")

        self.main_menu()

    # -----------------------------------
    # MAIN MENU
    # -----------------------------------
    def main_menu(self):
        self.clear_window()

        tk.Label(self.root, text="Survey Program", font=("Arial", 18)).pack(pady=10)

        tk.Button(self.root, text="1. Load existing result file",
                  width=40, command=self.load_result_file).pack(pady=5)

        tk.Button(self.root, text="2. Start new questionnaire",
                  width=40, command=self.start_survey_info).pack(pady=5)

        tk.Button(self.root, text="3. Start questionnaire (load questions from file)",
                  width=40, command=self.load_questions_then_start).pack(pady=5)

        tk.Button(self.root, text="4. Save survey questions + psychological states",
                  width=40, command=self.save_questions_and_states).pack(pady=5)

    # -----------------------------------
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # -----------------------------------
    def load_result_file(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            messagebox.showinfo("File Content", content)
        except:
            messagebox.showerror("Error", "Could not read file.")

    # -----------------------------------
    def save_questions_and_states(self):
        data = {
            "questions": questions,
            "psychological_states": psych_states
        }
        save_json("survey_questions_and_states.json", data)
        messagebox.showinfo("Saved", "Saved to survey_questions_and_states.json")

    # -----------------------------------
    # START SURVEY — USER DETAILS
    # -----------------------------------
    def start_survey_info(self):
        self.selected_questions = questions
        self.show_user_form()

    def load_questions_then_start(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                self.selected_questions = json.load(f)
        except:
            messagebox.showerror("Error", "Invalid question JSON file.")
            return

        self.show_user_form()

    # -----------------------------------
    def show_user_form(self):
        self.clear_window()

        tk.Label(self.root, text="Enter your details", font=("Arial", 16)).pack(pady=10)

        self.name_var = tk.StringVar()
        self.surname_var = tk.StringVar()
        self.dob_var = tk.StringVar()
        self.sid_var = tk.StringVar()

        self.add_labeled_entry("Given Name:", self.name_var)
        self.add_labeled_entry("Surname:", self.surname_var)
        self.add_labeled_entry("Date of Birth (YYYY-MM-DD):", self.dob_var)
        self.add_labeled_entry("Student ID (digits only):", self.sid_var)

        tk.Button(self.root, text="Start Survey", command=self.validate_user_form).pack(pady=10)

    def add_labeled_entry(self, label, var):
        frame = tk.Frame(self.root)
        frame.pack(pady=3)
        tk.Label(frame, text=label, width=25, anchor="w").pack(side="left")
        tk.Entry(frame, textvariable=var, width=25).pack(side="left")

    # -----------------------------------
    def validate_user_form(self):
        name = self.name_var.get()
        surname = self.surname_var.get()
        dob = self.dob_var.get()
        sid = self.sid_var.get()

        if not validate_name(name):
            return messagebox.showerror("Error", "Invalid name.")
        if not validate_name(surname):
            return messagebox.showerror("Error", "Invalid surname.")
        if not validate_dob(dob):
            return messagebox.showerror("Error", "Invalid date of birth.")
        if not sid.isdigit():
            return messagebox.showerror("Error", "Student ID must be digits.")

        self.record = {
            "name": name,
            "surname": surname,
            "dob": dob,
            "student_id": sid,
            "version": version_float
        }

        self.current_q_index = 0
        self.total_score = 0
        self.answers = []

        self.show_question()

    # -----------------------------------
    # SURVEY QUESTIONS
    # -----------------------------------
    def show_question(self):
        self.clear_window()

        q = self.selected_questions[self.current_q_index]

        tk.Label(self.root, text=f"Question {self.current_q_index+1}", font=("Arial", 16)).pack(pady=10)
        tk.Label(self.root, text=q["q"], wraplength=400, justify="left").pack(pady=10)

        self.selected_option = tk.IntVar(value=-1)

        for i, (opt_text, score) in enumerate(q["opts"], start=1):
            tk.Radiobutton(self.root, text=opt_text, variable=self.selected_option,
                           value=i).pack(anchor="w")

        tk.Button(self.root, text="Next", command=self.submit_answer).pack(pady=10)

    def submit_answer(self):
        choice = self.selected_option.get()
        if choice == -1:
            return messagebox.showerror("Error", "You must select an option.")

        q = self.selected_questions[self.current_q_index]
        opt_text, score = q["opts"][choice-1]

        self.total_score += score
        self.answers.append({
            "question": q["q"],
            "selected_option": opt_text,
            "score": score
        })

        self.current_q_index += 1

        if self.current_q_index >= len(self.selected_questions):
            self.finish_survey()
        else:
            self.show_question()

    # -----------------------------------
    # FINISH SURVEY
    # -----------------------------------
    def finish_survey(self):
        self.record["total_score"] = self.total_score
        self.record["result"] = interpret_score(self.total_score)
        self.record["answers"] = self.answers

        self.clear_window()

        tk.Label(self.root, text="Survey Completed!", font=("Arial", 18)).pack(pady=10)
        tk.Label(self.root, text=f"Result: {self.record['result']}", font=("Arial", 14)).pack(pady=10)

        tk.Button(self.root, text="Save Result", command=self.save_result).pack(pady=10)
        tk.Button(self.root, text="Back to Menu", command=self.main_menu).pack(pady=10)

    def save_result(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("JSON files", "*.json")])
        if not path:
            return

        save_json(path, self.record)
        messagebox.showinfo("Saved", "Survey result saved.")

# -------- RUN PROGRAM --------
root = tk.Tk()
app = SurveyApp(root)
root.mainloop()
