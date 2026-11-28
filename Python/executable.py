#!/usr/bin/env python3

import csv
import math
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True

import numpy as np
from manim import *
from rocket import DEFAULT_TIME_STEP_SECONDS, Rocket
from simulation_config import (
    AZIMUTH_DEG,
    COAST_TIME_SECONDS,
    INITIAL_ALTITUDE_M,
    LAUNCH_LATITUDE_DEG,
    LAUNCH_LONGITUDE_DEG,
    ROCKET_MASS_KG as MASS_KG,
    TURN_ANGLE_DEG,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "media" / "test 1"
GRAPHS_DIR = OUTPUT_DIR / "graficas"
GRAPH_POINT_LIMIT = 2000

config.media_dir = str(OUTPUT_DIR)
config.images_dir = str(GRAPHS_DIR)


class ThrustProfile(Scene):
    def construct(self):
        rocket = Rocket()
        mass = MASS_KG
        time = ValueTracker(0)

        title = Text("Empuje y aceleración del motor", font_size=32)
        title.to_edge(UP)

        axes = Axes(
            x_range=[0, rocket.burn_time, 5],
            y_range=[0, rocket.max_thrust, 20_000],
            x_length=10,
            y_length=4.5,
            tips=False,
            axis_config={"include_numbers": True},
        ).to_edge(DOWN)

        labels = axes.get_axis_labels(
            x_label=Text("Tiempo (s)", font_size=24),
            y_label=Text("Empuje (N)", font_size=24),
        )

        thrust_curve = axes.plot(
            lambda t: rocket.thrust(t),
            x_range=[0, rocket.burn_time],
            color=YELLOW,
        )

        cursor = always_redraw(
            lambda: Dot(
                axes.c2p(time.get_value(), rocket.thrust(time.get_value())),
                color=RED,
            )
        )

        readout = always_redraw(
            lambda: VGroup(
                Text(f"Tiempo: {time.get_value():.1f} s", font_size=22),
                Text(f"Empuje: {rocket.thrust(time.get_value()):.0f} N", font_size=22),
                Text(
                    f"Aceleración: "
                    f"{rocket.engine_acceleration(mass, time.get_value()):.2f} m/s²",
                    font_size=22,
                ),
            ).arrange(DOWN, aligned_edge=LEFT).next_to(title, DOWN)
        )

        self.play(
            Write(title),
            Create(axes),
            Create(thrust_curve),
            FadeIn(labels, cursor, readout),
        )
        self.play(
            time.animate.set_value(rocket.burn_time),
            run_time=8,
            rate_func=linear,
        )
        self.wait()


def simulate():
    return Rocket().simulate_trajectory(
        mass=MASS_KG,
        latitude=LAUNCH_LATITUDE_DEG,
        initial_altitude=INITIAL_ALTITUDE_M,
        turn_angle_deg=TURN_ANGLE_DEG,
        coast_time=COAST_TIME_SECONDS,
        dt=DEFAULT_TIME_STEP_SECONDS,
        longitude=LAUNCH_LONGITUDE_DEG,
        azimuth_deg=AZIMUTH_DEG,
    )


def save_csv(states):
    fields = [
        "time_s",
        "range_m",
        "east_m",
        "north_m",
        "altitude_m",
        "latitude_deg",
        "longitude_deg",
        "position_ecef_x_m",
        "position_ecef_y_m",
        "position_ecef_z_m",
        "velocity_ecef_x_m_s",
        "velocity_ecef_y_m_s",
        "velocity_ecef_z_m_s",
        "thrust_n",
        "air_density_kg_m3",
        "drag_force_n",
        "drag_acceleration_m_s2",
        "acceleration_x_m_s2",
        "acceleration_up_m_s2",
        "velocity_x_m_s",
        "velocity_up_m_s",
        "velocity_east_m_s",
        "velocity_north_m_s",
        "gravity_m_s2",
        "acceleration_east_m_s2",
        "acceleration_north_m_s2",
        "gravity_delta_m_s2",
    ]
    initial_gravity = states[0]["gravity_m_s2"]
    with (OUTPUT_DIR / "trajectory_data.csv").open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields)
        writer.writeheader()
        for state in states:
            row = dict(state)
            row["gravity_delta_m_s2"] = (
                state["gravity_m_s2"] - initial_gravity
            )
            writer.writerow(row)


