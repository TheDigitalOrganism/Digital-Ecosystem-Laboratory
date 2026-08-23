"""
node.py

Represents one place in the Digital Ecosystem.
"""


class Node:

    _next_id = 1

    def __init__(self):

        self.node_id = Node._next_id
        Node._next_id += 1

        # Organisms currently at this node
        self.occupants = []

        # Resources available at this node
        self.resources = {}

        # Observable properties of this place
        self.properties = {}

        # Ability to emit and absorb
        self.emission_capacity = 1.0
        self.absorption_capacity = 1.0

    # ---------- Occupants ----------

    def add_occupant(self, organism):

        self.occupants.append(organism)

    def remove_occupant(self, organism):

        if organism in self.occupants:
            self.occupants.remove(organism)

    # ---------- Resources ----------

    def set_resource(self, name, value):

        self.resources[name] = value

    def get_resource(self, name):

        return self.resources.get(name, 0.0)

    # ---------- Properties ----------

    def set_property(self, name, value):

        self.properties[name] = value

    def get_property(self, name):

        return self.properties.get(name, 0.0)

    # ---------- Information ----------

    def info(self):

        return (
            f"Node {self.node_id} | "
            f"Occupants: {len(self.occupants)}"
        )
