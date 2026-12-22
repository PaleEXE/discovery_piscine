import re
from contextlib import suppress
from typing import NamedTuple, Optional

import openmeteo_requests
import requests


WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

WMO_CODES = {
    0: "clear sky",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "foggy",
    48: "icy fog",
    51: "light drizzle",
    53: "moderate drizzle",
    55: "dense drizzle",
    56: "light freezing drizzle",
    57: "dense freezing drizzle",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    66: "light freezing rain",
    67: "heavy freezing rain",
    71: "slight snow",
    73: "moderate snow",
    75: "heavy snow",
    77: "snow grains",
    80: "slight rain showers",
    81: "moderate rain showers",
    82: "violent rain showers",
    85: "slight snow showers",
    86: "heavy snow showers",
    95: "thunderstorm",
    96: "thunderstorm with hail",
    99: "heavy thunderstorm with hail",
}

COMPASS = [
    "north",
    "northeast",
    "east",
    "southeast",
    "south",
    "southwest",
    "west",
    "northwest",
]

DIRECTION_OFFSETS = {
    "north": (0.5, 0.0),
    "northern": (0.5, 0.0),
    "south": (-0.5, 0.0),
    "southern": (-0.5, 0.0),
    "east": (0.0, 0.5),
    "eastern": (0.0, 0.5),
    "west": (0.0, -0.5),
    "western": (0.0, -0.5),
    "northeast": (0.35, 0.35),
    "northeastern": (0.35, 0.35),
    "northwest": (0.35, -0.35),
    "northwestern": (0.35, -0.35),
    "southeast": (-0.35, 0.35),
    "southeastern": (-0.35, 0.35),
    "southwest": (-0.35, -0.35),
    "southwestern": (-0.35, -0.35),
    "central": (0.0, 0.0),
}

INTENT_KEYWORDS = {
    "full": {"weather", "forecast", "conditions", "outside", "climate"},
    "temperature": {
        "temperature",
        "temp",
        "hot",
        "cold",
        "warm",
        "cool",
        "freezing",
        "chilly",
        "degrees",
        "heat",
        "feels",
        "warmer",
        "colder",
        "hotter",
        "cooler",
    },
    "humidity": {"humidity", "humid", "muggy", "dry", "damp"},
    "cloud": {"cloud", "clouds", "cloudy", "sky", "sunny", "clear", "overcast"},
    "wind": {"wind", "windy", "breeze", "breezy", "gust", "gusty", "windier"},
    "rain": {
        "rain",
        "raining",
        "rainy",
        "umbrella",
        "wet",
        "precipitation",
        "shower",
        "showers",
        "snow",
        "snowing",
        "snowy",
        "storm",
        "thunderstorm",
    },
    "advice": {"wear", "jacket", "coat", "clothes", "dress", "sweater", "hoodie"},
    "daylight": {"daytime", "nighttime", "dark", "daylight", "sunset", "sunrise"},
}

WEATHER_KEYWORDS = {word for words in INTENT_KEYWORDS.values() for word in words}

COMPARE_KEYWORDS = {
    "compare",
    "versus",
    "vs",
    "than",
    "warmer",
    "colder",
    "hotter",
    "cooler",
    "windier",
}

FOLLOWUP_WORDS = {"there", "it", "here"}

STOP_WORDS = {
    "a",
    "about",
    "an",
    "and",
    "are",
    "around",
    "at",
    "be",
    "bring",
    "can",
    "compare",
    "current",
    "currently",
    "do",
    "does",
    "for",
    "from",
    "give",
    "going",
    "have",
    "here",
    "how",
    "i",
    "in",
    "is",
    "it",
    "like",
    "me",
    "more",
    "near",
    "need",
    "now",
    "of",
    "on",
    "or",
    "please",
    "right",
    "should",
    "show",
    "tell",
    "than",
    "the",
    "there",
    "to",
    "today",
    "tomorrow",
    "versus",
    "vs",
    "what",
    "whats",
    "will",
    "with",
    "you",
}

