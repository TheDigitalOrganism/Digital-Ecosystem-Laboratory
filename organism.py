"""
organism.py

Represents an organism living in the Digital Ecosystem.
"""

from opportunity import Opportunity


class Organism:

    def __init__(self, location):

        # Current location
        self.location = location

        # Needs
        self.needs = []

        # Register organism at its location
        location.add_occupant(self)

    # ---------- Needs ----------

    def add_need(self, need):

        self.needs.append(need)

    def strongest_need(self):

        if not self.needs:
            return None

        return max(self.needs, key=lambda need: need.intensity())

    # ---------- Perception ----------

    def perceive(self, world):

        return world.get_neighbors(self.location)

    # ---------- Evaluation ----------

    def evaluate(self, world):

        opportunities = []

        strongest = self.strongest_need()

        if strongest is None:
            return opportunities

        for node in self.perceive(world):

            opportunity = Opportunity(node)

            food = node.get_resource("food")
            reach_cost = node.get_property("reach_cost")

            relationship = world.get_relationship(self.location, node)
            trust = relationship.get_layer("Trust")

            score = (food * strongest.intensity() - reach_cost) * trust

            opportunity.set_score(score)

            opportunities.append(opportunity)

        return opportunities

    # ---------- Ranking ----------

    def rank_opportunities(self, world):

        opportunities = self.evaluate(world)

        opportunities.sort(
            key=lambda opportunity: opportunity.score,
            reverse=True
        )

        return opportunities

    # ---------- Information ----------

    def info(self):

        if not self.needs:
            return f"Organism at Node {self.location.node_id}"

        strongest = self.strongest_need()

        return (
            f"Organism at Node {self.location.node_id} | "
            f"Strongest need: {strongest.name} "
            f"({strongest.intensity():.2f})"
        )
