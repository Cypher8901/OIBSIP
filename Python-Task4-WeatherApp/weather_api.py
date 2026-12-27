
import os
import re
import requests

from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

API_KEY = os.getenv("OPENWEATHER_API_KEY")

WEATHER_URL = (
    "https://api.openweathermap.org/data/2.5/weather"
)

FORECAST_URL = (
    "https://api.open-meteo.com/v1/forecast"
)

class WeatherError(Exception):
    pass

def request_data(url, params):
    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        if response.status_code == 401:
            raise WeatherError(
                "Invalid or inactive API key."
            )

        if response.status_code == 404:
            raise WeatherError(
                "Location not found."
            )

        if response.status_code == 429:
            raise WeatherError(
                "API request limit reached. Try again later."
            )

        if response.status_code == 400:
            raise WeatherError(
                "Invalid location or API request."
            )

        if not response.ok:
            raise WeatherError(
                f"Weather service error: {response.status_code}"
            )

        return response.json()

    except requests.exceptions.Timeout:
        raise WeatherError(
            "Request timed out. Please try again."
        )

    except requests.exceptions.ConnectionError:
        raise WeatherError(
            "Internet connection unavailable."
        )

    except requests.exceptions.RequestException:
        raise WeatherError(
            "Unable to connect to the weather service."
        )

    except ValueError:
        raise WeatherError(
            "Invalid response from weather service."
        )

def celsius_to_fahrenheit(celsius):
    return (celsius * 9 / 5) + 32

def get_current_weather(location):
    location = location.strip()

    if not location:
        raise WeatherError(
            "Please enter a city name or ZIP code."
        )

    if not API_KEY or API_KEY == "your_actual_api_key_here":
        raise WeatherError(
            "API key missing. Check your .env file."
        )

    params = {
        "appid": API_KEY,
        "units": "metric"
    }

    if re.fullmatch(r"\d+(,[A-Za-z]{2})?", location):
        if "," not in location:
            location += ",IN"

        params["zip"] = location

    else:
        params["q"] = location

    data = request_data(WEATHER_URL, params)

    try:
        temperature = data["main"]["temp"]

        icon = data["weather"][0]["icon"]

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature_c": temperature,
            "temperature_f": celsius_to_fahrenheit(
                temperature
            ),
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "condition": data["weather"][0]["description"].title(),
            "wind_speed": data["wind"]["speed"] * 3.6,
            "visibility": data.get("visibility", 0) / 1000,
            "latitude": data["coord"]["lat"],
            "longitude": data["coord"]["lon"],
            "icon": icon,
            "icon_url": (
                f"https://openweathermap.org/img/wn/{icon}@2x.png"
            )
        }

    except (KeyError, IndexError, TypeError):
        raise WeatherError(
            "Incomplete weather information received."
        )

def weather_description(code):
    descriptions = {
        0: "Clear Sky",
        1: "Mainly Clear",
        2: "Partly Cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Freezing Fog",
        51: "Light Drizzle",
        53: "Moderate Drizzle",
        55: "Heavy Drizzle",
        56: "Light Freezing Drizzle",
        57: "Heavy Freezing Drizzle",
        61: "Light Rain",
        63: "Moderate Rain",
        65: "Heavy Rain",
        66: "Light Freezing Rain",
        67: "Heavy Freezing Rain",
        71: "Light Snow",
        73: "Moderate Snow",
        75: "Heavy Snow",
        77: "Snow Grains",
        80: "Light Rain Showers",
        81: "Moderate Rain Showers",
        82: "Heavy Rain Showers",
        85: "Light Snow Showers",
        86: "Heavy Snow Showers",
        95: "Thunderstorm",
        96: "Thunderstorm with Hail",
        99: "Severe Thunderstorm with Hail"
    }

    return descriptions.get(code, "Unknown")

def get_forecast(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m",
        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "weather_code"
        ),
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "weather_code"
        ),
        "timezone": "auto",
        "forecast_days": 6
    }

    data = request_data(FORECAST_URL, params)

    try:
        hourly_data = data["hourly"]
        daily_data = data["daily"]

        current_time = datetime.fromisoformat(
            data["current"]["time"]
        )

        hourly_forecast = []

        for index, time in enumerate(hourly_data["time"]):
            forecast_time = datetime.fromisoformat(time)

            if (
                current_time < forecast_time
                <= current_time + timedelta(hours=6)
            ):
                temperature = hourly_data[
                    "temperature_2m"
                ][index]

                hourly_forecast.append({
                    "time": forecast_time.strftime(
                        "%d %b, %I:%M %p"
                    ),
                    "temperature_c": temperature,
                    "temperature_f": celsius_to_fahrenheit(
                        temperature
                    ),
                    "humidity": hourly_data[
                        "relative_humidity_2m"
                    ][index],
                    "condition": weather_description(
                        hourly_data["weather_code"][index]
                    )
                })

        daily_forecast = []

        for index in range(1, 6):
            date = datetime.fromisoformat(
                daily_data["time"][index]
            )

            maximum = daily_data[
                "temperature_2m_max"
            ][index]

            minimum = daily_data[
                "temperature_2m_min"
            ][index]

            daily_forecast.append({
                "date": date.strftime("%a, %d %b"),
                "max_c": maximum,
                "min_c": minimum,
                "max_f": celsius_to_fahrenheit(maximum),
                "min_f": celsius_to_fahrenheit(minimum),
                "condition": weather_description(
                    daily_data["weather_code"][index]
                )
            })

        return {
            "hourly": hourly_forecast,
            "daily": daily_forecast
        }

    except (KeyError, IndexError, TypeError, ValueError):
        raise WeatherError(
            "Incomplete forecast information received."
        )

def get_weather(location):
    current = get_current_weather(location)

    forecast = get_forecast(
        current["latitude"],
        current["longitude"]
    )

    return {
        "current": current,
        "hourly": forecast["hourly"],
        "daily": forecast["daily"]
    }

def detect_location():
    data = request_data(
        "https://ipinfo.io/json",
        {}
    )

    city = data.get("city")
    country = data.get("country")

    if not city or not country:
        raise WeatherError(
            "Unable to detect location. Enter a city manually."
        )

    return f"{city},{country}"

def download_weather_icon(icon_url):
    try:
        response = requests.get(
            icon_url,
            timeout=10
        )

        response.raise_for_status()

        return response.content

    except requests.exceptions.RequestException:
        return None