"""
laboratory.py

Digital Ecosystem Laboratory

This version keeps the laboratory compact while making the temporal model
observable:

- one Global Time
- Environment cycle: 7 days
- Relation cycle: 3 days
- Organism cycle: Day / Night
- RUN advances one complete 7-day experiment
- seven compact green day indicators show progress
- one compact observation line shows the current day's decision
- Bloob moves after each daily decision
- RESET returns the experiment to its zero baseline

The laboratory remains a view/control layer. Existing model classes are not
modified here.
"""

import tkinter as tk
from tkinter import ttk

from environment import Environment
from node import Node
from relationship import Relationship
from layer import Layer
from organism import Organism


class DigitalEcosystemLab:

    BG = "#f4f4f1"
    PANEL = "#ffffff"
    PANEL_2 = "#e7e7e2"
    TEXT = "#111111"
    MUTED = "#3f3f3f"
    ACCENT = "#397a52"
    GREEN = "#58ad70"
    GREEN_DARK = "#12351d"
    CANVAS = "#ffffff"
    LINE = "#8b8b84"

    def __init__(self, root):

        self.root = root
        self.root.title("Digital Ecosystem Laboratory")
        self.root.geometry("1080x860")
        self.root.minsize(980, 820)
        self.root.configure(bg=self.BG)

        self.running = False
        self.cycle_dots = {}
        self.run_token = 0
        self.global_day = 0
        self.current_observation = "READY"
        self.current_decision = None
        self.day_history = []
        # Observed directional path usage during the current 7-day run.
        # This is an outcome of the experiment, not a relation property.
        self.path_usage = {}
        self.observation_delay_ms = 1400

        self._build_model()
        self._build_variables()
        self._build_ui()
        self.reset()

    # ==========================================================
    # MODEL
    # ==========================================================

    def _build_model(self):

        self.world = Environment()

        self.node1 = Node()
        self.node2 = Node()
        self.node3 = Node()

        self.nodes = [self.node1, self.node2, self.node3]

        self.world.add_node(self.node1)
        self.world.add_node(self.node2)
        self.world.add_node(self.node3)

        self.r12 = Relationship(self.node1, self.node2)
        self.r13 = Relationship(self.node1, self.node3)
        self.r23 = Relationship(self.node2, self.node3)

        self.relationships = [self.r12, self.r13, self.r23]

        self.world.add_relationship(self.r12)
        self.world.add_relationship(self.r13)
        self.world.add_relationship(self.r23)

        self.world.add_layer(Layer("Trust", "Relationship"))
        self.world.add_layer(Layer("Communication", "Relationship"))

        self.organism = Organism(self.node1)
        self.current_node = None

        # Directional Trust belongs to the laboratory's Trust layer view.
        self.trust = {
            (1, 2): 0.0,
            (2, 1): 0.0,
            (1, 3): 0.0,
            (3, 1): 0.0,
            (2, 3): 0.0,
            (3, 2): 0.0,
        }

    # ==========================================================
    # VARIABLES
    # ==========================================================

    def _build_variables(self):

        self.vars = {
            # Environment / Nodes
            "food_1": tk.DoubleVar(value=0.0),
            "water_1": tk.DoubleVar(value=0.0),
            "cost_1": tk.DoubleVar(value=0.0),
            "food_2": tk.DoubleVar(value=0.0),
            "water_2": tk.DoubleVar(value=0.0),
            "cost_2": tk.DoubleVar(value=0.0),
            "food_3": tk.DoubleVar(value=0.0),
            "water_3": tk.DoubleVar(value=0.0),
            "cost_3": tk.DoubleVar(value=0.0),

            # Directional Trust
            "trust_12": tk.DoubleVar(value=0.0),
            "trust_21": tk.DoubleVar(value=0.0),
            "trust_13": tk.DoubleVar(value=0.0),
            "trust_31": tk.DoubleVar(value=0.0),
            "trust_23": tk.DoubleVar(value=0.0),
            "trust_32": tk.DoubleVar(value=0.0),

            # Organism internal states: actual / optimal
            "food_actual": tk.DoubleVar(value=0.0),
            "food_optimal": tk.DoubleVar(value=0.0),
            "water_actual": tk.DoubleVar(value=0.0),
            "water_optimal": tk.DoubleVar(value=0.0),
            "energy_actual": tk.DoubleVar(value=0.0),
            "energy_optimal": tk.DoubleVar(value=0.0),
        }

    # ==========================================================
    # UI
    # ==========================================================

    def _build_ui(self):

        outer = tk.Frame(self.root, bg=self.BG)
        outer.pack(fill="both", expand=True, padx=14, pady=12)

        # ------------------------------------------------------
        # TITLE
        # ------------------------------------------------------

        header = tk.Frame(outer, bg=self.BG)
        header.pack(fill="x", pady=(0, 8))

        tk.Label(
            header,
            text="DIGITAL ECOSYSTEM LABORATORY",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 16, "bold"),
        ).pack(side="left")

        self.global_time_label = tk.Label(
            header,
            text="GLOBAL TIME  0",
            bg=self.BG,
            fg=self.MUTED,
            font=("Consolas", 9, "bold"),
        )
        self.global_time_label.pack(side="right")

        # ======================================================
        # WIDE COMPOSITION
        #
        # ENVIRONMENT | RELATIONS | ORGANISM | MODEL + HISTORY
        # ======================================================

        main = tk.Frame(outer, bg=self.BG)
        main.pack(fill="both", expand=True)

        # FIXED COLUMN GEOMETRY
        # The laboratory is an observation instrument, so its layout
        # must remain stable while the experiment runs.
        # The three information columns keep fixed widths; only the
        # model area uses the remaining horizontal space.
        main.grid_columnconfigure(0, weight=0, minsize=225)
        main.grid_columnconfigure(1, weight=0, minsize=225)
        main.grid_columnconfigure(2, weight=0, minsize=245)
        main.grid_columnconfigure(3, weight=1, minsize=430)
        main.grid_rowconfigure(0, weight=1)

        # ------------------------------------------------------
        # ENVIRONMENT COLUMN
        # ------------------------------------------------------

        environment = self._panel(main)
        environment.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        environment.grid_propagate(False)
        environment.configure(width=225)
        self._section(environment, "ENVIRONMENT")
        self._cycle(environment, "7 DAY CYCLE", 7, "environment")
        self._section(environment, "NODES", top=4)

        for number in (1, 2, 3):
            self._node_controls(environment, number)

        self._static_value(environment, "Global Time", "0")
        self._static_value(environment, "Cycle", "7 days")

        # ------------------------------------------------------
        # RELATIONS COLUMN
        # ------------------------------------------------------

        relations = self._panel(main)
        relations.grid(row=0, column=1, sticky="nsew", padx=5)
        relations.grid_propagate(False)
        relations.configure(width=225)
        self._section(relations, "RELATIONS")
        self._cycle(relations, "3 DAY CYCLE", 3, "relations")
        self._section(relations, "DIRECTIONAL TRUST", top=4)

        for label, key in (
            ("1 → 2", "trust_12"),
            ("2 → 1", "trust_21"),
            ("1 → 3", "trust_13"),
            ("3 → 1", "trust_31"),
            ("2 → 3", "trust_23"),
            ("3 → 2", "trust_32"),
        ):
            self._slider(relations, label, key, 0, 1, compact=True)

        self._section(relations, "RELATION PROPERTIES", top=7)
        self._static_value(relations, "Intensity", "—")
        self._static_value(relations, "Repeatingness", "—")
        self._static_value(relations, "Path", "persistent / fading")

        # ------------------------------------------------------
        # ORGANISM COLUMN
        # ------------------------------------------------------

        organism = self._panel(main)
        organism.grid(row=0, column=2, sticky="nsew", padx=5)
        organism.grid_propagate(False)
        organism.configure(width=245)
        self._section(organism, "ORGANISM")
        self._cycle(organism, "DAY / NIGHT", 2, "organism", labels=("DAY", "NIGHT"))

        self._static_value(organism, "Identity", "Mr. Bloob Green")
        self._static_value(organism, "Start", "neutral")

        self._section(organism, "INTERNAL STATE", top=7)
        self._state_pair(organism, "Food", "food_actual", "food_optimal")
        self._state_pair(organism, "Water", "water_actual", "water_optimal")
        self._state_pair(organism, "Energy", "energy_actual", "energy_optimal")

        self._section(organism, "PRESSURE", top=7)
        self.food_pressure_label = self._static_value(organism, "Food", "0.00")
        self.water_pressure_label = self._static_value(organism, "Water", "0.00")
        self.energy_pressure_label = self._static_value(organism, "Energy", "0.00")

        self._section(organism, "VISIBLE MODEL ELEMENTS", top=7)
        self._static_value(organism, "Goal", "Acquire needed resources")
        self._static_value(organism, "Capacities", "perceive · evaluate · decide · act")
        self._static_value(organism, "Knowledge", "visible")
        self._static_value(organism, "Adaptation", "visible")

        # ------------------------------------------------------
        # MODEL + HISTORY COLUMN — RIGHT
        # ------------------------------------------------------

        right = tk.Frame(main, bg=self.BG)
        right.grid(row=0, column=3, sticky="nsew", padx=(5, 0))
        right.grid_rowconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=0)
        right.grid_columnconfigure(0, weight=1)

        model_panel = self._panel(right)
        model_panel.grid(row=0, column=0, sticky="nsew")
        self._section(model_panel, "MODEL")

        # RUN / RESET are deliberately inside the model area, at the top,
        # so they are always visible and clearly associated with the experiment.
        controls_bar = tk.Frame(model_panel, bg=self.PANEL)
        controls_bar.pack(fill="x", padx=8, pady=(0, 6))

        self.run_button = tk.Button(
            controls_bar,
            text="RUN 7 DAYS",
            command=self.run,
            bg=self.GREEN,
            fg=self.GREEN_DARK,
            activebackground="#55a76d",
            activeforeground=self.GREEN_DARK,
            relief="flat",
            bd=0,
            padx=28,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.run_button.pack(side="left")

        self.reset_button = tk.Button(
            controls_bar,
            text="RESET",
            command=self.reset,
            bg="#d8d2c6",
            fg=self.TEXT,
            activebackground="#c9c2b6",
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            padx=22,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.reset_button.pack(side="left", padx=(7, 0))

        self.observation_var = tk.StringVar(
            value="READY — set the initial conditions and RUN 7 DAYS"
        )
        tk.Label(
            controls_bar,
            textvariable=self.observation_var,
            bg=self.PANEL,
            fg=self.MUTED,
            anchor="w",
            font=("Consolas", 8),
        ).pack(side="left", fill="x", expand=True, padx=(12, 0))

        self.canvas = tk.Canvas(
            model_panel,
            bg="#ffffff",
            highlightthickness=1,
            highlightbackground=self.LINE,
            height=360,
        )
        self.canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda _event: self.draw_model())

        # ------------------------------------------------------
        # HISTORY UNDER THE MODEL
        # ------------------------------------------------------

        history_panel = self._panel(right)
        history_panel.grid(row=1, column=0, sticky="ew", pady=(7, 0))
        self._section(history_panel, "7-DAY HISTORY")

        self.history_text = tk.Text(
            history_panel,
            height=8,
            bg="#ffffff",
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            bd=0,
            wrap="none",
            font=("Consolas", 8),
            state="disabled",
        )
        self.history_text.pack(fill="x", padx=8, pady=(0, 8))

        # ------------------------------------------------------
        # STATUS
        # ------------------------------------------------------

        self.status_var = tk.StringVar(
            value="RESET — all experimental parameters = 0.00"
        )
        tk.Label(
            outer,
            textvariable=self.status_var,
            bg=self.BG,
            fg=self.MUTED,
            anchor="w",
            font=("Segoe UI", 8),
        ).pack(fill="x", pady=(6, 0))

    # ==========================================================
    # UI HELPERS
    # ==========================================================

    def _panel(self, parent):
        return tk.Frame(
            parent,
            bg=self.PANEL,
            highlightthickness=1,
            highlightbackground=self.LINE,
        )

    def _section(self, parent, text, top=0):
        tk.Label(
            parent,
            text=text,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=8, pady=(top + 6, 3))

    def _slider(self, parent, label, key, minimum, maximum, compact=False):

        row = tk.Frame(parent, bg=self.PANEL)
        row.pack(fill="x", padx=8, pady=1 if compact else 2)

        value_label = tk.Label(
            row,
            text="0.00",
            width=5,
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Consolas", 7 if compact else 8),
        )
        value_label.pack(side="right")

        tk.Label(
            row,
            text=label,
            width=10 if compact else 18,
            bg=self.PANEL,
            fg=self.TEXT,
            anchor="w",
            font=("Segoe UI", 7 if compact else 8),
        ).pack(side="left")

        tk.Scale(
            row,
            from_=minimum,
            to=maximum,
            resolution=0.01,
            orient="horizontal",
            variable=self.vars[key],
            showvalue=False,
            bg=self.PANEL,
            fg=self.TEXT,
            troughcolor=self.PANEL_2,
            highlightthickness=0,
            bd=0,
            sliderlength=12,
            command=lambda value, label=value_label: label.config(
                text=f"{float(value):.2f}"
            ),
        ).pack(side="left", fill="x", expand=True, padx=(3, 3))

    def _node_controls(self, parent, number):

        # Keep the wide laboratory composition unchanged.  The only
        # adjustment here is density: each Node gets its three controls
        # vertically, so the information columns stay narrow and the model
        # window remains comfortably visible on the right.
        frame = tk.Frame(parent, bg=self.PANEL_2)
        frame.pack(fill="x", padx=7, pady=2)

        tk.Label(
            frame,
            text=f"NODE {number}",
            bg=self.PANEL_2,
            fg=self.TEXT,
            font=("Segoe UI", 7, "bold"),
            anchor="w",
        ).pack(fill="x", padx=4, pady=(3, 1))

        for label, key, maximum in (
            ("Food", f"food_{number}", 10),
            ("Water", f"water_{number}", 10),
            ("Cost", f"cost_{number}", 1),
        ):
            self._mini_slider(frame, label, key, 0, maximum)

    def _mini_slider(self, parent, label, key, minimum, maximum):

        row = tk.Frame(parent, bg=self.PANEL_2)
        row.pack(fill="x", padx=4, pady=1)

        tk.Label(
            row,
            text=label,
            bg=self.PANEL_2,
            fg=self.MUTED,
            width=5,
            anchor="w",
            font=("Segoe UI", 7),
        ).pack(side="left")

        value = tk.Label(
            row,
            text="0.0",
            bg=self.PANEL_2,
            fg=self.TEXT,
            width=4,
            anchor="e",
            font=("Consolas", 7),
        )
        value.pack(side="right")

        tk.Scale(
            row,
            from_=minimum,
            to=maximum,
            resolution=0.1 if maximum > 1 else 0.01,
            orient="horizontal",
            variable=self.vars[key],
            showvalue=False,
            bg=self.PANEL_2,
            fg=self.TEXT,
            troughcolor=self.PANEL,
            highlightthickness=0,
            bd=0,
            sliderlength=9,
            width=7,
            command=lambda v, label=value: label.config(
                text=f"{float(v):.1f}" if maximum > 1 else f"{float(v):.2f}"
            ),
        ).pack(side="left", fill="x", expand=True, padx=(2, 3))

    def _state_pair(self, parent, name, actual_key, optimal_key):

        # Actual and optimal are shown with explicit numerical values.
        # The values are part of the readable organism state, while the
        # sliders remain available for experimental manipulation.
        frame = tk.Frame(parent, bg=self.PANEL)
        frame.pack(fill="x", padx=8, pady=2)

        header = tk.Frame(frame, bg=self.PANEL)
        header.pack(fill="x")

        tk.Label(
            header,
            text=name,
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).pack(side="left")

        state_value = tk.Label(
            header,
            text="0.0 / 0.0",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Consolas", 8, "bold"),
            anchor="e",
        )
        state_value.pack(side="right")

        def refresh(*_):
            state_value.config(
                text=(
                    f"{self.vars[actual_key].get():.1f} actual  |  "
                    f"{self.vars[optimal_key].get():.1f} optimal"
                )
            )

        self.vars[actual_key].trace_add("write", refresh)
        self.vars[optimal_key].trace_add("write", refresh)

        for label, key in (("actual", actual_key), ("optimal", optimal_key)):

            row = tk.Frame(frame, bg=self.PANEL)
            row.pack(fill="x", pady=1)

            tk.Label(
                row,
                text=label,
                bg=self.PANEL,
                fg=self.MUTED,
                width=7,
                anchor="w",
                font=("Segoe UI", 7),
            ).pack(side="left")

            tk.Scale(
                row,
                from_=0,
                to=20,
                resolution=0.1,
                orient="horizontal",
                variable=self.vars[key],
                showvalue=False,
                bg=self.PANEL,
                fg=self.TEXT,
                troughcolor=self.PANEL_2,
                highlightthickness=0,
                bd=0,
                sliderlength=9,
                width=7,
                command=lambda _v: refresh(),
            ).pack(side="left", fill="x", expand=True, padx=(1, 3))

        refresh()

    def _static_value(self, parent, name, value):

        row = tk.Frame(parent, bg=self.PANEL)
        row.pack(fill="x", padx=8, pady=1)

        tk.Label(
            row,
            text=name,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 7),
            anchor="w",
        ).pack(side="left")

        label = tk.Label(
            row,
            text=value,
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Consolas", 7),
            anchor="e",
        )
        label.pack(side="right")
        return label

    def _refresh_history(self):
        self.history_text.config(state="normal")
        self.history_text.delete("1.0", "end")
        if not self.day_history:
            self.history_text.insert("end", "No days completed yet.")
        else:
            for line in self.day_history:
                self.history_text.insert("end", line + "\n")
        self.history_text.config(state="disabled")

    # ==========================================================
    # CYCLES
    # ==========================================================

    def _cycle(self, parent, title, length, kind, labels=None):

        row = tk.Frame(parent, bg=self.PANEL)
        row.pack(fill="x", padx=8, pady=(0, 2))

        tk.Label(
            row,
            text=title,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 7),
        ).pack(side="left")

        dots = tk.Frame(row, bg=self.PANEL)
        dots.pack(side="right")

        self.cycle_dots[kind] = []

        for index in range(length):

            text = labels[index] if labels else "●"

            label = tk.Label(
                dots,
                text=text,
                bg=self.PANEL_2,
                fg=self.MUTED,
                font=("Segoe UI", 6, "bold") if labels else ("Segoe UI", 9),
                padx=3,
                pady=1,
            )
            label.pack(side="left", padx=1)
            self.cycle_dots[kind].append(label)

    # ==========================================================
    # RESET
    # ==========================================================

    def reset(self):

        self.run_token += 1
        self.running = False
        self.global_day = 0
        self.day_history = []
        self.current_observation = "READY"
        self.current_decision = None

        for variable in self.vars.values():
            variable.set(0.0)

        # Return model data to the same zero baseline without creating
        # replacement Nodes (which would make their IDs drift to 4, 5, 6...).
        for node in self.nodes:
            node.resources.clear()
            node.properties.clear()
            node.occupants.clear()

        for relationship in self.relationships:
            relationship.layers.clear()

        self.r12.set_layer("Trust", 0.0)
        self.r13.set_layer("Trust", 0.0)
        self.r23.set_layer("Trust", 0.0)

        self.trust = {key: 0.0 for key in self.trust}

        # START is neutral: Bloob is not occupying a Node before Day 1.
        self.current_node = None
        self.organism.location = None

        self.world.time = 0

        self.observation_var.set(
            "READY — set the initial conditions and RUN 7 DAYS"
        )
        self._refresh_history()
        self.status_var.set(
            "RESET — all experimental parameters = 0.00"
        )
        self._update_global_time()
        self._update_pressure_display()
        self._update_cycles()
        self.draw_model()

    # ==========================================================
    # MODEL INPUT
    # ==========================================================

    def _apply_controls_to_model(self):

        for number, node in enumerate(self.nodes, start=1):
            node.set_resource("food", self.vars[f"food_{number}"].get())
            node.set_resource("water", self.vars[f"water_{number}"].get())
            node.set_property("reach_cost", self.vars[f"cost_{number}"].get())

        self.trust = {
            (1, 2): self.vars["trust_12"].get(),
            (2, 1): self.vars["trust_21"].get(),
            (1, 3): self.vars["trust_13"].get(),
            (3, 1): self.vars["trust_31"].get(),
            (2, 3): self.vars["trust_23"].get(),
            (3, 2): self.vars["trust_32"].get(),
        }

        # The existing Relationship class stores one layer value. Keep the
        # visible directional values in the laboratory and expose a neutral
        # aggregate to the existing model layer for the current prototype.
        self.r12.set_layer(
            "Trust",
            (self.trust[(1, 2)] + self.trust[(2, 1)]) / 2,
        )
        self.r13.set_layer(
            "Trust",
            (self.trust[(1, 3)] + self.trust[(3, 1)]) / 2,
        )
        self.r23.set_layer(
            "Trust",
            (self.trust[(2, 3)] + self.trust[(3, 2)]) / 2,
        )

    # ==========================================================
    # PRESSURE
    # ==========================================================

    @staticmethod
    def _pressure(actual, optimal):

        if optimal <= 0:
            return 0.0

        return max(
            0.0,
            (optimal - actual) / optimal,
        )

    def _update_pressure_display(self):

        food = self._pressure(
            self.vars["food_actual"].get(),
            self.vars["food_optimal"].get(),
        )
        water = self._pressure(
            self.vars["water_actual"].get(),
            self.vars["water_optimal"].get(),
        )
        energy = self._pressure(
            self.vars["energy_actual"].get(),
            self.vars["energy_optimal"].get(),
        )

        self.food_pressure_label.config(text=f"{food:.2f}")
        self.water_pressure_label.config(text=f"{water:.2f}")
        self.energy_pressure_label.config(text=f"{energy:.2f}")

    # ==========================================================
    # DAILY DECISION
    # ==========================================================

    def _daily_decision(self):

        current_id = self.current_node.node_id if self.current_node is not None else 0

        food_pressure = self._pressure(
            self.vars["food_actual"].get(),
            self.vars["food_optimal"].get(),
        )
        water_pressure = self._pressure(
            self.vars["water_actual"].get(),
            self.vars["water_optimal"].get(),
        )
        energy_pressure = self._pressure(
            self.vars["energy_actual"].get(),
            self.vars["energy_optimal"].get(),
        )

        opportunities = []

        if self.current_node is None:
            candidate_nodes = self.nodes
        else:
            candidate_nodes = self.world.get_neighbors(self.current_node)

        for target in candidate_nodes:

            target_id = target.node_id
            food = target.get_resource("food")
            water = target.get_resource("water")
            cost = target.get_property("reach_cost")

            trust = self.trust.get(
                (current_id, target_id),
                0.0,
            )

            resource_pressure = (
                food * food_pressure
                + water * water_pressure
            )

            score = (
                resource_pressure * (0.5 + 0.5 * trust)
                - cost * (1.0 + energy_pressure)
            )

            opportunities.append(
                {
                    "node": target,
                    "food": food,
                    "water": water,
                    "cost": cost,
                    "trust": trust,
                    "score": score,
                }
            )

        opportunities.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        if not opportunities:
            return None, opportunities

        best = opportunities[0]

        if best["score"] <= 0:
            return None, opportunities

        return best, opportunities

    # ==========================================================
    # DAILY STEP
    # ==========================================================

    def _step_day(self):

        self._apply_controls_to_model()

        self.global_day += 1
        self.world.time = self.global_day

        best, opportunities = self._daily_decision()

        current_id = self.current_node.node_id if self.current_node is not None else None

        if best is None:

            decision_text = (
                "REMAIN at START"
                if self.current_node is None
                else f"REMAIN at Node {current_id}"
            )

        else:

            target = best["node"]
            target_id = target.node_id

            # Count only actual movement through an existing relation.
            # START is not a node and therefore is not a relation path.
            if current_id is not None:
                path = (current_id, target_id)
                self.path_usage[path] = self.path_usage.get(path, 0) + 1

            old_node = self.current_node
            if old_node is not None:
                old_node.remove_occupant(self.organism)
            target.add_occupant(self.organism)

            self.current_node = target
            self.organism.location = target

            # Cost is paid from actual energy.
            energy_before = self.vars["energy_actual"].get()
            energy_after = max(
                0.0,
                energy_before - best["cost"],
            )
            self.vars["energy_actual"].set(energy_after)

            # Resource acquisition is deliberately small and symbolic in this
            # laboratory: one unit of each available resource is acquired.
            food_actual = self.vars["food_actual"].get()
            water_actual = self.vars["water_actual"].get()
            food_optimal = self.vars["food_optimal"].get()
            water_optimal = self.vars["water_optimal"].get()

            if best["food"] > 0:
                self.vars["food_actual"].set(
                    min(food_optimal, food_actual + 1.0)
                )
                target.set_resource(
                    "food",
                    max(0.0, best["food"] - 1.0),
                )
                self.vars[f"food_{target_id}"].set(
                    max(0.0, best["food"] - 1.0)
                )

            if best["water"] > 0:
                self.vars["water_actual"].set(
                    min(water_optimal, water_actual + 1.0)
                )
                target.set_resource(
                    "water",
                    max(0.0, best["water"] - 1.0),
                )
                self.vars[f"water_{target_id}"].set(
                    max(0.0, best["water"] - 1.0)
                )

            origin = "START" if current_id is None else f"N{current_id}"
            decision_text = (
                f"MOVE {origin} → N{target_id}"
                f" | cost {best['cost']:.2f}"
            )

        self._update_pressure_display()
        self._update_cycles()
        self._update_global_time()

        day_phase = "DAY" if self.global_day % 2 == 1 else "NIGHT"
        relation_day = ((self.global_day - 1) % 3) + 1
        environment_day = ((self.global_day - 1) % 7) + 1

        best_text = "—"
        if best is not None:
            best_text = f"N{best['node'].node_id} {best['score']:.2f}"

        path_text = "—"
        if current_id is not None and best is not None:
            path_text = f"{current_id}→{best['node'].node_id} ×{self.path_usage.get((current_id, best['node'].node_id), 0)}"

        self.current_observation = (
            f"DAY {self.global_day} | {day_phase} | "
            f"{('START' if self.current_node is None else 'Node ' + str(self.current_node.node_id))} | "
            f"F {self.food_pressure_label.cget('text')} "
            f"W {self.water_pressure_label.cget('text')} "
            f"E {self.energy_pressure_label.cget('text')} | "
            f"best {best_text} | path {path_text} | {decision_text}"
        )

        self.observation_var.set(
            self.current_observation
        )

        self.status_var.set(
            f"Day {environment_day}/7  |  "
            f"Relations {relation_day}/3  |  "
            f"Organism {day_phase}  |  "
            f"Global time {self.global_day}"
        )

        self.day_history.append(
            self.current_observation
        )
        self._refresh_history()

        self.draw_model(opportunities)

    # ==========================================================
    # RUN 7 DAYS
    # ==========================================================

    def run(self):

        if self.running:
            return

        self._apply_controls_to_model()

        self.running = True
        self.run_token += 1
        token = self.run_token

        self.run_button.config(
            text="RUNNING…",
            state="disabled",
        )
        self.reset_button.config(
            state="disabled",
        )

        self._run_next_day(token)

    def _run_next_day(self, token):

        if token != self.run_token or not self.running:
            return

        if self.global_day >= 7:

            self.running = False
            self.run_button.config(
                text="RUN 7 DAYS",
                state="normal",
            )
            self.reset_button.config(
                state="normal",
            )
            self.status_var.set(
                "7-day experiment complete. Press RESET for a new experiment."
            )
            return

        self._step_day()

        self.root.after(
            self.observation_delay_ms,
            lambda: self._run_next_day(token),
        )

    # ==========================================================
    # TIME / CYCLE INDICATORS
    # ==========================================================

    def _update_global_time(self):

        self.global_time_label.config(
            text=f"GLOBAL TIME  {self.global_day}"
        )

    def _update_cycle_group(self, kind, active_index):

        for index, dot in enumerate(
            self.cycle_dots[kind]
        ):

            if index == active_index:
                dot.config(
                    bg=self.GREEN,
                    fg=self.GREEN_DARK,
                )
            elif index < active_index:
                dot.config(
                    bg="#355c40",
                    fg="#d8f3df",
                )
            else:
                dot.config(
                    bg=self.PANEL_2,
                    fg=self.MUTED,
                )

    def _update_cycles(self):

        if self.global_day == 0:
            environment_index = -1
            relation_index = -1
            organism_index = -1
        else:
            environment_index = self.global_day - 1
            relation_index = (self.global_day - 1) % 3
            organism_index = (self.global_day - 1) % 2

        self._update_cycle_group(
            "environment",
            environment_index,
        )
        self._update_cycle_group(
            "relations",
            relation_index,
        )
        self._update_cycle_group(
            "organism",
            organism_index,
        )

    # ==========================================================
    # MODEL DRAWING
    # ==========================================================

    def draw_model(self, opportunities=None):

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 180)

        points = {
            1: (width * 0.20, height * 0.58),
            2: (width * 0.50, height * 0.30),
            3: (width * 0.80, height * 0.58),
        }

        # Relationship paths.
        # The line always means that a relation exists.
        # Thickness and the small usage label show how often Bloob actually
        # used that directional path during this experiment.
        for relationship in self.relationships:

            a_id = relationship.node_a.node_id
            b_id = relationship.node_b.node_id
            a = points[a_id]
            b = points[b_id]

            forward_uses = self.path_usage.get((a_id, b_id), 0)
            reverse_uses = self.path_usage.get((b_id, a_id), 0)
            total_uses = forward_uses + reverse_uses

            line_width = min(2 + total_uses, 6)

            self.canvas.create_line(
                *a,
                *b,
                fill=self.LINE,
                width=line_width,
            )

            # Directional usage is shown separately so that a relation
            # remains a relation even when it has never been used.
            mx = (a[0] + b[0]) / 2
            my = (a[1] + b[1]) / 2

            if forward_uses or reverse_uses:
                label = f"{a_id}→{b_id} ×{forward_uses}"
                if reverse_uses:
                    label += f"   {b_id}→{a_id} ×{reverse_uses}"
            else:
                label = "unused"

            self.canvas.create_text(
                mx,
                my - 8,
                text=label,
                fill=self.TEXT if total_uses else self.MUTED,
                font=("Consolas", 7, "bold" if total_uses else "normal"),
            )

        # START marker remains separate from Node 1.
        start_x = width * 0.50
        start_y = height * 0.82

        self.canvas.create_text(
            start_x,
            start_y,
            text="×",
            fill="#707782",
            font=("Segoe UI", 17),
        )
        self.canvas.create_text(
            start_x,
            start_y + 20,
            text="START",
            fill="#707782",
            font=("Segoe UI", 7),
        )

        # Nodes.
        for node_id, (x, y) in points.items():

            node = self.nodes[node_id - 1]
            radius = 43

            selected = (
                self.current_node is not None
                and node_id == self.current_node.node_id
            )

            outline = self.GREEN if selected else "#9aa0aa"
            outline_width = 3 if selected else 2

            self.canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#ffffff",
                outline=outline,
                width=outline_width,
            )

            self.canvas.create_text(
                x,
                y - 10,
                text=f"NODE {node_id}",
                fill=self.TEXT,
                font=("Segoe UI", 9, "bold"),
            )

            self.canvas.create_text(
                x,
                y + 5,
                text=(
                    f"F {node.get_resource('food'):.1f}"
                    f"   W {node.get_resource('water'):.1f}"
                ),
                fill=self.TEXT,
                font=("Consolas", 8),
            )

            self.canvas.create_text(
                x,
                y + 18,
                text=f"C {node.get_property('reach_cost'):.2f}",
                fill=self.TEXT,
                font=("Consolas", 8),
            )

        # Bloob. Before the first decision he is at the neutral START point.
        if self.current_node is None:
            x, y = start_x, start_y - 34
        else:
            x, y = points[self.current_node.node_id]

        self.canvas.create_oval(
            x - 19,
            y - 19,
            x + 19,
            y + 19,
            fill="#d9f1df",
            outline=self.GREEN,
            width=2,
        )

        self.canvas.create_text(
            x,
            y,
            text="B",
            fill=self.GREEN_DARK,
            font=("Segoe UI", 10, "bold"),
        )

        self.canvas.create_text(
            x,
            y + 51,
            text="Mr. Bloob Green",
            fill=self.GREEN,
            font=("Segoe UI", 8),
        )

        # Highlight the current best opportunity if available.
        if opportunities:

            best = opportunities[0]
            target = points[best["node"].node_id]

            self.canvas.create_line(
                x,
                y,
                target[0],
                target[1],
                fill=self.ACCENT,
                width=2,
                dash=(5, 4),
            )

            self.canvas.create_text(
                target[0],
                target[1] - 46,
                text=f"BEST {best['score']:.2f}",
                fill=self.ACCENT,
                font=("Segoe UI", 8, "bold"),
            )


if __name__ == "__main__":

    root = tk.Tk()
    app = DigitalEcosystemLab(root)
    root.mainloop()
