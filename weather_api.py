"""OpenWeatherMap Current Weather API client and JSON parser."""

from datetime import datetime
import os
from typing import Any, Dict, Optional

import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv is optional if the user sets environment variables directly.
    pass

API_ENDPOINT = "https://api.openweathermap.org/data/2.5/weather"
DEFAULT_TIMEOUT = 10


class WeatherAPIError(Exception):
    """Custom exception raised when fetching or parsing weather data fails."""


def get_api_key(api_key: Optional[str] = None) -> str:
    """Return the OpenWeatherMap API key from argument or environment variable."""
    key = (api_key if api_key is not None else os.getenv("OPENWEATHER_API_KEY", "")).strip()
    if not key or key == "your_api_key_here":
        raise WeatherAPIError(
            "Missing API key. Set OPENWEATHER_API_KEY in your environment or .env file."
        )
    return key


def parse_weather_data(payload: Any) -> Dict[str, Any]:
    """Safely extract required weather fields from an OpenWeatherMap JSON payload."""
    if not isinstance(payload, dict):
        raise WeatherAPIError("Unexpected API response format.")

    main_data = payload.get("main")
    weather_list = payload.get("weather")
    wind_data = payload.get("wind")
    sys_data = payload.get("sys")

    if not isinstance(main_data, dict):
        raise WeatherAPIError("Weather data is incomplete: missing temperature details.")
    if not isinstance(weather_list, list) or not weather_list or not isinstance(weather_list[0], dict):
        raise WeatherAPIError("Weather data is incomplete: missing weather condition details.")

    weather_info = weather_list[0]
    city_name = payload.get("name")
    temp = main_data.get("temp")
    feels_like = main_data.get("feels_like")
    temp_min = main_data.get("temp_min")
    temp_max = main_data.get("temp_max")
    humidity = main_data.get("humidity")
    pressure = main_data.get("pressure")
    condition = weather_info.get("main")
    description = weather_info.get("description")
    wind_speed = wind_data.get("speed") if isinstance(wind_data, dict) else None
    country = sys_data.get("country") if isinstance(sys_data, dict) else ""

    required_fields = {
        "name": city_name,
        "main.temp": temp,
        "main.feels_like": feels_like,
        "main.temp_min": temp_min,
        "main.temp_max": temp_max,
        "main.humidity": humidity,
        "main.pressure": pressure,
        "weather[0].main": condition,
        "weather[0].description": description,
        "wind.speed": wind_speed,
    }
    missing = [field for field, value in required_fields.items() if value is None]
    if missing:
        raise WeatherAPIError(
            f"Weather data is incomplete: missing {', '.join(missing)}."
        )

    timestamp = payload.get("dt")
    if isinstance(timestamp, (int, float)):
        updated_at = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
    else:
        updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    return {
        "city": str(city_name),
        "country": str(country) if country else "N/A",
        "temperature": float(temp),
        "feels_like": float(feels_like),
        "temp_min": float(temp_min),
        "temp_max": float(temp_max),
        "condition": str(condition),
        "description": str(description).capitalize(),
        "humidity": int(humidity),
        "wind_speed": float(wind_speed),
        "pressure": int(pressure),
        "updated_at": updated_at,
    }


def fetch_weather(
    city: str,
    api_key: Optional[str] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> Dict[str, Any]:
    """Fetch current weather data for the given city from OpenWeatherMap."""
    cleaned_city = (city or "").strip()
    if not cleaned_city:
        raise WeatherAPIError("Please enter a city name.")

    key = get_api_key(api_key)
    params = {
        "q": cleaned_city,
        "appid": key,
        "units": "metric",
    }

    try:
        response = requests.get(API_ENDPOINT, params=params, timeout=timeout)
    except requests.Timeout as exc:
        raise WeatherAPIError(
            "Request timed out. Please check your connection and try again."
        ) from exc
    except requests.ConnectionError as exc:
        raise WeatherAPIError(
            "Network error. Please check your internet connection and try again."
        ) from exc
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Failed to connect to the weather service: {exc}") from exc

    status_code = response.status_code
    if status_code == 404:
        raise WeatherAPIError(
            f"City '{cleaned_city}' was not found. Please check the spelling and try again."
        )
    if status_code == 401:
        raise WeatherAPIError(
            "Invalid API key. Please verify your OPENWEATHER_API_KEY configuration."
        )
    if status_code == 429:
        raise WeatherAPIError(
            "API rate limit exceeded. Please wait a moment and try again."
        )
    if 500 <= status_code < 600:
        raise WeatherAPIError(
            "The weather service is temporarily unavailable. Please try again later."
        )
    if status_code != 200:
        raise WeatherAPIError(
            f"Unexpected error from weather service (HTTP {status_code})."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise WeatherAPIError("Received an invalid JSON response from the weather service.") from exc

    return parse_weather_data(payload)
