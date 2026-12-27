"""Real-Time Weather Application GUI built with Tkinter."""

import threading
import tkinter as tk
from typing import Any, Dict

from weather_api import WeatherAPIError, fetch_weather

# Color palette (modern slate dashboard)
BG_COLOR = "#0F172A"
CARD_COLOR = "#1E293B"
ACCENT_COLOR = "#38BDF8"
ACCENT_HOVER = "#0EA5E9"
TEXT_PRIMARY = "#F8FAFC"
TEXT_SECONDARY = "#94A3B8"
INPUT_BG = "#334155"
ERROR_COLOR = "#F87171"
BORDER_COLOR = "#334155"

CONDITION_ICONS = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⛈️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Smoke": "🌫️",
    "Haze": "🌫️",
    "Dust": "🌫️",
    "Fog": "🌫️",
    "Sand": "🌫️",
    "Ash": "🌫️",
    "Squall": "💨",
    "Tornado": "🌪️",
}


class WeatherApp:
    """Tkinter desktop application for viewing real-time city weather."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Real-Time Weather App")
        self.root.geometry("650x550")
        self.root.minsize(560, 480)
        self.root.configure(bg=BG_COLOR)

        self.city_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Enter a city name to get real-time weather.")
        self.is_loading = False

        self._build_ui()

    def _build_ui(self) -> None:
        """Construct the weather dashboard layout."""
        container = tk.Frame(self.root, bg=BG_COLOR, padx=24, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(container, bg=BG_COLOR)
        header.pack(fill=tk.X, pady=(0, 14))

        tk.Label(
            header,
            text="Weather Dashboard",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_COLOR,
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text="OpenWeatherMap • °C",
            font=("Segoe UI", 10),
            fg=TEXT_SECONDARY,
            bg=BG_COLOR,
        ).pack(side=tk.RIGHT, pady=(8, 0))

        # Search Bar
        search_frame = tk.Frame(container, bg=BG_COLOR)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        self.city_entry = tk.Entry(
            search_frame,
            textvariable=self.city_var,
            font=("Segoe UI", 12),
            bg=INPUT_BG,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT_COLOR,
        )
        self.city_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.city_entry.bind("<Return>", lambda _event: self.search_weather())
        self.city_entry.focus_set()

        self.search_button = tk.Button(
            search_frame,
            text="Search",
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT_COLOR,
            fg="#0F172A",
            activebackground=ACCENT_HOVER,
            activeforeground="#0F172A",
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=7,
            command=self.search_weather,
        )
        self.search_button.pack(side=tk.RIGHT)

        # Status / Loading / Error Label
        self.status_label = tk.Label(
            container,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            fg=TEXT_SECONDARY,
            bg=BG_COLOR,
            anchor="w",
        )
        self.status_label.pack(fill=tk.X, pady=(0, 14))

        # Hero Weather Card
        hero_card = tk.Frame(
            container,
            bg=CARD_COLOR,
            padx=24,
            pady=20,
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
        )
        hero_card.pack(fill=tk.X, pady=(0, 14))

        hero_left = tk.Frame(hero_card, bg=CARD_COLOR)
        hero_left.pack(side=tk.LEFT, fill=tk.Y)

        self.location_label = tk.Label(
            hero_left,
            text="—",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT_PRIMARY,
            bg=CARD_COLOR,
            anchor="w",
        )
        self.location_label.pack(anchor="w")

        self.condition_label = tk.Label(
            hero_left,
            text="Search for a city",
            font=("Segoe UI", 12),
            fg=ACCENT_COLOR,
            bg=CARD_COLOR,
            anchor="w",
        )
        self.condition_label.pack(anchor="w", pady=(6, 0))

        self.description_label = tk.Label(
            hero_left,
            text="Real-time conditions will appear here",
            font=("Segoe UI", 10),
            fg=TEXT_SECONDARY,
            bg=CARD_COLOR,
            anchor="w",
        )
        self.description_label.pack(anchor="w", pady=(2, 0))

        hero_right = tk.Frame(hero_card, bg=CARD_COLOR)
        hero_right.pack(side=tk.RIGHT)

        self.icon_label = tk.Label(
            hero_right,
            text="🌤️",
            font=("Segoe UI Emoji", 34),
            bg=CARD_COLOR,
            fg=TEXT_PRIMARY,
        )
        self.icon_label.pack(side=tk.LEFT, padx=(0, 12))

        self.temp_label = tk.Label(
            hero_right,
            text="--°C",
            font=("Segoe UI", 36, "bold"),
            fg=TEXT_PRIMARY,
            bg=CARD_COLOR,
        )
        self.temp_label.pack(side=tk.LEFT)

        # Metrics Grid (2 rows x 3 columns)
        metrics_frame = tk.Frame(container, bg=BG_COLOR)
        metrics_frame.pack(fill=tk.BOTH, expand=True)

        for col in range(3):
            metrics_frame.columnconfigure(col, weight=1, uniform="metrics")
        for row in range(2):
            metrics_frame.rowconfigure(row, weight=1, uniform="metrics")

        self.metric_labels: Dict[str, tk.Label] = {}
        cards = [
            ("feels_like", "FEELS LIKE", 0, 0),
            ("humidity", "HUMIDITY", 0, 1),
            ("wind_speed", "WIND SPEED", 0, 2),
            ("pressure", "PRESSURE", 1, 0),
            ("temp_range", "MIN / MAX", 1, 1),
            ("updated_at", "LAST UPDATED", 1, 2),
        ]

        for key, title, row, col in cards:
            pad_left = 0 if col == 0 else 6
            pad_right = 0 if col == 2 else 6
            pad_top = 0 if row == 0 else 6
            pad_bottom = 0 if row == 1 else 6

            card = tk.Frame(
                metrics_frame,
                bg=CARD_COLOR,
                padx=14,
                pady=14,
                highlightthickness=1,
                highlightbackground=BORDER_COLOR,
            )
            card.grid(
                row=row,
                column=col,
                sticky="nsew",
                padx=(pad_left, pad_right),
                pady=(pad_top, pad_bottom),
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 9, "bold"),
                fg=TEXT_SECONDARY,
                bg=CARD_COLOR,
                anchor="w",
            ).pack(anchor="w")

            value_label = tk.Label(
                card,
                text="—",
                font=("Segoe UI", 14, "bold"),
                fg=TEXT_PRIMARY,
                bg=CARD_COLOR,
                anchor="w",
            )
            value_label.pack(anchor="w", pady=(8, 0))
            self.metric_labels[key] = value_label

    def search_weather(self) -> None:
        """Validate input and start a background request for weather data."""
        if self.is_loading:
            return

        city = self.city_var.get().strip()
        if not city:
            self._show_error("Please enter a city name.")
            return

        self._set_loading(True, f"Fetching weather for '{city}'...")

        worker = threading.Thread(
            target=self._fetch_weather_worker,
            args=(city,),
            daemon=True,
        )
        worker.start()

    def _fetch_weather_worker(self, city: str) -> None:
        """Run API call in a background thread and schedule UI update on main thread."""
        try:
            data = fetch_weather(city)
        except WeatherAPIError as exc:
            self.root.after(0, self._handle_error, str(exc))
        except Exception as exc:
            self.root.after(0, self._handle_error, f"An unexpected error occurred: {exc}")
        else:
            self.root.after(0, self._handle_success, data)

    def _set_loading(self, loading: bool, message: str = "") -> None:
        """Toggle loading state and update button/status appearance."""
        self.is_loading = loading
        if loading:
            self.search_button.config(state=tk.DISABLED, text="Loading...")
            self.status_label.config(fg=ACCENT_COLOR)
            self.status_var.set(message)
        else:
            self.search_button.config(state=tk.NORMAL, text="Search")

    def _handle_success(self, data: Dict[str, Any]) -> None:
        """Update dashboard widgets with fresh weather data."""
        self._set_loading(False)
        self.status_label.config(fg=TEXT_SECONDARY)
        self.status_var.set(f"Showing current weather for {data['city']}, {data['country']}.")

        icon = CONDITION_ICONS.get(data["condition"], "🌤️")
        self.icon_label.config(text=icon)
        self.location_label.config(text=f"{data['city']}, {data['country']}")
        self.temp_label.config(text=f"{data['temperature']:.1f}°C")
        self.condition_label.config(text=data["condition"])
        self.description_label.config(text=data["description"])

        self.metric_labels["feels_like"].config(text=f"{data['feels_like']:.1f} °C")
        self.metric_labels["humidity"].config(text=f"{data['humidity']}%")
        self.metric_labels["wind_speed"].config(text=f"{data['wind_speed']:.1f} m/s")
        self.metric_labels["pressure"].config(text=f"{data['pressure']} hPa")
        self.metric_labels["temp_range"].config(
            text=f"{data['temp_min']:.1f}° / {data['temp_max']:.1f}°C"
        )
        self.metric_labels["updated_at"].config(text=data["updated_at"])

    def _handle_error(self, message: str) -> None:
        """Reset loading state and display a user-friendly error message."""
        self._set_loading(False)
        self._clear_weather_display()
        self._show_error(message)

    def _clear_weather_display(self) -> None:
        """Clear previous weather results so stale data is not left on screen."""
        self.icon_label.config(text="🌤️")
        self.location_label.config(text="—")
        self.temp_label.config(text="--°C")
        self.condition_label.config(text="No data available")
        self.description_label.config(text="Please try searching for another city")
        for label in self.metric_labels.values():
            label.config(text="—")

    def _show_error(self, message: str) -> None:
        """Display an error message in the status bar."""
        self.status_label.config(fg=ERROR_COLOR)
        self.status_var.set(message)


def main() -> None:
    """Launch the Real-Time Weather Application."""
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
