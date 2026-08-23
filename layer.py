"""
layer.py

Base class for every information layer
in the Digital Ecosystem Information Model (DEIM).
"""


class Layer:

    def __init__(self, name, target):

        self.name = name
        self.target = target

        # Stores the layer data
        self.data = {}

    def set(self, key, value):

        self.data[key] = value

    def get(self, key):

        return self.data.get(key)

    def info(self):

        return (
            f"Layer: {self.name} "
            f"(Target: {self.target})"
        )
