"""Unit tests for the OpenWeatherMap API client (weather_api.py)."""

import unittest
from unittest.mock import Mock, patch

import requests

from weather_api import WeatherAPIError, fetch_weather, get_api_key, parse_weather_data


def make_sample_payload():
    """Return a realistic OpenWeatherMap Current Weather JSON payload."""
    return {
        "name": "London",
        "sys": {"country": "GB"},
        "main": {
            "temp": 14.5,
            "feels_like": 13.8,
            "temp_min": 12.0,
            "temp_max": 16.2,
            "humidity": 72,
            "pressure": 1016,
        },
        "weather": [
            {
                "main": "Clouds",
                "description": "scattered clouds",
            }
        ],
        "wind": {"speed": 4.6},
        "dt": 1700000000,
    }


class TestWeatherAPI(unittest.TestCase):
    """Test suite for API communication, parsing, and error handling."""

    @patch("weather_api.requests.get")
    def test_successful_api_response(self, mock_get):
        mock_response = Mock(status_code=200)
        mock_response.json.return_value = make_sample_payload()
        mock_get.return_value = mock_response

        result = fetch_weather("London", api_key="test-key")

        self.assertEqual(result["city"], "London")
        self.assertEqual(result["country"], "GB")
        self.assertEqual(result["condition"], "Clouds")
        mock_get.assert_called_once()
        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["params"]["q"], "London")
        self.assertEqual(kwargs["params"]["appid"], "test-key")
        self.assertEqual(kwargs["params"]["units"], "metric")

    def test_temperature_extraction(self):
        result = parse_weather_data(make_sample_payload())
        self.assertEqual(result["temperature"], 14.5)
        self.assertEqual(result["feels_like"], 13.8)
        self.assertEqual(result["temp_min"], 12.0)
        self.assertEqual(result["temp_max"], 16.2)

    def test_humidity_extraction(self):
        result = parse_weather_data(make_sample_payload())
        self.assertEqual(result["humidity"], 72)

    def test_wind_speed_extraction(self):
        result = parse_weather_data(make_sample_payload())
        self.assertEqual(result["wind_speed"], 4.6)

    def test_weather_description_extraction(self):
        result = parse_weather_data(make_sample_payload())
        self.assertEqual(result["description"], "Scattered clouds")

    def test_empty_city_raises_error(self):
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("   ", api_key="test-key")
        self.assertIn("enter a city name", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_invalid_city_404(self, mock_get):
        mock_get.return_value = Mock(status_code=404)
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("InvalidCityXYZ", api_key="test-key")
        self.assertIn("not found", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_invalid_api_key_401(self, mock_get):
        mock_get.return_value = Mock(status_code=401)
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="bad-key")
        self.assertIn("invalid api key", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_rate_limit_429(self, mock_get):
        mock_get.return_value = Mock(status_code=429)
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="test-key")
        self.assertIn("rate limit", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_server_error_500(self, mock_get):
        mock_get.return_value = Mock(status_code=503)
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="test-key")
        self.assertIn("unavailable", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_network_connection_failure(self, mock_get):
        mock_get.side_effect = requests.ConnectionError("No internet")
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="test-key")
        self.assertIn("network error", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_request_timeout(self, mock_get):
        mock_get.side_effect = requests.Timeout("Timed out")
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="test-key")
        self.assertIn("timed out", str(ctx.exception).lower())

    def test_missing_json_fields(self):
        incomplete = {"name": "London", "main": {"temp": 14.5}}
        with self.assertRaises(WeatherAPIError) as ctx:
            parse_weather_data(incomplete)
        self.assertIn("incomplete", str(ctx.exception).lower())

    @patch("weather_api.requests.get")
    def test_invalid_json_response(self, mock_get):
        mock_response = Mock(status_code=200)
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response
        with self.assertRaises(WeatherAPIError) as ctx:
            fetch_weather("London", api_key="test-key")
        self.assertIn("invalid json", str(ctx.exception).lower())

    @patch.dict("os.environ", {"OPENWEATHER_API_KEY": ""}, clear=True)
    def test_missing_api_key_configuration(self):
        with self.assertRaises(WeatherAPIError) as ctx:
            get_api_key()
        self.assertIn("missing api key", str(ctx.exception).lower())


if __name__ == "__main__":
    unittest.main()
