"""
engine_time.py

Drives the simulation.
"""


class EngineTime:

    def __init__(self):

        self.tick = 0

    def step(self):

        self.tick += 1

    def info(self):

        return f"Engine Tick: {self.tick}"
