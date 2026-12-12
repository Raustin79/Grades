from PyQt6.QtWidgets import *
from gui import *
import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "students(in).csv")



class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        self.students = self.load_students()
        self.input_name_2.textChanged.connect(self.fill_scores)
        
        #The result box for output only
        self.input_current.setReadOnly(True)
        
        #Recalculate whenever anything changes
        self.input_name_2.textChanged.connect(self.calculate)
        self.input_score_2.textChanged.connect(self.calculate)
        self.input_drop.toggled.connect(self.calculate)
        self.input_skip.toggled.connect(self.calculate)
        self.input_final.toggled.connect(self.calculate)

    def load_students(self) -> dict[str,str]:
        """Load the students from the csv file and return them as a dictionary."""
        students ={}
        try:
            with open(CSV_FILE, newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    name = row["Name"].strip()
                    grades = row["Grade"].strip()
                    if name and grades:
                        students[name.lower()] = grades
            self.statusbar.showMessage(f"Loaded {len(students)} students from CSV")
        except FileNotFoundError:
            self.statusbar.showMessage("No students found")
        return students

    def fill_scores(self) -> None:
        name = self.input_name_2.text().strip().lower()
        if name not in self.students:
            return

        grades = self.students[name]
        self.input_score_2.setText(grades)

        scores = [float(s) for s in grades.split()]
        average = sum(scores) / len(scores)

        if average >= 90:
            self.input_skip.setChecked(True)
        elif average >= 70:
            self.input_drop.setChecked(True)
        else:
            self.input_final.setChecked(True)

    def get_scores(self) -> list[float]:
        """Read scores like '90,85 77' and return them as numbers."""
        text = self.input_score_2.text().replace(",", " ")
        scores = []
        for part in text.split():
            value = float(part) #raises ValueError if not a number
            if value < 0 or value > 100:
                raise ValueError ("Scores must be between 0 and 100")
            scores.append(value)
        return scores

    def calculate(self) -> None:
        """Compute the current score from the scores and the selected option."""
        try:
            scores = self.get_scores()
        except ValueError:
            self.input_current.setText("Invalid")
            self.statusbar.showMessage("Enter numbers 0-100 separated by commas or spaces")
            return
        
        if not scores:
            self.input_current.clear()
            self.statusbar.clearMessage()
            return
        # The last score entered is treated as the final exam
        if self.input_skip.isChecked() and len(scores) > 1:
            scores = scores [:1] #leave the final out
        elif self.input_drop.isChecked() and len(scores) > 1:
            scores.remove(min(scores)) #drop the lowest score
        #"Final Required" (or nothing checked counts every score
        
        average = sum(scores) / len(scores)
        self.input_current.setText(f"{average:.1f}") 
        
        name = self.input_name_2.text().strip() or "Student"
        self.statusbar.showMessage(f"{name}: {average:.1f}({self.letter(average)})")

    @staticmethod
    def letter(score: float) ->str:
        if score >= 90:
            return "A"
        if score >= 80:
            return "B"
        if score >= 70:
            return "C"
        if score >= 60:
            return "D"
        return "F"
            

            
                                        
        
    