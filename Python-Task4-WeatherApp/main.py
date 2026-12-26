
from weather_api import get_weather, WeatherError

def main():
    print("=" * 60)
    print("           WEATHER APPLICATION")
    print("       Oasis Infobyte Python Internship")
    print("=" * 60)

    while True:
        location = input(
            "\nEnter city name or ZIP code: "
        ).strip()

        try:
            data = get_weather(location)

            current = data["current"]

            print("\n" + "=" * 60)
            print("CURRENT WEATHER")
            print("=" * 60)

            print(
                "Location:",
                current["city"],
                current["country"]
            )

            print(
                f"Temperature: "
                f"{current['temperature_c']:.2f} °C"
            )

            print(
                f"Temperature: "
                f"{current['temperature_f']:.2f} °F"
            )

            print(
                f"Feels Like: "
                f"{current['feels_like']:.2f} °C"
            )

            print(
                "Humidity:",
                str(current["humidity"]) + "%"
            )

            print(
                "Condition:",
                current["condition"]
            )

            print(
                f"Wind Speed: "
                f"{current['wind_speed']:.2f} km/h"
            )

            print(
                "Pressure:",
                current["pressure"],
                "hPa"
            )

            print(
                "Visibility:",
                current["visibility"],
                "km"
            )

            print("\n" + "=" * 60)
            print("NEXT 6 HOURS FORECAST")
            print("=" * 60)

            for item in data["hourly"]:
                print(
                    f"{item['time']} | "
                    f"{item['temperature_c']:.1f} °C | "
                    f"{item['condition']}"
                )

            print("\n" + "=" * 60)
            print("NEXT 5 DAYS FORECAST")
            print("=" * 60)

            for item in data["daily"]:
                print(
                    f"{item['date']} | "
                    f"Max: {item['max_c']:.1f} °C | "
                    f"Min: {item['min_c']:.1f} °C | "
                    f"{item['condition']}"
                )

        except WeatherError as error:
            print("\nError:", error)

        choice = input(
            "\nSearch another location? (yes/no): "
        ).strip().lower()

        if choice != "yes":
            print("Thank you for using Weather Application!")
            break

if __name__ == "__main__":
    main()