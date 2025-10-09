import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QDateEdit,
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QColor

conn = sqlite3.connect("diet_tracker.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS meals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    calories INTEGER,
    meal_type TEXT,
    date TEXT
)
""")
conn.commit()

editing_id: int | None = None

def add_meal(name, calories, meal_type, date):
    cursor.execute(
        "INSERT INTO meals (name, calories, meal_type, date) VALUES (?, ?, ?, ?)",
        (name, calories, meal_type, date),
    )
    conn.commit()

def update_meal(meal_id, name, calories, meal_type, date):
    cursor.execute(
        "UPDATE meals SET name=?, calories=?, meal_type=?, date=? WHERE id=?",
        (name, calories, meal_type, date, meal_id),
    )
    conn.commit()

def delete_meal(meal_id):
    cursor.execute("DELETE FROM meals WHERE id=?", (meal_id,))
    conn.commit()

def fetch_meals(date=None):
    if date:
        cursor.execute("SELECT * FROM meals WHERE date=? ORDER BY meal_type", (date,))
    else:
        cursor.execute("SELECT * FROM meals ORDER BY date DESC, meal_type")
    return cursor.fetchall()

def total_calories(date):
    cursor.execute("SELECT SUM(calories) FROM meals WHERE date=?", (date,))
    result = cursor.fetchone()[0]
    return result if result else 0

class DietTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Diet and Calorie Tracker")
        self.setGeometry(100, 100, 900, 500)

        self.name_input = QLineEdit()
        self.calories_input = QLineEdit()
        self.meal_type_input = QComboBox()
        self.meal_type_input.addItems(["Breakfast", "Lunch", "Dinner", "Snack"])
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)

        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("Enter target calories for today")
        self.warning_label = QLabel("")
        self.warning_label.setStyleSheet("color: red; font-weight: bold;")

        self.add_btn = QPushButton("Add Meal")
        self.update_btn = QPushButton("Update Meal")
        self.delete_btn = QPushButton("Delete Meal")

        # 🔹 New label for total calorie summary
        self.summary_label = QLabel("Total Calorie Consumed: 0 kcal")
        self.summary_label.setStyleSheet("font-weight: bold; color: #1b5e20; font-size: 14px;")

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Calories", "Meal Type", "Date"])
        self.table.setColumnHidden(0, True)

        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("Food Name:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("Calories:"))
        form_layout.addWidget(self.calories_input)
        form_layout.addWidget(QLabel("Meal Type:"))
        form_layout.addWidget(self.meal_type_input)
        form_layout.addWidget(QLabel("Date:"))
        form_layout.addWidget(self.date_input)
        form_layout.addWidget(QLabel("Calorie Target:"))
        form_layout.addWidget(self.target_input)
        form_layout.addWidget(self.warning_label)
        form_layout.addWidget(self.add_btn)
        form_layout.addWidget(self.update_btn)
        form_layout.addWidget(self.delete_btn)
        form_layout.addWidget(self.summary_label)

        layout = QHBoxLayout()
        layout.addLayout(form_layout)
        layout.addWidget(self.table)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #e8f5e9, stop: 1 #a5d6a7
                );
            }
            QLabel {
                font-weight: bold;
                color: #1b5e20;
            }
            QPushButton {
                background-color: #ffffff;
                border: 2px solid #43a047;
                border-radius: 6px;
                padding: 6px;
                font-weight: bold;
                color: #1b5e20;
            }
            QPushButton:hover {
                background-color: #c8e6c9;
            }
            QLineEdit, QComboBox, QDateEdit {
                background-color: #ffffff;
                border: 1px solid #81c784;
                border-radius: 4px;
                padding: 4px;
                color: #1b5e20;
            }
            QTableWidget {
                background-color: #ffffff;
                border: 2px solid #66bb6a;
                border-radius: 8px;
                color: black;
            }
        """)

        self.add_btn.clicked.connect(self.add_meal)
        self.update_btn.clicked.connect(self.update_meal)
        self.delete_btn.clicked.connect(self.delete_meal)
        self.table.cellClicked.connect(self.cell_clicked)
        self.target_input.textChanged.connect(self.check_target)

        self.load_meals()

    def add_meal(self):
        name = self.name_input.text()
        calories = self.calories_input.text()
        meal_type = self.meal_type_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")
        if name and calories.isdigit():
            add_meal(name, int(calories), meal_type, date)
            self.load_meals()
            self.clear_inputs()
            self.check_target()

    def update_meal(self):
        global editing_id
        if editing_id is None:
            return
        name = self.name_input.text()
        calories = self.calories_input.text()
        meal_type = self.meal_type_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")
        if name and calories.isdigit():
            update_meal(editing_id, name, int(calories), meal_type, date)
            self.load_meals()
            self.clear_inputs()
            editing_id = None
            self.check_target()

    def delete_meal(self):
        global editing_id
        if editing_id is None:
            return
        delete_meal(editing_id)
        self.load_meals()
        self.clear_inputs()
        editing_id = None
        self.check_target()

    def cell_clicked(self, row, column):
        global editing_id
        editing_id = int(self.table.item(row, 0).text())
        self.name_input.setText(self.table.item(row, 1).text())
        self.calories_input.setText(self.table.item(row, 2).text())
        self.meal_type_input.setCurrentText(self.table.item(row, 3).text())
        self.date_input.setDate(QDate.fromString(self.table.item(row, 4).text(), "yyyy-MM-dd"))

    def load_meals(self):
        today = self.date_input.date().toString("yyyy-MM-dd")
        self.table.setRowCount(0)
        for row_data in fetch_meals(today):
            row_number = self.table.rowCount()
            self.table.insertRow(row_number)
            for column_number, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                self.table.setItem(row_number, column_number, item)

            calories = int(row_data[2])
            if calories <= 300:
                color = QColor(144, 238, 144, 100)
            elif 300 < calories <= 700:
                color = QColor(255, 255, 153, 100)
            else:
                color = QColor(255, 99, 71, 150)  # strong red for high amounts

            for col in range(self.table.columnCount()):
                self.table.item(row_number, col).setBackground(color)

        total = total_calories(today)
        self.summary_label.setText(f"Total Calorie Consumed: {total} kcal")
        self.check_target()

    def clear_inputs(self):
        self.name_input.clear()
        self.calories_input.clear()
        self.meal_type_input.setCurrentIndex(0)
        self.date_input.setDate(QDate.currentDate())

    def check_target(self):
        today = self.date_input.date().toString("yyyy-MM-dd")
        total = total_calories(today)
        target = self.target_input.text().strip()
        if target.isdigit():
            if total > int(target):
                self.warning_label.setText("⚠️ Calorie target exceeded!")
            else:
                self.warning_label.setText("💚 Calorie is within target!")
        else:
            self.warning_label.setText("")


app = QApplication(sys.argv)
window = DietTracker()
window.show()
sys.exit(app.exec())
