🥗 Diet and Calorie Tracker System Documentation
Project Overview

The Diet and Calorie Tracker is a desktop application built with Python and PyQt6 that helps users monitor their daily food intake and maintain a balanced diet.
This system addresses the common problem of uncontrolled calorie consumption and the difficulty of keeping track of nutritional habits.

Through a simple yet functional interface, users can record their meals, set daily calorie targets, and receive real-time warnings when their intake exceeds the target. The app also includes a traffic light color-coding system — green, yellow, and red — to help users easily identify whether their meals are healthy, moderate, or high in fat, sugar, or salt.

The system stores data using SQLite, ensuring persistence and organization of user records. With its clean layout and visual feedback, the application encourages mindful eating habits and promotes a healthier lifestyle.

Features

🍽️ Meal Management – Add, update, and delete meals with details such as name, calorie content, meal type, and date.
📅 Date Selector – View and manage meal records by specific date using a calendar widget.
🎯 Calorie Target System – Set a personal calorie goal for the day; the system displays a warning if the target is exceeded and a heart symbol ❤️ if still within the target.
🚦 Traffic Light Color-Coding –
🟢 Green: Low amounts of fat, sugar, or salt (healthy meal)
🟡 Yellow: Moderate amounts (consume in balance)
🔴 Red: High amounts (limit intake)
📊 Real-Time Calorie Tracking – Automatically calculates and displays the total calories consumed for the selected date.
💾 Data Persistence – All meals are stored locally using SQLite for efficient, lightweight, and reliable data handling.
🎨 User Interface – Dark-themed interface with clean layout and intuitive control buttons for smooth navigation.
⚠️ Visual Warning System – Displays alerts when the user exceeds the target calories, helping them stay mindful of their diet.

Code Design and Structure

diet_tracker.py – Main program file that initializes the window, handles user inputs, and connects to the database.

Main Components

Database Setup:

Creates the meals table with fields: id, name, calories, meal_type, and date.
Uses SQLite3 for all database transactions.

Core Functions:

add_meal() – Adds a new record.
update_meal() – Modifies an existing meal entry.
delete_meal() – Deletes a record.
fetch_meals() – Retrieves all meals filtered by date.
total_calories() – Calculates the total daily calories.

User Interface (GUI):
Built using PyQt6 with the following widgets:

QLineEdit for text input
QComboBox for meal type selection
QDateEdit for selecting dates
QTableWidget for displaying meal records
QLabel for total calories and target warnings
QPushButton for Add, Update, and Delete actions

Calorie Target Logic:
Compares total daily calories with the user’s target.
If exceeded, displays ⚠️ “Calorie target exceeded!”
Otherwise, shows ❤️ “Within target” message.

Traffic Light System:
Colors each meal row based on calorie value:

Green (Low), Yellow (Medium), Red (High)
