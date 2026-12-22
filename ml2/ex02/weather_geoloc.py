from contextlib import suppress
from typing import NamedTuple, Optional

import openmeteo_requests
import requests


WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


class Location(NamedTuple):
    name: str
    latitude: float
    longitude: float


class WeatherData(NamedTuple):
    temperature: int
    humidity: int
    cloud: int
    wind: int


def find_location(query: str) -> Optional[Location]:
    response = requests.get(
        GEOCODING_URL,
        params={"name": query, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("results")

    if not results:
        return None

    first = results[0]
    return Location(
        name=first["name"],
        latitude=first["latitude"],
        longitude=first["longitude"],
    )


def get_weather(latitude: float, longitude: float) -> WeatherData:
    client = openmeteo_requests.Client()
    responses = client.weather_api(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "cloud_cover",
                "wind_speed_10m",
            ],
        },
    )
    current = responses[0].Current()

    return WeatherData(
        temperature=round(current.Variables(0).Value()),
        humidity=round(current.Variables(1).Value()),
        cloud=round(current.Variables(2).Value()),
        wind=round(current.Variables(3).Value()),
    )


def main() -> int:
    query = input("Location?: ").strip()
    if not query:
        print("Error: Location cannot be empty.")
        return 1

    try:
        location = find_location(query)
        if location is None:
            print(f"Error: Location '{query}' not found.")
            return 1

        weather = get_weather(location.latitude, location.longitude)
    except Exception as err:
        print(f"Error retrieving weather data: {err}")
        return 1

    print(f"The current weather in {location.name} is:")
    print(f"- temperature(C): {weather.temperature}")
    print(f"- humidity: {weather.humidity}%")
    print(f"- cloud: {weather.cloud}%")
    print(f"- wind: {weather.wind}km/h")

    return 0


with suppress(KeyboardInterrupt, EOFError):
    main()