TRAILING_WORDS = {
    "today",
    "now",
    "currently",
    "please",
    "tomorrow",
    "right",
    "outside",
    "weather",
    "forecast",
    "like",
    "too",
    "also",
    "there",
}


class Location(NamedTuple):
    name: str
    latitude: float
    longitude: float


class WeatherData(NamedTuple):
    temperature: int
    apparent_temperature: int
    humidity: int
    cloud: int
    wind: int
    wind_direction: str
    precipitation: float
    snowfall: float
    condition: str
    is_day: bool


def degrees_to_compass(degrees: float) -> str:
    index = round(degrees / 45) % 8
    return COMPASS[index]


def describe_clouds(cloud: int) -> str:
    if cloud == 0:
        return "there are no clouds in the sky"
    if cloud < 30:
        return "there are a few clouds in the sky"
    if cloud < 70:
        return "there are some clouds in the sky"
    return "there are a lot of clouds in the sky"


def describe_advice(weather: WeatherData) -> str:
    tips = []
    if weather.apparent_temperature <= 5:
        tips.append("wear a heavy coat")
    elif weather.apparent_temperature <= 14:
        tips.append("wear a jacket")
    elif weather.apparent_temperature <= 22:
        tips.append("a light layer is enough")
    else:
        tips.append("wear light breathable clothes")

    if weather.precipitation > 0:
        tips.append("bring an umbrella")
    if weather.wind >= 30:
        tips.append("expect strong winds")

    return ", and ".join(tips)


