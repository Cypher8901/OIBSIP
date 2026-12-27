
import tkinter as tk
from tkinter import ttk
import threading
import queue
from io import BytesIO

from PIL import Image, ImageTk

from weather_api import (
    get_weather,
    WeatherError,
    detect_location,
    download_weather_icon,
    celsius_to_fahrenheit
)

BG = "#EAF2FC"
NAVY = "#172554"
BLUE = "#2563EB"
WHITE = "#FFFFFF"
GRAY = "#64748B"
RED = "#DC2626"
GREEN = "#15803D"

weather_data = None
weather_image = None
last_location = None
loading = False

result_queue = queue.Queue()

def format_temperature(value):
    if unit_var.get() == "F":
        value = celsius_to_fahrenheit(value)

    return f"{value:.1f}°{unit_var.get()}"

def create_button(parent, text, command, color=BLUE):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=9
    )

def set_loading(state):
    global loading

    loading = state

    button_state = tk.DISABLED if state else tk.NORMAL

    search_button.config(state=button_state)
    location_button.config(state=button_state)
    refresh_button.config(state=button_state)

    if state:
        loading_bar.start(10)
    else:
        loading_bar.stop()

def weather_worker(location=None, automatic=False):
    try:
        if automatic:
            location = detect_location()

        data = get_weather(location)

        icon_bytes = download_weather_icon(
            data["current"]["icon_url"]
        )

        result_queue.put(
            ("success", location, data, icon_bytes)
        )

    except WeatherError as error:
        result_queue.put(("error", str(error)))

    except Exception:
        result_queue.put(
            ("error", "Unexpected error. Please try again.")
        )

def start_search(location=None, automatic=False):
    if loading:
        return

    if not automatic:
        if location is None:
            location = city_var.get().strip()

        if not location:
            status_label.config(
                text="Please enter a city name or ZIP code.",
                fg=RED
            )
            return

    status_label.config(
        text="Detecting location..." if automatic
        else "Fetching weather information...",
        fg=BLUE
    )

    set_loading(True)

    threading.Thread(
        target=weather_worker,
        args=(location, automatic),
        daemon=True
    ).start()

def search_weather():
    start_search()

def auto_location():
    start_search(automatic=True)

def refresh_weather():
    if last_location:
        start_search(last_location)
    else:
        search_weather()

def process_results():
    global weather_data
    global weather_image
    global last_location

    try:
        while True:
            result = result_queue.get_nowait()

            set_loading(False)

            if result[0] == "error":
                status_label.config(
                    text=result[1],
                    fg=RED
                )
                continue

            _, location, data, icon_bytes = result

            weather_data = data
            last_location = location

            city_var.set(location)

            weather_image = None

            if icon_bytes:
                try:
                    image = Image.open(
                        BytesIO(icon_bytes)
                    )

                    image = image.resize(
                        (110, 110),
                        Image.Resampling.LANCZOS
                    )

                    weather_image = ImageTk.PhotoImage(
                        image
                    )

                except (OSError, ValueError):
                    weather_image = None

            display_weather()

            status_label.config(
                text="Weather updated successfully.",
                fg=GREEN
            )

    except queue.Empty:
        pass

    root.after(100, process_results)

def display_weather():
    if weather_data is None:
        return

    current = weather_data["current"]

    city_label.config(
        text=f"{current['city']}, {current['country']}"
    )

    temperature_label.config(
        text=format_temperature(
            current["temperature_c"]
        )
    )

    condition_label.config(
        text=current["condition"]
    )

    feels_label.config(
        text="Feels like " + format_temperature(
            current["feels_like"]
        )
    )

    if weather_image:
        icon_label.config(
            image=weather_image,
            text=""
        )
    else:
        icon_label.config(
            image="",
            text="Icon unavailable"
        )

    humidity_label.config(
        text=f"{current['humidity']}%"
    )

    wind_label.config(
        text=f"{current['wind_speed']:.1f} km/h"
    )

    pressure_label.config(
        text=f"{current['pressure']} hPa"
    )

    visibility_label.config(
        text=f"{current['visibility']:.1f} km"
    )

    display_hourly_forecast()
    display_daily_forecast()

