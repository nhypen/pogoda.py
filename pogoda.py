import requests
import csv
import os
from datetime import datetime, timedelta

# współrzędne Londyn (przykład, można zmienić)
LATITUDE = 51.5072
LONGITUDE = -0.1276
CSV_FILE = "pogoda.csv"


def get_weather_from_api(date):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&daily=rain_sum&timezone=Europe%2FLondon&start_date={date}&end_date={date}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        try:
            rain = data["daily"]["rain_sum"][0]
            return rain
        except (KeyError, IndexError):
            return None
    return None


def check_weather(date):
    # Sprawdź czy plik istnieje i czy data jest już zapisana
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if row[0] == date:
                    return row[1]

    # Pobierz z API
    rain = get_weather_from_api(date)
    if rain is None or rain < 0:
        result = "Nie wiem"
    elif rain == 0.0:
        result = "Nie będzie padać"
    else:
        result = "Będzie padać"

    # Zapisz do pliku
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([date, result])

    return result


# Główna logika
date_input = input("Podaj datę (YYYY-MM-DD) lub ENTER dla jutra: ").strip()
if date_input == "":
    date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
else:
    date = date_input

print(f"{date} → {check_weather(date)}")
