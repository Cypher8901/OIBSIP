# Task 3 - Advanced Random Password Generator

## Oasis Infobyte Python Programming Internship

## Project Overview

The Advanced Random Password Generator is a Python-based desktop application that generates secure and customizable random passwords using the cryptographically secure secrets module.

## Objectives

- Generate secure random passwords.
- Provide customizable password settings.
- Implement clipboard integration.
- Display password strength and temporary password history.

## Features

- User-friendly graphical interface
- Custom password length from 8 to 64 characters
- Uppercase and lowercase letter selection
- Number and special character selection
- Cryptographically secure password generation
- Guaranteed inclusion of selected character types
- Colour-coded password strength indicator
- Automatic clipboard copying
- Manual copy-to-clipboard button
- Ambiguous character exclusion
- Last five generated passwords
- Clear password and history options
- Input validation and error handling
- Automated unit testing

## Technologies Used

- Python 3.11
- Tkinter
- Secrets
- String
- Pyperclip
- Unittest
- Git and GitHub

## Installation

`pip install -r requirements.txt`

## How to Run

`python main.py`

## Automated Testing

`python -m unittest test_generator -v`

## Project Structure

- main.py - Graphical user interface
- generator.py - Password generation and strength logic
- test_generator.py - Automated unit tests
- requirements.txt - Required Python dependencies
- screenshots/ - Application screenshots

## Screenshots

### Main Interface

![Main Interface](screenshots/gui_home.png)

### Strong Password

![Strong Password](screenshots/strong_password.png)

### Password History

![Password History](screenshots/password_history.png)

### Input Validation

![Input Validation](screenshots/input_validation.png)

### Automated Testing

![Test Results](screenshots/test_results.png)

## Security and Privacy

The application uses Python's secrets module for cryptographically secure random password generation.

Password history is stored temporarily in memory and is not saved to a database or file. History is lost when the application closes.

Generated passwords are automatically copied to the system clipboard. Users should be aware that clipboard contents may remain accessible after the application closes.

The password strength indicator is a simplified estimate based on password length and character diversity.

All screenshots contain disposable demonstration passwords.

## Project Status

Completed - Advanced Level

## Author

Kush Suthar

Python Programming Intern - Oasis Infobyte