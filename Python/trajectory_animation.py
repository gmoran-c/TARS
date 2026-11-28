import math

import numpy as np
from manim import *

from rocket import DEFAULT_TIME_STEP_SECONDS, Rocket
from simulation_config import (
    AZIMUTH_DEG,
    COAST_TIME_SECONDS,
    INITIAL_ALTITUDE_M,
    LAUNCH_LATITUDE_DEG,
    LAUNCH_LONGITUDE_DEG,
    ROCKET_MASS_KG,
    TURN_ANGLE_DEG,
)


class TrajectoryAnimation(ThreeDScene):
    def construct(self):
        rocket = Rocket()
        states = rocket.simulate_trajectory(
            mass=ROCKET_MASS_KG,
            latitude=LAUNCH_LATITUDE_DEG,
            initial_altitude=INITIAL_ALTITUDE_M,
            longitude=LAUNCH_LONGITUDE_DEG,
            azimuth_deg=AZIMUTH_DEG,
            turn_angle_deg=TURN_ANGLE_DEG,
            coast_time=COAST_TIME_SECONDS,
            dt=DEFAULT_TIME_STEP_SECONDS,
        )

        times = np.array([state["time_s"] for state in states])
        trajectory_km = np.column_stack([
            [state["east_m"] for state in states],
            [state["north_m"] for state in states],
            [state["altitude_m"] for state in states],
        ]) / 1000
        altitudes = np.array([state["altitude_m"] for state in states])
        latitudes = np.array([state["latitude_deg"] for state in states])
        longitudes = np.array([state["longitude_deg"] for state in states])
        axis_ranges = [
            self._axis_range(trajectory_km[:, index])
            for index in range(3)
        ]

        axes = ThreeDAxes(
            x_range=axis_ranges[0],
            y_range=axis_ranges[1],
            z_range=axis_ranges[2],
            x_length=8,
            y_length=8,
            z_length=8,
            tips=False,
            axis_config={
                "include_numbers": True,
                "numbers_to_exclude": [0],
                "decimal_number_config": {"num_decimal_places": 2},
            },
        )
        axis_labels = axes.get_axis_labels(
            x_label=Text("Este (km)", font_size=18),
            y_label=Text("Norte (km)", font_size=18),
            z_label=Text("Altitud (km)", font_size=18),
        )

        indices = np.linspace(
            0,
            len(states) - 1,
            min(2000, len(states)),
            dtype=int,
        )
        burn_index = int(np.argmin(np.abs(times - rocket.burn_time)))
        indices = np.unique(np.append(indices, burn_index))

        def point_for(index):
            return axes.c2p(*trajectory_km[index])

        powered_points = [
            point_for(index)
            for index in indices
            if times[index] <= rocket.burn_time
        ]
        coast_points = [
            point_for(index)
            for index in indices
            if times[index] >= rocket.burn_time
        ]
        powered_path = VMobject(color=YELLOW, stroke_width=7)
        powered_path.set_points_as_corners(powered_points)
        coast_path = VMobject(color=BLUE, stroke_width=7)
        coast_path.set_points_as_corners(coast_points)

        elapsed = ValueTracker(0)
        marker = always_redraw(
            lambda: Dot3D(
                point=axes.c2p(*[
                    np.interp(elapsed.get_value(), times, trajectory_km[:, i])
                    for i in range(3)
                ]),
                radius=0.09,
                color=RED,
            )
        )
        readout = always_redraw(
            lambda: VGroup(
                Text(f"Tiempo: {elapsed.get_value():.1f} s", font_size=18),
                Text(
                    f"Altitud: {np.interp(elapsed.get_value(), times, altitudes):.0f} m",
                    font_size=18,
                ),
                Text(
                    f"Latitud: {np.interp(elapsed.get_value(), times, latitudes):.4f}°",
                    font_size=18,
                ),
                Text(
                    f"Longitud: {np.interp(elapsed.get_value(), times, longitudes):.4f}°",
                    font_size=18,
                ),
            ).arrange(DOWN, aligned_edge=LEFT).to_corner(UL, buff=0.25)
        )
        title = Text("Trayectoria 3D del cohete", font_size=28).to_corner(
            UR, buff=0.25
        )
        legend = VGroup(
            VGroup(
                Line(LEFT, RIGHT, color=YELLOW),
                Text("Motor encendido", font_size=16),
            ).arrange(RIGHT, buff=0.15),
            VGroup(
                Line(LEFT, RIGHT, color=BLUE),
                Text("Vuelo balístico", font_size=16),
            ).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT).next_to(title, DOWN, aligned_edge=RIGHT)

        self.set_camera_orientation(
            phi=65 * DEGREES,
            theta=-115 * DEGREES,
            zoom=0.7,
        )
        self.add_fixed_in_frame_mobjects(title, readout, legend)
        self.play(
            Create(axes),
            FadeIn(axis_labels),
            Create(powered_path),
            Create(coast_path),
            FadeIn(marker),
        )
        self.play(
            elapsed.animate.set_value(times[-1]),
            run_time=12,
            rate_func=linear,
        )
        self.wait()

    @staticmethod
    def _axis_range(values):
        lower = min(float(np.min(values)), 0.0)
        upper = max(float(np.max(values)), 0.0)
        span = max(upper - lower, 0.2)
        margin = span * 0.08
        step = TrajectoryAnimation._nice_step((span + 2 * margin) / 5)
        lower = math.floor((lower - margin) / step) * step
        upper = math.ceil((upper + margin) / step) * step
        return [lower, upper, step]

    @staticmethod
    def _nice_step(value):
        magnitude = 10 ** math.floor(math.log10(max(value, 1e-12)))
        normalized = value / magnitude
        if normalized <= 1:
            multiplier = 1
        elif normalized <= 2:
            multiplier = 2
        elif normalized <= 5:
            multiplier = 5
        else:
            multiplier = 10
        return multiplier * magnitude
