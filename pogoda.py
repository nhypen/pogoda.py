# pogoda.py
# --------------------------------------------
# Klasa WeatherForecast:
# - czyta i zapisuje dane do pliku JSON
# - odpytuje API Open-Meteo dla podanej daty
# - implementuje __getitem__, __setitem__, __iter__, items
# --------------------------------------------
from __future__ import annotations
import json
import os
from datetime import datetime, timedelta
import requests

# współrzędne (zmień, jeśli chcesz innej lokalizacji)
LATITUDE = 51.5072     # Londyn - przykład
LONGITUDE = -0.1276
TIMEZONE = "Europe/London"

CACHE_FILE = "weather.json"   # plik z zapisem prognoz


class WeatherForecast:
    def __init__(self, filename: str = CACHE_FILE):
        self.filename = filename
        self._data: dict[str, str] = {}
        self._load()

    # ---- plik ----
    def _load(self) -> None:
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except json.JSONDecodeError:
                self._data = {}
        else:
            self._data = {}

    def _save(self) -> None:
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    # ---- API ----
    def _fetch_from_api(self, day: str) -> float | None:
        """
        Zwraca sumę opadów (mm) dla podanej daty albo None, gdy brak danych.
        """
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={LATITUDE}"
            f"&longitude={LONGITUDE}"
            f"&daily=rain_sum"
            f"&timezone={requests.utils.quote(TIMEZONE)}"
            f"&start_date={day}&end_date={day}"
        )
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return None
        try:
            data = resp.json()
            return data["daily"]["rain_sum"][0]
        except (KeyError, IndexError, TypeError):
            return None

    # ---- wymagane metody ----
    def __setitem__(self, date: str, result: str) -> None:
        """
        Zapisz wynik dla daty, np.:
        weather_forecast['2025-08-20'] = 'Będzie padać'
        """
        self._data[date] = result
        self._save()

    def __getitem__(self, date: str) -> str:
        """
        Zwraca odpowiedź o pogodzie dla daty.
        Jeśli nie ma w pliku -> pobiera z API, zapisuje i zwraca.
        """
        if date in self._data:
            return self._data[date]

        rain = self._fetch_from_api(date)
        if rain is None or rain < 0:
            result = "Nie wiem"
        elif rain == 0.0:
            result = "Nie będzie padać"
        else:
            result = "Będzie padać"

        # użyj __setitem__ do zapisu
        self[date] = result
        return result

    def __iter__(self):
        """
        Iterator zwracający WSZYSTKIE daty, dla których znana jest pogoda.
        """
        return iter(self._data.keys())

    def items(self):
        """
        Generator (data, pogoda) dla już zapisanych rezultatów
        w momencie wywołania.
        """
        for d, w in self._data.items():
            yield d, w

    # ---- małe ułatwienie ----
    @staticmethod
    def tomorrow() -> str:
        return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")


# ===== PRZYKŁADOWE UŻYCIE (zgodne z poleceniem) =====
if __name__ == "__main__":
    weather_forecast = WeatherForecast()

    # 1) weather_forecast[date] → odpowiedź dla danej daty
    user_input = input("Podaj datę (YYYY-MM-DD) lub ENTER dla jutra: ").strip()
    day = user_input or WeatherForecast.tomorrow()
    print(f"{day} -> {weather_forecast[day]}")

    # 2) weather_forecast.items() → generator (data, pogoda) już zapisanych wyników
    print("\nZapisane prognozy:")
    for d, w in weather_forecast.items():
        print(f"{d}: {w}")

    # 3) weather_forecast jest iteratorem po wszystkich znanych datach
    print("\nWszystkie znane daty:")
    for d in weather_forecast:
        print(d)
