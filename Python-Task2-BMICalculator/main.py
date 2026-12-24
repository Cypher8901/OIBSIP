
import tkinter as tk
from tkinter import ttk, messagebox
import math
import sqlite3
import matplotlib.pyplot as plt

from database import (
    create_database,
    save_record,
    get_records,
    get_bmi_history
)


def calculate_bmi(weight, height):
    if not math.isfinite(weight) or not math.isfinite(height):
        raise ValueError("Enter valid finite numbers.")

    if weight <= 0 or height <= 0:
        raise ValueError("Weight and height must be greater than zero.")

    bmi = weight / (height ** 2)

    if not math.isfinite(bmi) or bmi <= 0:
        raise ValueError("Enter realistic weight and height values.")

    return bmi


def classify_bmi(bmi):
    if bmi < 18.5:
        return "Underweight", "#2980B9"
    elif bmi < 25:
        return "Normal Weight", "#218C54"
    elif bmi < 30:
        return "Overweight", "#E67E22"
    else:
        return "Obese", "#C0392B"


def read_inputs():
    name = name_entry.get().strip()

    if not name:
        raise ValueError("Please enter your name.")

    try:
        weight = float(weight_entry.get())
        height = float(height_entry.get())
    except ValueError:
        raise ValueError("Weight and height must be numeric.")

    bmi = calculate_bmi(weight, height)
    category, color = classify_bmi(bmi)

    return name, weight, height, bmi, category, color


def calculate():
    try:
        name, weight, height, bmi, category, color = read_inputs()

        bmi_label.config(text=f"{bmi:.2f}", fg=color)
        category_label.config(text=category, fg=color)
        status_label.config(text="BMI calculated successfully.",
                            fg="#218C54")

    except (ValueError, OverflowError, ZeroDivisionError) as error:
        bmi_label.config(text="--", fg="#183B56")
        category_label.config(text="Invalid Input", fg="#C0392B")
        status_label.config(text="Please check your input.",
                            fg="#C0392B")
        messagebox.showerror("Input Error", str(error))


def save():
    try:
        name, weight, height, bmi, category, color = read_inputs()

        save_record(name, weight, height, bmi, category)

        bmi_label.config(text=f"{bmi:.2f}", fg=color)
        category_label.config(text=category, fg=color)
        status_label.config(text="Record saved successfully.",
                            fg="#218C54")

        refresh_history()

        messagebox.showinfo("Success", "BMI record saved successfully!")

    except (ValueError, OverflowError, ZeroDivisionError) as error:
        messagebox.showerror("Input Error", str(error))

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


def refresh_history(name=None):
    try:
        records = get_records(name)

        for item in history_table.get_children():
            history_table.delete(item)

        for record in records:
            history_table.insert(
                "", tk.END,
                values=(
                    record[0],
                    record[1],
                    record[2],
                    record[3],
                    f"{record[4]:.2f}",
                    record[5],
                    record[6]
                )
            )

        history_title.config(
            text=f"BMI History - {name}" if name
            else "BMI History - All Users"
        )

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


def view_history():
    name = name_entry.get().strip()

    if not name:
        messagebox.showwarning("Warning", "Please enter a user name.")
        return

    refresh_history(name)


def show_graph():
    name = name_entry.get().strip()

    if not name:
        messagebox.showwarning("Warning", "Please enter a user name.")
        return

    try:
        records = get_bmi_history(name)

        if not records:
            messagebox.showwarning("No Data", "No BMI records found.")
            return

        dates = [record[0] for record in records]
        bmi_values = [record[1] for record in records]
        positions = list(range(len(records)))

        plt.figure(figsize=(10, 5))

        plt.plot(
            positions,
            bmi_values,
            marker="o",
            color="#176B87",
            linewidth=2,
            label="BMI"
        )

        plt.axhline(18.5, color="blue", linestyle="--",
                    label="Underweight boundary")

        plt.axhline(25, color="orange", linestyle="--",
                    label="Overweight boundary")

        plt.axhline(30, color="red", linestyle="--",
                    label="Obese boundary")

        plt.title(f"BMI Progress - {name}")
        plt.xlabel("Date and Time")
        plt.ylabel("BMI")
        plt.xticks(positions, dates, rotation=30, ha="right")
        plt.grid(alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.show(block=False)

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


def clear():
    name_entry.delete(0, tk.END)
    weight_entry.delete(0, tk.END)
    height_entry.delete(0, tk.END)

    bmi_label.config(text="--", fg="#183B56")
    category_label.config(text="Enter your details", fg="#64748B")
    status_label.config(text="Ready", fg="#64748B")

    name_entry.focus()


root = tk.Tk()
root.title("Advanced BMI Calculator - Oasis Infobyte")
root.geometry("1050x720")
root.minsize(900, 650)
root.configure(bg="#F0F4F8")

try:
    create_database()
except sqlite3.Error as error:
    messagebox.showerror("Database Error", str(error))
    root.destroy()
    raise SystemExit(1)


header = tk.Frame(root, bg="#183B56")
header.pack(fill="x")

tk.Label(
    header,
    text="ADVANCED BMI CALCULATOR",
    font=("Segoe UI", 24, "bold"),
    bg="#183B56",
    fg="white"
).pack(pady=(15, 3))

tk.Label(
    header,
    text="Oasis Infobyte | Python Programming Internship",
    font=("Segoe UI", 11),
    bg="#183B56",
    fg="#C5D9E8"
).pack(pady=(0, 15))


content = tk.Frame(root, bg="#F0F4F8")
content.pack(fill="both", expand=True, padx=20, pady=15)

top_frame = tk.Frame(content, bg="#F0F4F8")
top_frame.pack(fill="x")

top_frame.columnconfigure(0, weight=1)
top_frame.columnconfigure(1, weight=1)


input_frame = tk.LabelFrame(
    top_frame,
    text="Enter Your Details",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#183B56",
    padx=20,
    pady=15
)
input_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))


