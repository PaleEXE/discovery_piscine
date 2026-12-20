import math
import random
import sys
from contextlib import suppress
from enum import Enum
from time import sleep
from typing import NamedTuple


class SeasonData(NamedTuple):
    id: int
    average_temp: float
    variance: float


class Season(Enum):
    WINTER = SeasonData(0, 5.0, 3.2)
    SPRING = SeasonData(1, 18.0, 4.5)
    SUMMER = SeasonData(2, 30.0, 2.8)
    AUTUMN = SeasonData(3, 20.0, 3.7)

    @staticmethod
    def get_season(name: str) -> "Season":
        return Season[name.upper()]


def main() -> int:
    args = sys.argv[1:]

    if len(args) == 0:
        return 1

    season = Season.get_season(args[0])
    half_hour = 0
    day_noise = random.randint(-3, 3)

    while True:
        if half_hour == 0:
            day_noise = min(3, max(-3, day_noise + random.randint(-1, 1)))

        time_factor = math.sin(2 * math.pi * (half_hour - 18) / 48)

        temp = round(
            season.value.average_temp + day_noise + season.value.variance * time_factor,
            2,
        )

        print(temp, flush=True)
        half_hour = (half_hour + 1) % 48
        sleep(0.05)

    return 0


with suppress(KeyboardInterrupt):
    main()