def clean_place(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s\-,']", " ", raw).strip()
    words = cleaned.split()
    while words and words[-1].lower() in (TRAILING_WORDS | WEATHER_KEYWORDS):
        words.pop()
    while words and words[0].lower() in {"the", "a", "an", "my", "to"}:
        words.pop(0)
    return " ".join(words).strip(" ,")


def detect_intents(question: str) -> set[str]:
    words = set(re.findall(r"[a-z]+", question.lower()))
    return {
        intent
        for intent, keywords in INTENT_KEYWORDS.items()
        if words & keywords
    }


def is_comparison(question: str) -> bool:
    words = set(re.findall(r"[a-z]+", question.lower()))
    return bool(words & COMPARE_KEYWORDS)


def extract_comparison_places(question: str) -> Optional[tuple[str, str]]:
    patterns = [
        r"\b(?:between|in|for|of)\s+([a-zA-Z][a-zA-Z\s\-',]*?)\s+(?:and|vs\.?|versus)\s+([a-zA-Z][a-zA-Z\s\-',]*)",
        r"\b(?:in|is)\s+([a-zA-Z][a-zA-Z\s\-',]*?)\s+(?:warmer|colder|hotter|cooler|windier|more\s+humid)\s+than\s+(?:in\s+)?([a-zA-Z][a-zA-Z\s\-',]*)",
        r"([a-zA-Z][a-zA-Z\s\-']*?)\s+(?:vs\.?|versus)\s+([a-zA-Z][a-zA-Z\s\-']*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, question, re.IGNORECASE)
        if match:
            first = clean_place(match.group(1))
            second = clean_place(match.group(2))
            if first and second:
                return first, second
    return None


def extract_location(question: str) -> Optional[str]:
    possessive = re.search(
        r"([a-zA-Z][a-zA-Z\s\-']*)'s\s+(?:weather|temp|temperature|humidity|wind|sky|forecast)",
        question,
        re.IGNORECASE,
    )
    if possessive:
        place = clean_place(possessive.group(1))
        if place:
            return place

    dir_match = re.search(
        r"\b((?:north|south|east|west|northeast|northwest|southeast|southwest|northern|southern|eastern|western|central)\s+of\s+[a-zA-Z][a-zA-Z\s\-',]*)",
        question,
        re.IGNORECASE,
    )
    if dir_match:
        place = clean_place(dir_match.group(1))
        if place:
            return place

    prep_matches = re.findall(
        r"\b(?:in|at|for|of|around|near)\s+([a-zA-Z][a-zA-Z\s\-',]*)",
        question,
        re.IGNORECASE,
    )
    for raw in reversed(prep_matches):
        place = clean_place(raw)
        if place and place.lower() not in STOP_WORDS and place.lower() not in WEATHER_KEYWORDS:
            return place

    words = re.findall(r"[a-zA-Z\-',]+", question)
    remaining = [
        word
        for word in words
        if word.strip(",").lower() not in WEATHER_KEYWORDS
        and word.strip(",").lower() not in STOP_WORDS
    ]
    if remaining:
        return " ".join(remaining).strip(" ,")

    return None


class WeatherBot:
    def __init__(self) -> None:
        self.client = openmeteo_requests.Client()
        self.last_location: Optional[Location] = None

    def geocode(self, query: str) -> Optional[Location]:
        parts = [part.strip() for part in query.split(",") if part.strip()]
        city_query = parts[0]
        country_hint = parts[1].lower() if len(parts) > 1 else None

        response = requests.get(
            GEOCODING_URL,
            params={"name": city_query, "count": 5, "language": "en", "format": "json"},
            timeout=10,
        )
        response.raise_for_status()
        results = response.json().get("results")

        if not results:
            return None

        chosen = results[0]
        if country_hint:
            for item in results:
                country = str(item.get("country", "")).lower()
                admin = str(item.get("admin1", "")).lower()
                code = str(item.get("country_code", "")).lower()
                if country_hint in {country, admin, code}:
                    chosen = item
                    break

        return Location(
            name=chosen["name"],
            latitude=chosen["latitude"],
            longitude=chosen["longitude"],
        )

    def resolve_location(self, query: str) -> Optional[Location]:
        dir_of = re.match(
            r"^(north|south|east|west|northeast|northwest|southeast|southwest|northern|southern|eastern|western|central)\s+of\s+(.+)$",
            query,
            re.IGNORECASE,
        )
        if dir_of:
            direction = dir_of.group(1).lower()
            base = self.geocode(dir_of.group(2).strip())
            if base is None:
                return None
            dlat, dlon = DIRECTION_OFFSETS[direction]
            lat = max(-90.0, min(90.0, base.latitude + dlat))
            lon = max(-180.0, min(180.0, base.longitude + dlon))
            return Location(name=f"{direction} of {base.name}", latitude=lat, longitude=lon)

        direct = self.geocode(query)
        if direct is not None:
            return direct

        dir_prefix = re.match(
            r"^(northern|southern|eastern|western|north|south|east|west|northeast|northwest|southeast|southwest|central)\s+(.+)$",
            query,
            re.IGNORECASE,
        )
        if dir_prefix:
            direction = dir_prefix.group(1).lower()
            base = self.geocode(dir_prefix.group(2).strip())
            if base is None:
                return None
            dlat, dlon = DIRECTION_OFFSETS[direction]
            lat = max(-90.0, min(90.0, base.latitude + dlat))
            lon = max(-180.0, min(180.0, base.longitude + dlon))
            return Location(name=f"{direction} {base.name}", latitude=lat, longitude=lon)

        return None

    def get_weather(self, location: Location) -> WeatherData:
        responses = self.client.weather_api(
            WEATHER_URL,
            params={
                "latitude": location.latitude,
                "longitude": location.longitude,
                "current": [
                    "temperature_2m",
                    "apparent_temperature",
                    "relative_humidity_2m",
                    "cloud_cover",
                    "wind_speed_10m",
                    "wind_direction_10m",
                    "precipitation",
                    "snowfall",
                    "weather_code",
                    "is_day",
                ],
            },
        )
        current = responses[0].Current()
        code = int(current.Variables(8).Value())

        return WeatherData(
            temperature=round(current.Variables(0).Value()),
            apparent_temperature=round(current.Variables(1).Value()),
            humidity=round(current.Variables(2).Value()),
            cloud=round(current.Variables(3).Value()),
            wind=round(current.Variables(4).Value()),
            wind_direction=degrees_to_compass(current.Variables(5).Value()),
            precipitation=round(float(current.Variables(6).Value()), 1),
            snowfall=round(float(current.Variables(7).Value()), 1),
            condition=WMO_CODES.get(code, "unknown conditions"),
            is_day=bool(current.Variables(9).Value()),
        )

    def format_comparison(self, first_query: str, second_query: str) -> str:
        first_loc = self.resolve_location(first_query)
        if first_loc is None:
            return f"Error: Location '{first_query}' not found."

        second_loc = self.resolve_location(second_query)
        if second_loc is None:
            return f"Error: Location '{second_query}' not found."

        first_w = self.get_weather(first_loc)
        second_w = self.get_weather(second_loc)
        self.last_location = first_loc

        diff = first_w.temperature - second_w.temperature
        if diff > 0:
            summary = f"{first_loc.name} is warmer than {second_loc.name} by {diff} degrees (C)"
        elif diff < 0:
            summary = f"{second_loc.name} is warmer than {first_loc.name} by {abs(diff)} degrees (C)"
        else:
            summary = f"{first_loc.name} and {second_loc.name} have the same temperature"

        return (
            f"{summary}. {first_loc.name}: {first_w.temperature}C, {first_w.condition}, "
            f"humidity {first_w.humidity}%, wind {first_w.wind}km/h from the {first_w.wind_direction}. "
            f"{second_loc.name}: {second_w.temperature}C, {second_w.condition}, "
            f"humidity {second_w.humidity}%, wind {second_w.wind}km/h from the {second_w.wind_direction}."
        )

    def format_response(self, location: Location, weather: WeatherData, intents: set[str]) -> str:
        if "full" in intents or len(intents) > 2:
            return (
                f"The current weather in {location.name} is {weather.condition} with a temperature of "
                f"{weather.temperature} degrees (C) (feels like {weather.apparent_temperature}C), "
                f"a humidity of {weather.humidity}%, {describe_clouds(weather.cloud)} "
                f"and a wind of {weather.wind}km/h from the {weather.wind_direction}."
            )

        parts = []
        if "temperature" in intents:
            parts.append(
                f"the temperature is {weather.temperature} degrees (C) "
                f"(feels like {weather.apparent_temperature}C)"
            )
        if "humidity" in intents:
            parts.append(f"the humidity is {weather.humidity}%")
        if "cloud" in intents:
            parts.append(f"{describe_clouds(weather.cloud)} ({weather.cloud}% cloud cover, {weather.condition})")
        if "wind" in intents:
            parts.append(f"the wind is {weather.wind}km/h coming from the {weather.wind_direction}")
        if "rain" in intents:
            if weather.snowfall > 0:
                parts.append(f"it is snowing ({weather.snowfall}cm) with {weather.condition}")
            elif weather.precipitation > 0:
                parts.append(f"it is raining ({weather.precipitation}mm) with {weather.condition}")
            else:
                parts.append(f"there is no rain right now ({weather.condition})")
        if "daylight" in intents:
            period = "daytime" if weather.is_day else "nighttime"
            parts.append(f"it is currently {period}")
        if "advice" in intents:
            parts.append(f"you should {describe_advice(weather)}")

        joined = ", and ".join(parts)
        return f"In {location.name}, {joined}."

    def answer(self, question: str) -> str:
        intents = detect_intents(question)
        if not intents:
            return "Sorry, I can only answer weather-related questions."

        try:
            if is_comparison(question):
                pair = extract_comparison_places(question)
                if pair is not None:
                    return self.format_comparison(pair[0], pair[1])

            place = extract_location(question)
            if not place:
                words = set(re.findall(r"[a-z]+", question.lower()))
                if self.last_location is not None and (words & FOLLOWUP_WORDS or len(words) <= 6):
                    location = self.last_location
                else:
                    return "Error: Could not identify a location in your question."
            else:
                location = self.resolve_location(place)
                if location is None:
                    return f"Error: Location '{place}' not found."

            self.last_location = location
            weather = self.get_weather(location)
            return self.format_response(location, weather, intents)
        except Exception as err:
            return f"Error retrieving weather data: {err}"


def main() -> int:
    bot = WeatherBot()

    while True:
        question = input("Ask?: ").strip()
        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            return 0
        print(bot.answer(question))


with suppress(KeyboardInterrupt, EOFError):
    main()