class TrajectoryGraph(Scene):
    graph_title = ""
    y_label = ""
    series = ()
    y_decimal_places = 2
    output_name = ""

    def construct(self):
        states = simulate()
        times = np.array([state["time_s"] for state in states])
        initial_gravity = states[0]["gravity_m_s2"]
        series_values = []
        for label, field, color in self.series:
            values = np.array([state[field] for state in states])
            if field == "gravity_m_s2":
                values = values - initial_gravity
            series_values.append((label, values, color))

        indices = np.linspace(
            0,
            len(states) - 1,
            min(GRAPH_POINT_LIMIT, len(states)),
            dtype=int,
        )
        plot_times = times[indices]
        all_y_values = np.concatenate([values[indices] for _, values, _ in series_values])
        y_min = float(np.min(all_y_values))
        y_max = float(np.max(all_y_values))
        padding = max((y_max - y_min) * 0.08, abs(y_min) * 0.02, 1e-5)
        y_min -= padding
        y_max += padding

        x_step = self._nice_step(times[-1] / 5)
        y_step = self._nice_step((y_max - y_min) / 5)
        y_min = math.floor(y_min / y_step) * y_step
        y_max = math.ceil(y_max / y_step) * y_step
        axes = Axes(
            x_range=[0, x_step * 5, x_step],
            y_range=[y_min, y_max, y_step],
            x_length=10,
            y_length=4.8,
            tips=False,
            x_axis_config={
                "include_numbers": True,
                "decimal_number_config": {"num_decimal_places": 0},
            },
            y_axis_config={
                "include_numbers": True,
                "decimal_number_config": {
                    "num_decimal_places": self.y_decimal_places,
                },
            },
        ).to_edge(DOWN, buff=0.6)

        title = Text(self.graph_title, font_size=32).to_edge(UP)
        labels = axes.get_axis_labels(
            x_label=Text("Tiempo (s)", font_size=22),
            y_label=Text(self.y_label, font_size=22),
        )
        graphs = [
            axes.plot_line_graph(
                x_values=plot_times,
                y_values=values[indices],
                line_color=color,
                add_vertex_dots=False,
            )
            for _, values, color in series_values
        ]
        legend = VGroup(
            *[
                VGroup(
                    Line(LEFT, RIGHT, color=color),
                    Text(label, font_size=18),
                ).arrange(RIGHT, buff=0.15)
                for label, _, color in series_values
            ]
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(UR, buff=0.3)

        self.add(title, axes, labels, *graphs, legend)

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


class AccelerationGraph(TrajectoryGraph):
    graph_title = "Aceleración del cohete"
    y_label = "Aceleración (m/s²)"
    y_decimal_places = 1
    output_name = "aceleracion"
    series = (
        ("Horizontal", "acceleration_x_m_s2", YELLOW),
        ("Vertical", "acceleration_up_m_s2", BLUE),
    )


class VelocityGraph(TrajectoryGraph):
    graph_title = "Velocidad del cohete"
    y_label = "Velocidad (m/s)"
    y_decimal_places = 1
    output_name = "velocidad"
    series = (
        ("Horizontal", "velocity_x_m_s", YELLOW),
        ("Vertical", "velocity_up_m_s", BLUE),
    )


class GravityVariationGraph(TrajectoryGraph):
    graph_title = "Variación de la gravedad"
    y_label = "Δg respecto al lanzamiento (m/s²)"
    y_decimal_places = 5
    output_name = "variacion_gravedad"
    series = (
        ("Δg", "gravity_m_s2", GREEN),
    )


class Trajectory3DGraph(ThreeDScene):
    def construct(self):
        states = simulate()
        axes = ThreeDAxes(
            x_range=[-8, 8, 2],
            y_range=[-8, 8, 2],
            z_range=[-8, 8, 2],
            x_length=8,
            y_length=8,
            z_length=8,
            tips=False,
        )
        ecef_positions = np.array([
            [
                state["position_ecef_x_m"],
                state["position_ecef_y_m"],
                state["position_ecef_z_m"],
            ]
            for state in states
        ])
        coordinate_scale = 7 / float(
            np.max(np.linalg.norm(ecef_positions, axis=1))
        )
        earth = Sphere(radius=1, resolution=(20, 40))
        earth.scale(6_378_137 * coordinate_scale)
        earth.stretch(6.356752 / 6.378137, 2)
        earth.set_fill(BLUE_E, opacity=0.25)
        earth.set_stroke(BLUE_D, opacity=0.5, width=0.5)

        indices = np.linspace(
            0,
            len(states) - 1,
            min(GRAPH_POINT_LIMIT, len(states)),
            dtype=int,
        )
        path_points = [
            axes.c2p(*(
                ecef_positions[index] * coordinate_scale
            ))
            for index in indices
        ]
        trajectory = VMobject(color=YELLOW, stroke_width=4)
        trajectory.set_points_as_corners(path_points)

        title = Text("Trayectoria 3D sobre el elipsoide terrestre", font_size=26)
        title.to_corner(UL)
        self.set_camera_orientation(
            phi=65 * DEGREES,
            theta=-45 * DEGREES,
            zoom=0.9,
        )
        self.add_fixed_in_frame_mobjects(title)
        self.add(axes, earth, trajectory)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_csv(simulate())
    scenes = (
        ("AccelerationGraph", "aceleracion"),
        ("VelocityGraph", "velocidad"),
        ("GravityVariationGraph", "variacion_gravedad"),
        ("Trajectory3DGraph", "trayectoria_3d"),
    )
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    for scene_name, output_name in scenes:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "manim",
                "-s",
                "-ql",
                "-o",
                output_name,
                str(Path(__file__).resolve()),
                scene_name,
            ],
            cwd=PROJECT_ROOT,
            env=environment,
            check=True,
        )


if __name__ == "__main__":
    main()