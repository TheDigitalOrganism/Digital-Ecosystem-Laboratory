"""
need.py

Represents one need of an organism.
"""


class Need:

    def __init__(self, name, current_level=0.0, optimal_level=1.0):

        self.name = name

        # Current level of the need
        self.current_level = current_level

        # Optimal level for the organism at the current time
        self.optimal_level = optimal_level

    def intensity(self):

        return self.optimal_level - self.current_level

    def satisfy(self, amount):

        self.current_level += amount

        if self.current_level > self.optimal_level:
            self.current_level = self.optimal_level

    def info(self):

        return (
            f"{self.name}: "
            f"{self.current_level:.2f}/{self.optimal_level:.2f}"
        )
