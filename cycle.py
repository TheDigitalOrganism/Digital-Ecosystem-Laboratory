"""
cycle.py

Represents one repeating sequence of states.
"""


class Cycle:

    def __init__(self, name, states, period=1):

        self.name = name
        self.states = states

        self.current_index = 0

        # Number of Global Time ticks between state changes
        self.period = period

    @property
    def current_state(self):

        return self.states[self.current_index]

    def should_advance(self, tick):

        return tick % self.period == 0

    def advance(self):

        self.current_index += 1

        if self.current_index >= len(self.states):
            self.current_index = 0

    def apply(self, environment):

        self.current_state.apply(environment)

    def info(self):

        return (
            f"{self.name}: "
            f"{self.current_state.name}"
        )
