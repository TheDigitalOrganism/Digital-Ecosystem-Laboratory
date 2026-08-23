"""
state.py

Represents one state of a cycle.
"""


class State:

    def __init__(self, name):

        self.name = name

        # Transformations applied by this state
        self.transformations = {}

    # ---------------------------------------------------------

    def add_transformation(self, property_name, function):

        self.transformations[property_name] = function

    # ---------------------------------------------------------

    def apply(self, environment):

        for node in environment.nodes:

            for property_name, function in self.transformations.items():

                current_value = node.get_resource(property_name)

                new_value = function(current_value)

                node.set_resource(property_name, new_value)

    # ---------------------------------------------------------

    def info(self):

        return self.name
