# Real-Time Weather Application

A beginner-friendly, professionally designed desktop **Real-Time Weather Application** built with Python and Tkinter. It integrates with the **OpenWeatherMap Current Weather API** to fetch and display live weather data in Celsius for any city worldwide.

## Features

- Search for any city (including city names with spaces, e.g., `New York` or `San Francisco`)
- Displays live weather data from OpenWeatherMap:
  - City name & country code
  - Current temperature (°C)
  - Weather condition & description with emoji icons
  - Feels-like temperature (°C)
  - Minimum & maximum temperatures (°C)
  - Humidity (%)
  - Wind speed (m/s)
  - Atmospheric pressure (hPa)
  - Last updated timestamp
- Responsive modern dark-slate dashboard layout (`650 × 550` px)
- Background thread for API requests so the GUI never freezes
- Loading indicator while fetching weather data
- Graceful error handling for empty input, invalid city names, missing/invalid API keys, rate limits, server errors, timeouts, network failures, and malformed JSON

## Technologies Used

- **Language:** Python 3
- **GUI Framework:** Tkinter (native standard library)
- **HTTP Client:** `requests`
- **Environment Config:** `python-dotenv`
- **Data Format:** JSON
- **API:** [OpenWeatherMap Current Weather API](https://openweathermap.org/current)
- **Testing:** Python `unittest` (`unittest.mock`)
- **Version Control:** Git & GitHub

## API Information

- **Endpoint:** `https://api.openweathermap.org/data/2.5/weather`
- **Units:** `metric` (temperatures in Celsius, wind speed in m/s)
- **Documentation:** https://openweathermap.org/current

## Project Structure

```text
Weather App/
├── main.py                  # Tkinter GUI dashboard & background threading
├── weather_api.py           # OpenWeatherMap API client & JSON parsing
├── tests/
│   └── test_weather_api.py  # Mocked unit tests for API & error handling
├── requirements.txt         # Python dependencies
├── .env.example             # Example environment variable template
├── .gitignore               # Ignores .env, __pycache__, .venv, etc.
└── README.md                # Project documentation
```

## Requirements

- Python 3.8 or higher (with Tkinter included)
- An OpenWeatherMap API key (free tier available)

## Installation

1. Clone or open the project directory:

   ```bash
   cd "Weather App"
   ```

2. (Recommended) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## How to Obtain & Configure an OpenWeatherMap API Key

1. Sign up for a free account at [OpenWeatherMap](https://openweathermap.org/api).
2. Navigate to **API Keys** in your account dashboard and copy your active key.
3. Copy `.env.example` to `.env`:

   ```bash
   # Windows (PowerShell):
   Copy-Item .env.example .env
   # macOS / Linux:
   cp .env.example .env
   ```

4. Open `.env` and replace `your_api_key_here` with your real API key:

   ```env
   OPENWEATHER_API_KEY=your_actual_api_key_here
   ```

   Alternatively, you can set the environment variable directly in your shell:

   ```powershell
   # Windows (PowerShell)
   $env:OPENWEATHER_API_KEY="your_actual_api_key_here"
   ```

   > **Security Note:** `.env` is listed in `.gitignore` so your API key is never committed to Git or GitHub.

## Running the Application

```bash
python main.py
```

## Example Weather Display

```text
Weather Dashboard                                   OpenWeatherMap • °C
[ London                                                    ] [ Search ]
Showing current weather for London, GB.

  London, GB                                         ☁️   14.5°C
  Clouds
  Scattered clouds

  [ FEELS LIKE ]      [ HUMIDITY ]        [ WIND SPEED ]
    13.8 °C             72%                 4.6 m/s

  [ PRESSURE ]        [ MIN / MAX ]       [ LAST UPDATED ]
    1016 hPa            12.0° / 16.2°C      2026-12-27 15:10
```

## Running Unit Tests

The test suite uses `unittest.mock` so it runs offline without needing a real API key:

```bash
python -m unittest discover -s tests -v
```

## Screenshots

_Add screenshots of your running dashboard here after launching the app._
