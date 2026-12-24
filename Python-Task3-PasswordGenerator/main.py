
import tkinter as tk
from tkinter import ttk, messagebox
import pyperclip

from generator import generate_password, check_strength


history = []


def copy_password():
    password = password_var.get()

    if not password:
        messagebox.showwarning(
            "Warning", "Generate a password first."
        )
        return

    try:
        pyperclip.copy(password)

        status_var.set("Password copied to clipboard.")

    except pyperclip.PyperclipException:
        messagebox.showerror(
            "Clipboard Error",
            "Unable to access the clipboard."
        )


def update_history():
    history_list.delete(0, tk.END)

    for password in history:
        history_list.insert(tk.END, password)


def generate():
    try:
        password = generate_password(
            length=length_var.get(),
            uppercase=upper_var.get(),
            lowercase=lower_var.get(),
            numbers=number_var.get(),
            symbols=symbol_var.get(),
            exclude_ambiguous=ambiguous_var.get()
        )

        password_var.set(password)

        strength, score, color = check_strength(password)

        strength_label.config(
            text=f"Password Strength: {strength}",
            fg=color
        )

        style.configure(
            "Strength.Horizontal.TProgressbar",
            background=color
        )

        strength_bar["value"] = score

        history.insert(0, password)

        if len(history) > 5:
            history.pop()

        update_history()

        try:
            pyperclip.copy(password)

            status_var.set(
                "Password generated and copied automatically."
            )

        except pyperclip.PyperclipException:
            status_var.set(
                "Password generated. Clipboard unavailable."
            )

    except ValueError as error:
        messagebox.showerror("Input Error", str(error))


def clear():
    password_var.set("")

    strength_label.config(
        text="Password Strength: --",
        fg="#64748B"
    )

    strength_bar["value"] = 0

    status_var.set("Password display cleared.")


def clear_history():
    history.clear()
    update_history()

    status_var.set("Session history cleared.")


def create_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=9
    )


root = tk.Tk()
root.title("Advanced Password Generator - Oasis Infobyte")
root.geometry("780x850")
root.minsize(650, 700)
root.configure(bg="#F1F5F9")


password_var = tk.StringVar()
length_var = tk.IntVar(value=16)

upper_var = tk.BooleanVar(value=True)
lower_var = tk.BooleanVar(value=True)
number_var = tk.BooleanVar(value=True)
symbol_var = tk.BooleanVar(value=True)

ambiguous_var = tk.BooleanVar(value=False)

status_var = tk.StringVar(value="Ready")


style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Strength.Horizontal.TProgressbar",
    troughcolor="#E2E8F0",
    background="#16A34A",
    thickness=12
)


header = tk.Frame(root, bg="#172554")
header.pack(fill="x")

tk.Label(
    header,
    text="ADVANCED PASSWORD GENERATOR",
    font=("Segoe UI", 21, "bold"),
    bg="#172554",
    fg="white"
).pack(pady=(15, 4))

tk.Label(
    header,
    text="Oasis Infobyte | Python Programming Internship",
    font=("Segoe UI", 11),
    bg="#172554",
    fg="#CBD5E1"
).pack(pady=(0, 15))


content = tk.Frame(root, bg="#F1F5F9")
content.pack(fill="both", expand=True, padx=20, pady=12)


result_frame = tk.LabelFrame(
    content,
    text="Generated Password",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#172554",
    padx=15,
    pady=12
)
result_frame.pack(fill="x")


password_row = tk.Frame(result_frame, bg="white")
password_row.pack(fill="x")

password_entry = tk.Entry(
    password_row,
    textvariable=password_var,
    font=("Consolas", 16),
    state="readonly",
    readonlybackground="#F1F5F9",
    fg="#172554",
    relief="flat"
)
password_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=10,
    padx=(0, 10)
)

create_button(
    password_row,
    "Copy",
    copy_password,
    "#2563EB"
).pack(side="right")


strength_label = tk.Label(
    result_frame,
    text="Password Strength: --",
    font=("Segoe UI", 11, "bold"),
    bg="white",
    fg="#64748B"
)
strength_label.pack(anchor="w", pady=(12, 5))


strength_bar = ttk.Progressbar(
    result_frame,
    style="Strength.Horizontal.TProgressbar",
    maximum=100,
    mode="determinate"
)
strength_bar.pack(fill="x", pady=(0, 5))


settings_frame = tk.LabelFrame(
    content,
    text="Password Settings",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#172554",
    padx=15,
    pady=10
)
settings_frame.pack(fill="x", pady=12)


tk.Label(
    settings_frame,
    text="Password Length",
    font=("Segoe UI", 11, "bold"),
    bg="white",
    fg="#334155"
).pack(anchor="w")


length_slider = tk.Scale(
    settings_frame,
    from_=8,
    to=64,
    resolution=1,
    orient="horizontal",
    variable=length_var,
    bg="white",
    fg="#172554",
    troughcolor="#DBEAFE",
    highlightthickness=0,
    font=("Segoe UI", 10)
)
length_slider.pack(fill="x", pady=(0, 5))


checkbox_frame = tk.Frame(settings_frame, bg="white")
checkbox_frame.pack(fill="x", pady=5)

options = [
    ("Uppercase Letters (A-Z)", upper_var),
    ("Lowercase Letters (a-z)", lower_var),
    ("Numbers (0-9)", number_var),
    ("Special Characters (!@#$)", symbol_var)
]

for index, (text, variable) in enumerate(options):
    tk.Checkbutton(
        checkbox_frame,
        text=text,
        variable=variable,
        bg="white",
        fg="#334155",
        activebackground="white",
        font=("Segoe UI", 10)
    ).grid(
        row=index // 2,
        column=index % 2,
        sticky="w",
        padx=5,
        pady=4
    )


tk.Checkbutton(
    settings_frame,
    text="Exclude ambiguous characters (0, O, 1, l, I, |)",
    variable=ambiguous_var,
    bg="white",
    fg="#334155",
    activebackground="white",
    font=("Segoe UI", 10)
).pack(anchor="w", pady=5)


create_button(
    settings_frame,
    "Generate Password",
    generate,
    "#2563EB"
).pack(fill="x", pady=(8, 4))


history_frame = tk.LabelFrame(
    content,
    text="Recent Passwords - Last 5",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#172554",
    padx=15,
    pady=10
)
history_frame.pack(fill="both", expand=True)


history_list = tk.Listbox(
    history_frame,
    font=("Consolas", 11),
    height=5,
    bg="#F8FAFC",
    fg="#172554",
    relief="flat"
)
history_list.pack(fill="both", expand=True)


tk.Label(
    history_frame,
    text="History is temporary and is not saved to disk.",
    bg="white",
    fg="#64748B",
    font=("Segoe UI", 9)
).pack(anchor="w", pady=(6, 0))


button_frame = tk.Frame(content, bg="#F1F5F9")
button_frame.pack(fill="x", pady=10)


create_button(
    button_frame,
    "Clear Password",
    clear,
    "#475569"
).pack(side="left", expand=True, fill="x", padx=3)

create_button(
    button_frame,
    "Clear History",
    clear_history,
    "#E67E22"
).pack(side="left", expand=True, fill="x", padx=3)

create_button(
    button_frame,
    "Exit",
    root.destroy,
    "#DC2626"
).pack(side="left", expand=True, fill="x", padx=3)


status_label = tk.Label(
    root,
    textvariable=status_var,
    bg="#E2E8F0",
    fg="#475569",
    font=("Segoe UI", 10),
    anchor="w",
    padx=12,
    pady=6
)
status_label.pack(side="bottom", fill="x")


root.mainloop()
