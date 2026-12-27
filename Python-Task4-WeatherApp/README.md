
# Task 4 - Advanced Weather Application

## Oasis Infobyte Python Programming Internship

## Project Overview

The Advanced Weather Application is a Python-based desktop
application that provides current weather information,
hourly forecasts and daily forecasts using weather APIs
and an interactive graphical user interface.

## Objectives

- Retrieve real-time weather information.
- Display hourly and daily weather forecasts.
- Provide Celsius and Fahrenheit temperature conversion.
- Develop a user-friendly graphical interface.
- Implement secure API configuration and error handling.

## Features

- Modern Tkinter graphical interface
- City name and postal code search
- Current weather information
- Celsius and Fahrenheit toggle
- Current weather icons
- Humidity and wind speed
- Atmospheric pressure and visibility
- Next six hours forecast
- Next five days forecast
- Automatic IP-based location detection
- Background API requests
- Loading indicator
- Refresh weather functionality
- Clear dashboard functionality
- Input validation
- API and network error handling

## Technologies Used

- Python 3.11
- Tkinter
- Requests
- Pillow
- Python-dotenv
- Threading
- Queue
- OpenWeatherMap API
- Open-Meteo API
- IPinfo API
- Git and GitHub

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## API Configuration

1. Create an account at https://openweathermap.org/
2. Generate an API key.
3. Create a .env file using .env.example as a reference.
4. Add your API key in the following format:

```env
OPENWEATHER_API_KEY=your_api_key_here
```

## How to Run

```bash
python main.py
```

## Data Sources

- OpenWeatherMap: Current weather and weather icons.
- Open-Meteo: Hourly and daily weather forecasts.
- IPinfo: Approximate IP-based location detection.

## Project Structure

- main.py - Graphical user interface
- weather_api.py - Weather API integration
- requirements.txt - Required dependencies
- .env.example - API configuration template
- screenshots/ - Application screenshots
- README.md - Project documentation

## Screenshots

### Main Application

![Main Interface](screenshots/gui_home.png)

### Weather in Celsius

![Celsius](screenshots/weather_celsius.png)

### Weather in Fahrenheit

![Fahrenheit](screenshots/weather_fahrenheit.png)

### Hourly Forecast

![Hourly Forecast](screenshots/hourly_forecast.png)

### Daily Forecast

![Daily Forecast](screenshots/daily_forecast.png)

### Automatic Location Detection

![Auto Location](screenshots/auto_location.png)

### Error Handling

![Error Handling](screenshots/error_handling.png)

## Security and Privacy

The API key is stored locally in the .env file.
The .env file is excluded from GitHub using .gitignore.

Automatic location detection uses IPinfo to estimate
the user's location from their public IP address.

## Limitations

- Internet connectivity is required.
- Weather forecasts may change.
- API availability depends on external service providers.
- IP-based location detection may not identify the exact city.
- Different weather providers may report different values.

## Project Status

Completed - Advanced Level

## Author

Kush Suthar

Python Programming Intern - Oasis Infobyte
