# Task 2 - Advanced BMI Calculator

## Oasis Infobyte Python Programming Internship

## Project Overview

The Advanced BMI Calculator is a Python-based desktop application that calculates Body Mass Index, classifies BMI categories, stores historical records and visualizes BMI progress using graphs.

## Features

- User-friendly graphical interface
- BMI calculation with two decimal places
- Colour-coded BMI categories
- Weight and height input validation
- Multiple-user support
- SQLite database integration
- Permanent BMI record storage
- User-specific BMI history
- BMI progress visualization
- Database error handling

## Technologies Used

- Python 3.11
- Tkinter
- SQLite3
- Matplotlib
- Git and GitHub

## BMI Formula

BMI = Weight (kg) / Height (m)^2

## BMI Classification

| BMI Range | Category |
|---|---|
| Below 18.5 | Underweight |
| 18.5 to below 25 | Normal Weight |
| 25 to below 30 | Overweight |
| 30 and above | Obese |

## Installation

Install the required dependency:

`pip install -r requirements.txt`

## How to Run

`python main.py`

The SQLite database is created automatically when the application starts.

## Project Structure

- main.py - GUI and BMI calculation
- database.py - Database operations
- requirements.txt - Python dependencies
- screenshots/ - Application screenshots

## Screenshots

### Main Interface

![Main Interface](screenshots/gui_home.png)

### BMI Result

![BMI Result](screenshots/normal_bmi.png)

### BMI History

![BMI History](screenshots/bmi_history.png)

### BMI Progress Graph

![BMI Progress Graph](screenshots/bmi_progress_graph.png)

### Input Validation

![Input Validation](screenshots/input_validation.png)

## Privacy and Limitations

BMI records are stored locally in an SQLite database. The database is excluded from the public GitHub repository. The application uses names to group records and does not provide authentication or encryption.

BMI is a general adult screening measure and is not a medical diagnosis.

## Project Status

Completed - Advanced Level

## Author

Kush Suthar

Python Programming Intern - Oasis Infobyte