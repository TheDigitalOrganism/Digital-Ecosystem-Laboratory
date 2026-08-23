"""
environment.py

The Environment contains all nodes, relationships and layers.
"""


class Environment:

    def __init__(self):

        self.nodes = []
        self.relationships = []
        self.layers = []

        self.time = 0

    # ---------- Nodes ----------

    def add_node(self, node):

        self.nodes.append(node)

    # ---------- Relationships ----------

    def add_relationship(self, relationship):

        self.relationships.append(relationship)

    def get_neighbors(self, node):

        neighbors = []

        for relationship in self.relationships:

            if relationship.connects(node):
                neighbors.append(relationship.other(node))

        return neighbors

    def get_relationship(self, node_a, node_b):

        for relationship in self.relationships:

            if relationship.connects(node_a) and relationship.connects(node_b):
                return relationship

        return None

    # ---------- Layers ----------

    def add_layer(self, layer):

        self.layers.append(layer)

    # ---------- Time ----------

    def step(self):

        self.time += 1

    # ---------- Information ----------

    def info(self):

        return (
            f"Time: {self.time} | "
            f"Nodes: {len(self.nodes)} | "
            f"Relationships: {len(self.relationships)} | "
            f"Layers: {len(self.layers)}"
        )
