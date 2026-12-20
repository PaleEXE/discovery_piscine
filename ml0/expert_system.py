import sys
from contextlib import suppress
from enum import Enum


class HeaterState(Enum):
    COOLING = -0.5
    NOTHING = 0.0
    HEATING = 0.5


class Simulation:
    def __init__(self, start_temp: float, temp_min: float, temp_max: float) -> None:
        self.temp_inside = start_temp
        self.temp_min = temp_min
        self.temp_max = temp_max
        self.temp_update(start_temp)

    def get_heater_state(self) -> HeaterState:
        if (
            self.temp_min < self.temp_inside - 0.25
            and self.temp_inside + 0.25 < self.temp_max
        ):
            return HeaterState.NOTHING

        if self.temp_inside - 0.25 <= self.temp_min:
            return HeaterState.HEATING

        return HeaterState.COOLING

    def temp_update(self, temp_outside):
        state = self.get_heater_state()
        if state == HeaterState.NOTHING:
            dif = temp_outside - self.temp_inside
            self.temp_inside += 0.25 * (0 if not dif else dif / abs(dif))
        else:
            self.temp_inside += state.value

        print(f"{temp_outside:5.2f} - {state.name.lower()} - {self.temp_inside:5.2f}")


def main() -> int:
    args = sys.argv[1:]

    if len(args) <= 1:
        return 1

    lines = iter(sys.stdin)
    first_line = next(lines, None)

    if first_line is None:
        return 0

    simulation = Simulation(
        float(first_line),
        float(args[0]),
        float(args[1]),
    )

    for line in lines:
        simulation.temp_update(float(line))

    return 0


with suppress(KeyboardInterrupt):
    main()
