from dataclasses import dataclass, asdict
from typing import List, Dict
import json


# =======================
# Models
# =======================

@dataclass
class Course:
    name: str
    hours: float
    grade: float
    semester: str

    @property
    def ects(self) -> float:
        return self.hours / 25

    @property
    def grade_points(self) -> float:
        if self.grade >= 90:
            return 4.0
        elif self.grade >= 85:
            return 3.7
        elif self.grade >= 80:
            return 3.3
        elif self.grade >= 75:
            return 3.0
        elif self.grade >= 70:
            return 2.7
        elif self.grade >= 65:
            return 2.3
        elif self.grade >= 60:
            return 2.0
        else:
            return 0.0


# =======================
# Services (Logic Layer)
# =======================

class GPAService:

    @staticmethod
    def calculate(courses: List[Course]) -> float:
        total_ects = sum(c.ects for c in courses)
        if total_ects == 0:
            return 0.0

        weighted = sum(c.ects * c.grade_points for c in courses)
        return weighted / total_ects


class AnalyticsService:

    @staticmethod
    def best_course(courses: List[Course]) -> Course:
        return max(courses, key=lambda c: c.grade)

    @staticmethod
    def worst_course(courses: List[Course]) -> Course:
        return min(courses, key=lambda c: c.grade)

    @staticmethod
    def by_semester(courses: List[Course]) -> Dict[str, List[Course]]:
        result = {}
        for c in courses:
            result.setdefault(c.semester, []).append(c)
        return result


# =======================
# Repository (Data Layer)
# =======================

class CourseRepository:
    def __init__(self, file_path="data.json"):
        self.file_path = file_path

    def save(self, courses: List[Course]):
        with open(self.file_path, "w") as f:
            json.dump([asdict(c) for c in courses], f, indent=4)

    def load(self) -> List[Course]:
        try:
            with open(self.file_path, "r") as f:
                data = json.load(f)
                return [Course(**item) for item in data]
        except FileNotFoundError:
            return []


# =======================
# Application Layer
# =======================

class ECTSApp:
    def __init__(self):
        self.repo = CourseRepository()
        self.courses: List[Course] = self.repo.load()

    def add_course(self):
        try:
            name = input("Course name: ").strip()
            hours = float(input("Study hours: "))
            grade = float(input("Grade (0-100): "))
            semester = input("Semester: ").strip()

            if not (0 <= grade <= 100):
                raise ValueError("Grade must be between 0 and 100")

            course = Course(name, hours, grade, semester)
            self.courses.append(course)

            print("✅ Course added successfully\n")

        except ValueError as e:
            print(f"❌ Error: {e}\n")

    def show_report(self):
        if not self.courses:
            print("No courses available\n")
            return

        print("\n===== FULL REPORT =====")

        for c in self.courses:
            print(f"{c.name} | {c.semester} | Grade: {c.grade} | ECTS: {c.ects:.2f}")

        gpa = GPAService.calculate(self.courses)
        print(f"\n🎓 GPA: {gpa:.2f}")

        best = AnalyticsService.best_course(self.courses)
        worst = AnalyticsService.worst_course(self.courses)

        print(f"🏆 Best: {best.name} ({best.grade})")
        print(f"⚠ Worst: {worst.name} ({worst.grade})")

        print("========================\n")

    def semester_report(self):
        grouped = AnalyticsService.by_semester(self.courses)

        for sem, courses in grouped.items():
            print(f"\n--- {sem} ---")
            for c in courses:
                print(f"{c.name} | Grade: {c.grade}")

            gpa = GPAService.calculate(courses)
            print(f"GPA: {gpa:.2f}")

    def save_and_exit(self):
        self.repo.save(self.courses)
        print("💾 Data saved. Goodbye!")


# =======================
# CLI Interface
# =======================

def main():
    app = ECTSApp()

    while True:
        print("1. Add Course")
        print("2. Full Report")
        print("3. Semester Report")
        print("4. Exit")

        choice = input("Choose: ")

        if choice == '1':
            app.add_course()
        elif choice == '2':
            app.show_report()
        elif choice == '3':
            app.semester_report()
        elif choice == '4':
            app.save_and_exit()
            break
        else:
            print("❌ Invalid choice\n")


if __name__ == "__main__":
    main()