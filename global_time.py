"""
global_time.py

Represents the shared temporal state of the ecosystem.
"""


class GlobalTime:

    def __init__(self):

        self.current_tick = 0
        self.cycles = []

    def add_cycle(self, cycle):

        self.cycles.append(cycle)

    def advance(self, environment):

        self.current_tick += 1

        for cycle in self.cycles:

            if cycle.should_advance(self.current_tick):
                cycle.advance()

            cycle.apply(environment)

    def info(self):

        return f"Global Time: {self.current_tick}"
