"""
trust_layer.py

Trust layer for the Digital Ecosystem Information Model.
"""

from layer import Layer


class TrustLayer(Layer):

    def __init__(self):

        super().__init__("Trust", "Relationship")

    def set_trust(self, from_node, to_node, value):

        self.set((from_node, to_node), value)

    def get_trust(self, from_node, to_node):

        return self.get((from_node, to_node))