def display_hourly_forecast():
    for widget in hourly_content.winfo_children():
        widget.destroy()

    for index, item in enumerate(
        weather_data["hourly"]
    ):
        card = tk.Frame(
            hourly_content,
            bg="#F1F5F9",
            padx=5,
            pady=10
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=3
        )

        hourly_content.columnconfigure(
            index,
            weight=1
        )

        time_text = item["time"].split(", ")[-1]

        tk.Label(
            card,
            text=time_text,
            bg="#F1F5F9",
            fg=GRAY,
            font=("Segoe UI", 10)
        ).pack()

        tk.Label(
            card,
            text=format_temperature(
                item["temperature_c"]
            ),
            bg="#F1F5F9",
            fg=NAVY,
            font=("Segoe UI", 15, "bold")
        ).pack(pady=5)

        tk.Label(
            card,
            text=item["condition"],
            bg="#F1F5F9",
            fg=GRAY,
            font=("Segoe UI", 9),
            wraplength=115
        ).pack()

def display_daily_forecast():
    for item in daily_table.get_children():
        daily_table.delete(item)

    for day in weather_data["daily"]:
        daily_table.insert(
            "",
            tk.END,
            values=(
                day["date"],
                day["condition"],
                format_temperature(day["max_c"]),
                format_temperature(day["min_c"])
            )
        )

def toggle_unit():
    if unit_var.get() == "C":
        unit_var.set("F")
        unit_button.config(text="Switch to Celsius")
    else:
        unit_var.set("C")
        unit_button.config(text="Switch to Fahrenheit")

    display_weather()

def clear_weather():
    global weather_data
    global weather_image
    global last_location

    if loading:
        return

    weather_data = None
    weather_image = None
    last_location = None

    city_var.set("")

    city_label.config(text="Search for a location")
    temperature_label.config(text="--")
    condition_label.config(text="--")
    feels_label.config(text="Feels like --")
    icon_label.config(image="", text="")

    humidity_label.config(text="--")
    wind_label.config(text="--")
    pressure_label.config(text="--")
    visibility_label.config(text="--")

    for widget in hourly_content.winfo_children():
        widget.destroy()

    for item in daily_table.get_children():
        daily_table.delete(item)

    status_label.config(text="Ready", fg=GRAY)

    city_entry.focus()

root = tk.Tk()

root.title("Advanced Weather App - Oasis Infobyte")
root.geometry("1050x820")
root.minsize(850, 650)
root.configure(bg=BG)

city_var = tk.StringVar(value="Mumbai")
unit_var = tk.StringVar(value="C")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    font=("Segoe UI", 10),
    rowheight=29
)

style.configure(
    "Treeview.Heading",
    background=NAVY,
    foreground=WHITE,
    font=("Segoe UI", 10, "bold")
)

header = tk.Frame(root, bg=NAVY)
header.pack(fill="x")

tk.Label(
    header,
    text="ADVANCED WEATHER APPLICATION",
    bg=NAVY,
    fg=WHITE,
    font=("Segoe UI", 23, "bold")
).pack(pady=(12, 3))

tk.Label(
    header,
    text="Oasis Infobyte | Python Programming Internship",
    bg=NAVY,
    fg="#CBD5E1",
    font=("Segoe UI", 10)
).pack(pady=(0, 12))

status_label = tk.Label(
    root,
    text="Ready",
    bg="#E2E8F0",
    fg=GRAY,
    font=("Segoe UI", 10),
    anchor="w",
    padx=15,
    pady=6
)
status_label.pack(side="bottom", fill="x")

footer = tk.Frame(root, bg=BG)
footer.pack(side="bottom", fill="x", padx=20, pady=8)

unit_button = create_button(
    footer,
    "Switch to Fahrenheit",
    toggle_unit
)
unit_button.pack(
    side="left", expand=True, fill="x", padx=3
)

refresh_button = create_button(
    footer,
    "Refresh Weather",
    refresh_weather,
    "#15803D"
)
refresh_button.pack(
    side="left", expand=True, fill="x", padx=3
)

create_button(
    footer,
    "Clear",
    clear_weather,
    "#64748B"
).pack(
    side="left", expand=True, fill="x", padx=3
)

create_button(
    footer,
    "Exit",
    root.destroy,
    RED
).pack(
    side="left", expand=True, fill="x", padx=3
)

container = tk.Frame(root, bg=BG)
container.pack(
    fill="both", expand=True, padx=20, pady=8
)

canvas = tk.Canvas(
    container,
    bg=BG,
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    container,
    orient="vertical",
    command=canvas.yview
)

canvas.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

content = tk.Frame(canvas, bg=BG)

canvas_window = canvas.create_window(
    (0, 0),
    window=content,
    anchor="nw"
)

def update_scroll_region(event):
    canvas.configure(
        scrollregion=canvas.bbox("all")
    )

def resize_content(event):
    canvas.itemconfigure(
        canvas_window,
        width=event.width
    )

content.bind("<Configure>", update_scroll_region)
canvas.bind("<Configure>", resize_content)

