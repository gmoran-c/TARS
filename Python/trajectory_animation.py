import math

import numpy as np
from manim import *

from rocket import DEFAULT_TIME_STEP_SECONDS, Rocket


class TrajectoryAnimation(Scene):
    def construct(self):
        rocket = Rocket()
        states = rocket.simulate_trajectory(
            mass=549000,
            latitude=37.1,
            turn_angle_deg=1,
            coast_time=1000,
            dt=DEFAULT_TIME_STEP_SECONDS,
        )

        times = np.array([state["time_s"] for state in states])
        ranges = np.array([state["range_m"] for state in states])
        altitudes = np.array([state["altitude_m"] for state in states])
        thrusts = np.array([state["thrust_n"] for state in states])

        x_max = max(1.0, float(np.max(ranges)) * 1.1)
        y_max = max(1.0, float(np.max(altitudes)) * 1.1)
        x_step = self._tick_step(x_max)
        y_step = self._tick_step(y_max)
        axes = Axes(
            x_range=[0, x_step * 5, x_step],
            y_range=[0, y_step * 5, y_step],
            x_length=10,
            y_length=4.5,
            tips=False,
            axis_config={
                "include_numbers": True,
                "decimal_number_config": {
                    "num_decimal_places": 0,
                    "group_with_commas": False,
                },
            },
        ).to_edge(DOWN)

        labels = axes.get_axis_labels(
            x_label=Text("Distancia (m)", font_size=22),
            y_label=Text("Altura (m)", font_size=22),
        )
        title = Text("Trayectoria del cohete", font_size=32).to_edge(UP)
        title.set_z_index(5)
        legend = VGroup(
            VGroup(
                Line(LEFT, RIGHT, color=YELLOW),
                Text("Motor encendido", font_size=16),
            ).arrange(RIGHT, buff=0.15),
            VGroup(
                Line(LEFT, RIGHT, color=BLUE),
                Text("Vuelo balístico", font_size=16),
            ).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(UR, buff=0.3)

        powered_points = [
            axes.c2p(state["range_m"], state["altitude_m"])
            for state in states
            if state["time_s"] <= rocket.burn_time
        ]
        coast_points = [
            axes.c2p(state["range_m"], state["altitude_m"])
            for state in states
            if state["time_s"] >= rocket.burn_time
        ]

        powered_path = VMobject(color=YELLOW).set_points_as_corners(powered_points)
        coast_path = VMobject(color=BLUE).set_points_as_corners(coast_points)
        elapsed = ValueTracker(0)

        cursor = always_redraw(
            lambda: Dot(
                axes.c2p(
                    np.interp(elapsed.get_value(), times, ranges),
                    np.interp(elapsed.get_value(), times, altitudes),
                ),
                color=RED,
            )
        )
        readout = always_redraw(
            lambda: VGroup(
                Text(f"Tiempo: {elapsed.get_value():.1f} s", font_size=20),
                Text(
                    f"Empuje: {np.interp(elapsed.get_value(), times, thrusts):.0f} N",
                    font_size=20,
                ),
                Text(
                    f"Altura: {np.interp(elapsed.get_value(), times, altitudes):.0f} m",
                    font_size=20,
                ),
            ).arrange(DOWN, aligned_edge=LEFT).to_corner(UL, buff=0.3)
        )

        self.play(
            FadeIn(title),
            Create(axes),
            FadeIn(labels),
            FadeIn(legend),
            Create(powered_path),
            Create(coast_path),
            FadeIn(cursor, readout),
        )
        self.play(
            elapsed.animate.set_value(times[-1]),
            run_time=12,
            rate_func=linear,
        )
        self.wait()

    @staticmethod
    def _tick_step(max_value):
        target_step = max_value / 5
        magnitude = 10 ** math.floor(math.log10(max(target_step, 1)))
        return math.ceil(target_step / magnitude) * magnitude
