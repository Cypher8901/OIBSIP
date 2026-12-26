# Task 4 - Advanced Weather Application

## Oasis Infobyte Python Programming Internship

## Project Overview

The Advanced Weather Application is a Python-based application that retrieves current weather information and forecasts for user-specified locations using weather APIs.

## Objectives

- Retrieve real-time weather information.
- Display current temperature and weather conditions.
- Provide hourly and daily weather forecasts.
- Implement a user-friendly graphical interface.

## Implemented Features

- City name and postal code search
- OpenWeatherMap API integration
- Open-Meteo forecast integration
- Current temperature in Celsius and Fahrenheit
- Humidity and atmospheric pressure
- Weather conditions
- Wind speed and visibility
- Next six hours forecast
- Next five days forecast
- API error handling
- Input validation
- Secure API key configuration

## Technologies Used

- Python 3.11
- Requests
- Python-dotenv
- OpenWeatherMap API
- Open-Meteo API
- Tkinter
- Pillow
- Git and GitHub

## Installation

`pip install -r requirements.txt`

## API Configuration

1. Create an account at https://openweathermap.org/
2. Generate an API key.
3. Create a .env file using .env.example as a reference.
4. Add the OpenWeatherMap API key.

## How to Run

`python main.py`

## Data Sources

- OpenWeatherMap: Current weather information and weather icons.
- Open-Meteo: Hourly and daily weather forecasts.

## Project Structure

- main.py - Application interface
- weather_api.py - Weather API integration
- .env.example - API configuration template
- requirements.txt - Python dependencies
- screenshots/ - Application screenshots

## Security

The API key is stored locally in the .env file. This file is excluded from the public GitHub repository using .gitignore.

## Upcoming Features

- Advanced graphical user interface
- Weather icons
- Celsius and Fahrenheit toggle
- Hourly and daily forecast panels
- Optional automatic location detection

## Project Status

In Progress - Backend Implementation Completed

## Author

Kush Suthar

Python Programming Intern - Oasis Infobyte