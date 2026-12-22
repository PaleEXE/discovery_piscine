import argparse
import json
import random
import subprocess
from pathlib import Path

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table


class GeneticAlgorithm:
    FREQUENCY_COUNT = 4
    MIN_FREQ = 45.0
    MAX_FREQ = 50.0
    MUTATION_STRENGTH = 0.5

    def __init__(
        self,
        population_size=1000,
        mutation_rate=0.2,
        crossover_rate=0.8,
        binary="./cellular_windows.exe",
        checkpoint_file="checkpoint.json",
    ):
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.binary = binary
        self.checkpoint_file = Path(checkpoint_file)
        self.population: list[tuple[list[float], float]] = []
        self.iteration: int = 0
        self.best: tuple[list[float], float] = ([], float("-inf"))

    def save(self):
        self.checkpoint_file.write_text(
            json.dumps(
                {
                    "iteration": self.iteration,
                    "population": [
                        {"frequencies": individual, "fitness": fitness}
                        for individual, fitness in self.population
                    ],
                    "best": {"frequencies": self.best[0], "fitness": self.best[1]},
                },
                indent=4,
            )
        )

    def load(self):
        data = json.loads(self.checkpoint_file.read_text())
        self.population = [
            (item["frequencies"], item["fitness"]) for item in data["population"]
        ]
        self.iteration = data["iteration"]
        self.best = (data["best"]["frequencies"], data["best"]["fitness"])

    def render_dashboard(self, generation_best):
        table = Table(title="Genetic Algorithm", expand=True)

        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="bold green")

        table.add_row("Generation", str(self.iteration))
        table.add_row("Population", str(len(self.population)))
        table.add_row("Generation Best", f"{generation_best[1]:.6f}")
        table.add_row("Global Best", f"{self.best[1]:.6f}")
        table.add_row("Best Frequencies", str([round(x, 5) for x in self.best[0]]))

        return Panel(table, title="[bold magenta]Cellular Optimization[/bold magenta]")

    def generate_individual(self):
        return [
            random.uniform(self.MIN_FREQ, self.MAX_FREQ)
            for _ in range(self.FREQUENCY_COUNT)
        ]

    def generate_population(self):
        return [self.generate_individual() for _ in range(self.population_size)]

    def evaluate(self, frequencies):
        return sum(
            float(line.split(":")[1].strip())
            for line in subprocess.run(
                [self.binary, *map(str, frequencies)],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.splitlines()[1:-1]
        )

    def select_parents(self):
        top_half = self.population[: max(2, len(self.population) // 2)]
        return random.sample(top_half, 2)

    def crossover(self, parent1, parent2):
        if random.random() < self.crossover_rate:
            alpha = random.random()
            return [
                alpha * parent1[i] + (1 - alpha) * parent2[i]
                for i in range(self.FREQUENCY_COUNT)
            ]
        return parent1[:]

    def mutate(self, individual):
        mutated = individual[:]
        for i in range(self.FREQUENCY_COUNT):
            if random.random() < self.mutation_rate:
                mutated[i] += random.uniform(
                    -self.MUTATION_STRENGTH, self.MUTATION_STRENGTH
                )
                mutated[i] = max(self.MIN_FREQ, min(self.MAX_FREQ, mutated[i]))
        return mutated

    def initialize(self, use_checkpoint=False):
        if use_checkpoint and self.checkpoint_file.exists():
            self.load()
        else:
            self.population = [
                (individual, self.evaluate(individual))
                for individual in self.generate_population()
            ]
            self.iteration = 0
            self.best = max(self.population, key=lambda x: x[1])

    def fit(self):
        console = Console()

        self.population = [
            (individual, fitness if fitness is not None else self.evaluate(individual))
            for individual, fitness in self.population
        ]

        self.best = max(
            self.best, max(self.population, key=lambda x: x[1]), key=lambda x: x[1]
        )

        try:
            with Live(
                self.render_dashboard(self.best),
                console=console,
                refresh_per_second=4,
            ) as live:
                while True:
                    self.population.sort(key=lambda x: x[1], reverse=True)

                    generation_best = self.population[0]

                    if generation_best[1] > self.best[1]:
                        self.best = generation_best

                    next_population = self.population[:1]

                    while len(next_population) < self.population_size:
                        p1, p2 = self.select_parents()

                        child = self.crossover(p1[0], p2[0])
                        child = self.mutate(child)

                        next_population.append((child, self.evaluate(child)))

                    self.population = next_population
                    self.iteration += 1

                    live.update(self.render_dashboard(generation_best))

        except KeyboardInterrupt:
            console.print(
                "\n[yellow]Training interrupted. Saving checkpoint...[/yellow]"
            )
            self.save()

            console.print(f"[bold green]Best Fitness:[/bold green] {self.best[1]:.6f}")
            console.print(f"[bold cyan]Best Frequencies:[/bold cyan] {self.best[0]}")

        return self.population


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--population-size", type=int, default=1000)
    parser.add_argument("--mutation-rate", type=float, default=0.2)
    parser.add_argument("--crossover-rate", type=float, default=0.8)
    parser.add_argument("--binary", type=str, default="./cellular_windows.exe")
    parser.add_argument("--checkpoint", action="store_true")
    args = parser.parse_args()

    ga = GeneticAlgorithm(
        population_size=args.population_size,
        mutation_rate=args.mutation_rate,
        crossover_rate=args.crossover_rate,
        binary=args.binary,
    )
    ga.initialize(use_checkpoint=args.checkpoint)
    ga.fit()


# python genetic_algorithms.py --population-size 1000 --mutation-rate 0.2 --crossover-rate 0.8 --binary ./cellular_windows.exe
if __name__ == "__main__":
    main()