search_frame = tk.Frame(content, bg=BG)
search_frame.pack(fill="x", pady=(0, 8))

city_entry = tk.Entry(
    search_frame,
    textvariable=city_var,
    font=("Segoe UI", 13),
    relief="solid",
    bd=1
)
city_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=7,
    padx=(0, 8)
)

city_entry.bind(
    "<Return>",
    lambda event: search_weather()
)

search_button = create_button(
    search_frame,
    "Get Weather",
    search_weather
)
search_button.pack(side="left", padx=3)

location_button = create_button(
    search_frame,
    "Auto Location",
    auto_location,
    "#475569"
)
location_button.pack(side="left", padx=3)

loading_bar = ttk.Progressbar(
    content,
    mode="indeterminate"
)
loading_bar.pack(fill="x", pady=(0, 8))

weather_frame = tk.Frame(
    content,
    bg="#DBEAFE",
    padx=20,
    pady=12
)
weather_frame.pack(fill="x")

weather_top = tk.Frame(
    weather_frame,
    bg="#DBEAFE"
)
weather_top.pack(fill="x")

weather_text = tk.Frame(
    weather_top,
    bg="#DBEAFE"
)
weather_text.pack(
    side="left",
    fill="both",
    expand=True
)

city_label = tk.Label(
    weather_text,
    text="Search for a location",
    bg="#DBEAFE",
    fg=NAVY,
    font=("Segoe UI", 18, "bold")
)
city_label.pack(anchor="w")

temperature_label = tk.Label(
    weather_text,
    text="--",
    bg="#DBEAFE",
    fg=NAVY,
    font=("Segoe UI", 38, "bold")
)
temperature_label.pack(anchor="w")

condition_label = tk.Label(
    weather_text,
    text="--",
    bg="#DBEAFE",
    fg="#334155",
    font=("Segoe UI", 14)
)
condition_label.pack(anchor="w")

feels_label = tk.Label(
    weather_text,
    text="Feels like --",
    bg="#DBEAFE",
    fg=GRAY,
    font=("Segoe UI", 11)
)
feels_label.pack(anchor="w")

icon_label = tk.Label(
    weather_top,
    bg="#DBEAFE",
    fg=GRAY
)
icon_label.pack(side="right", padx=20)

details_frame = tk.Frame(
    weather_frame,
    bg="#DBEAFE"
)
details_frame.pack(fill="x", pady=(12, 0))

def create_detail(parent, title, column):
    frame = tk.Frame(
        parent,
        bg=WHITE,
        padx=10,
        pady=8
    )

    frame.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=4
    )

    parent.columnconfigure(column, weight=1)

    tk.Label(
        frame,
        text=title,
        bg=WHITE,
        fg=GRAY,
        font=("Segoe UI", 10)
    ).pack()

    value_label = tk.Label(
        frame,
        text="--",
        bg=WHITE,
        fg=NAVY,
        font=("Segoe UI", 13, "bold")
    )
    value_label.pack(pady=3)

    return value_label

humidity_label = create_detail(
    details_frame, "Humidity", 0
)

wind_label = create_detail(
    details_frame, "Wind Speed", 1
)

pressure_label = create_detail(
    details_frame, "Pressure", 2
)

visibility_label = create_detail(
    details_frame, "Visibility", 3
)

hourly_frame = tk.LabelFrame(
    content,
    text="Next 6 Hours Forecast",
    bg=WHITE,
    fg=NAVY,
    font=("Segoe UI", 12, "bold"),
    padx=10,
    pady=10
)
hourly_frame.pack(fill="x", pady=10)

hourly_content = tk.Frame(
    hourly_frame,
    bg=WHITE
)
hourly_content.pack(fill="x")

daily_frame = tk.LabelFrame(
    content,
    text="Next 5 Days Forecast",
    bg=WHITE,
    fg=NAVY,
    font=("Segoe UI", 12, "bold"),
    padx=10,
    pady=8
)
daily_frame.pack(fill="x")

columns = (
    "Date",
    "Condition",
    "Maximum",
    "Minimum"
)

daily_table = ttk.Treeview(
    daily_frame,
    columns=columns,
    show="headings",
    height=5
)

for column in columns:
    daily_table.heading(
        column,
        text=column
    )

    daily_table.column(
        column,
        anchor="center",
        width=150,
        minwidth=90
    )

daily_table.pack(fill="x")

tk.Label(
    content,
    text="Weather: OpenWeatherMap | Forecasts: Open-Meteo",
    bg=BG,
    fg=GRAY,
    font=("Segoe UI", 9)
).pack(pady=8)

root.after(100, process_results)

city_entry.focus()

root.mainloop()