from environment import Environment
from node import Node
from relationship import Relationship
from layer import Layer
from organism import Organism
from need import Need

from engine_time import EngineTime
from global_time import GlobalTime
from cycle import Cycle
from state import State


def main():

    # ==========================================================
    # TIME
    # ==========================================================

    engine_time = EngineTime()
    global_time = GlobalTime()

    # ---------- Daily Cycle ----------

    day = State("Day")
    day.add_transformation(
        "food",
        lambda value: value * 1.0
    )

    night = State("Night")
    night.add_transformation(
        "food",
        lambda value: value * 0.2
    )

    daily = Cycle(
        "Daily",
        [day, night],
        period=1
    )

    # ---------- Season Cycle ----------

    summer = State("Summer")
    summer.add_transformation(
        "water",
        lambda value: value * 2.0
    )

    winter = State("Winter")
    winter.add_transformation(
        "water",
        lambda value: value * 0.5
    )

    season = Cycle(
        "Season",
        [summer, winter],
        period=4
    )

    global_time.add_cycle(daily)
    global_time.add_cycle(season)

    # ==========================================================
    # ENVIRONMENT
    # ==========================================================

    world = Environment()

    # ---------- Nodes ----------

    node1 = Node()
    node2 = Node()
    node3 = Node()

    world.add_node(node1)
    world.add_node(node2)
    world.add_node(node3)

    # ---------- Relationships ----------

    r12 = Relationship(node1, node2)
    r13 = Relationship(node1, node3)
    r23 = Relationship(node2, node3)

    world.add_relationship(r12)
    world.add_relationship(r13)
    world.add_relationship(r23)

    # ---------- Layers ----------

    world.add_layer(Layer("Trust", "Relationship"))
    world.add_layer(Layer("Communication", "Relationship"))

    # ---------- Trust ----------

    r12.set_layer("Trust", 0.2)
    r13.set_layer("Trust", 0.9)
    r23.set_layer("Trust", 0.5)

    # ---------- Initial Resources ----------

    node2.set_resource("food", 10)
    node2.set_resource("water", 10)
    node2.set_property("reach_cost", 0.2)

    node3.set_resource("food", 10)
    node3.set_resource("water", 10)
    node3.set_property("reach_cost", 0.8)

    # ==========================================================
    # ORGANISM
    # ==========================================================

    organism = Organism(node1)

    hunger = Need("Hunger", 0.9)
    organism.add_need(hunger)

    # ==========================================================
    # TIME EXPERIMENT (E010)
    # ==========================================================

    print("\n=== TIME EXPERIMENT ===\n")

    for _ in range(8):

        engine_time.step()
        global_time.advance(world)

        print(engine_time.info())
        print(global_time.info())

        print(daily.info())
        print(season.info())

        print(
            "Node 2 | Food:",
            round(node2.get_resource("food"), 2),
            "| Water:",
            round(node2.get_resource("water"), 2)
        )

        print(
            "Node 3 | Food:",
            round(node3.get_resource("food"), 2),
            "| Water:",
            round(node3.get_resource("water"), 2)
        )

        print("------------------------")

    # ==========================================================
    # OPPORTUNITY EVALUATION
    # ==========================================================

    print("\n=== OPPORTUNITY EVALUATION ===\n")

    opportunities = organism.rank_opportunities(world)

    for opportunity in opportunities:
        print(opportunity.info())


if __name__ == "__main__":
    main()