def create_input(parent, label_text):
    tk.Label(
        parent,
        text=label_text,
        font=("Segoe UI", 10),
        bg="white",
        fg="#334155"
    ).pack(anchor="w", pady=(4, 2))

    entry = tk.Entry(
        parent,
        font=("Segoe UI", 12),
        relief="solid",
        bd=1
    )
    entry.pack(fill="x", ipady=4, pady=(0, 5))

    return entry


name_entry = create_input(input_frame, "Name")
weight_entry = create_input(input_frame, "Weight (kg)")
height_entry = create_input(input_frame, "Height (meters)")


def create_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=9
    )


create_button(
    input_frame, "Calculate BMI", calculate, "#176B87"
).pack(fill="x", pady=(10, 0))


result_frame = tk.LabelFrame(
    top_frame,
    text="Your BMI Result",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#183B56",
    padx=20,
    pady=15
)
result_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0))


bmi_label = tk.Label(
    result_frame,
    text="--",
    font=("Segoe UI", 42, "bold"),
    bg="white",
    fg="#183B56"
)
bmi_label.pack(pady=(10, 0))

category_label = tk.Label(
    result_frame,
    text="Enter your details",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="#64748B"
)
category_label.pack(pady=5)

tk.Label(
    result_frame,
    text="BMI = Weight / Height²",
    font=("Segoe UI", 10),
    bg="white",
    fg="#64748B"
).pack(pady=5)


legend_frame = tk.Frame(result_frame, bg="white")
legend_frame.pack(pady=10)

for text, color in [
    ("Underweight", "#2980B9"),
    ("Normal", "#218C54"),
    ("Overweight", "#E67E22"),
    ("Obese", "#C0392B")
]:
    tk.Label(
        legend_frame,
        text=text,
        bg=color,
        fg="white",
        font=("Segoe UI", 8),
        padx=5,
        pady=5
    ).pack(side="left", padx=2)


create_button(
    result_frame, "Save Record", save, "#218C54"
).pack(fill="x", pady=10)


button_frame = tk.Frame(content, bg="#F0F4F8")
button_frame.pack(fill="x", pady=12)

buttons = [
    ("View User History", view_history, "#176B87"),
    ("All Records", refresh_history, "#475569"),
    ("Show Graph", show_graph, "#7C3AED"),
    ("Clear", clear, "#E67E22"),
    ("Exit", root.destroy, "#C0392B")
]

for text, command, color in buttons:
    create_button(
        button_frame, text, command, color
    ).pack(side="left", expand=True, fill="x", padx=4)


history_title = tk.Label(
    content,
    text="BMI History - All Users",
    font=("Segoe UI", 13, "bold"),
    bg="#F0F4F8",
    fg="#183B56"
)
history_title.pack(anchor="w", pady=(0, 6))


table_frame = tk.Frame(content, bg="white")
table_frame.pack(fill="both", expand=True)

columns = ("ID", "Name", "Weight", "Height", "BMI", "Category", "Date")

history_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=6
)

widths = [45, 130, 85, 85, 80, 145, 180]

for column, width in zip(columns, widths):
    history_table.heading(column, text=column)
    history_table.column(column, width=width, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=history_table.yview
)

history_table.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
history_table.pack(side="left", fill="both", expand=True)


style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    font=("Segoe UI", 10),
    rowheight=28
)

style.configure(
    "Treeview.Heading",
    font=("Segoe UI", 10, "bold"),
    background="#183B56",
    foreground="white"
)


status_label = tk.Label(
    root,
    text="Ready",
    font=("Segoe UI", 10),
    bg="#E2E8F0",
    fg="#64748B",
    anchor="w",
    padx=15,
    pady=6
)
status_label.pack(fill="x", side="bottom")

refresh_history()
name_entry.focus()

root.mainloop()
