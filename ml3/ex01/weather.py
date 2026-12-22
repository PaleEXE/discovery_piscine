import math
from contextlib import suppress
from typing import NamedTuple

import openmeteo_requests


WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherData(NamedTuple):
    temperature: int
    humidity: int
    cloud: int
    wind: int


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


def parse_coordinate(prompt: str, min_val: float, max_val: float) -> float:
    value = float(input(prompt).strip())
    if not math.isfinite(value) or not (min_val <= value <= max_val):
        raise ValueError(f"Coordinate must be between {min_val} and {max_val}.")
    return value


def main() -> int:
    try:
        latitude = parse_coordinate("Latitude?: ", -90.0, 90.0)
        longitude = parse_coordinate("Longitude?: ", -180.0, 180.0)
    except ValueError as err:
        print(f"Error: {err}")
        return 1

    try:
        weather = get_weather(latitude, longitude)
    except Exception as err:
        print(f"Error retrieving weather data: {err}")
        return 1

    print("The current weather for this location is:")
    print(f"- temperature(C): {weather.temperature}")
    print(f"- humidity: {weather.humidity}%")
    print(f"- cloud: {weather.cloud}%")
    print(f"- wind: {weather.wind}km/h")

    return 0


with suppress(KeyboardInterrupt, EOFError):
    main()
