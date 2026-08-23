"""
relationship.py

Connects two nodes and stores layer values.
"""


class Relationship:

    def __init__(self, node_a, node_b):

        self.node_a = node_a
        self.node_b = node_b

        # Layer values
        self.layers = {}

    def connects(self, node):

        return node == self.node_a or node == self.node_b

    def other(self, node):

        if node == self.node_a:
            return self.node_b

        if node == self.node_b:
            return self.node_a

        return None

    # ---------- Layers ----------

    def set_layer(self, layer_name, value):

        self.layers[layer_name] = value

    def get_layer(self, layer_name):

        return self.layers.get(layer_name, 1.0)

    # ---------- Information ----------

    def info(self):

        return (
            f"Relationship: "
            f"{self.node_a.node_id} -> {self.node_b.node_id}"
        )
