"""
opportunity.py

Represents one opportunity as evaluated by an organism.
"""


class Opportunity:

    def __init__(self, node):

        # The place being evaluated
        self.node = node

        # Evaluation values
        self.score = 0.0

    def set_score(self, score):

        self.score = score

    def info(self):

        return (
            f"Opportunity -> "
            f"Node {self.node.node_id} | "
            f"Score: {self.score:.2f}"
        )
