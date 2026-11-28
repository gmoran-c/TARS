#!/usr/bin/env python3

import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from manim import *
from Simulator.Rocket import rocket_config as rocket_settings
from Simulator.Simulation.flight_data_generator import (
    OUTPUT_DIR,
    generate_flight_data,
    load_flight_data,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
GRAPHS_DIR = OUTPUT_DIR / "graficas"
GRAPH_POINT_LIMIT = 2000

config.media_dir = str(OUTPUT_DIR)
config.images_dir = str(GRAPHS_DIR)


class TrajectoryGraph(Scene):
    graph_title = ""
    y_label = ""
    x_label = "Tiempo (s)"
    x_field = "time_s"
    x_scale = 1
    show_legend = True
    series = ()
    y_decimal_places = 2
    output_name = ""
    time_limit = None

    def construct(self):
        states = load_flight_data()
        if self.time_limit is not None:
            states = [
                state for state in states
                if state["time_s"] <= self.time_limit
            ]
        x_values = np.array([
            state[self.x_field] * self.x_scale for state in states
        ])
        series_values = []
        for label, field, color in self.series:
            values = np.array([state[field] for state in states])
            series_values.append((label, values, color))

        indices = np.linspace(
            0,
            len(states) - 1,
            min(GRAPH_POINT_LIMIT, len(states)),
            dtype=int,
        )
        plot_x_values = x_values[indices]
        all_y_values = np.concatenate([values[indices] for _, values, _ in series_values])
        y_min = float(np.min(all_y_values))
        y_max = float(np.max(all_y_values))
        padding = max((y_max - y_min) * 0.08, abs(y_min) * 0.02, 1e-5)
        y_min -= padding
        y_max += padding

        x_step = self._nice_step(x_values[-1] / 5)
        x_max = x_step * math.ceil(x_values[-1] / x_step)
        y_step = self._nice_step((y_max - y_min) / 5)
        y_min = math.floor(y_min / y_step) * y_step
        y_max = math.ceil(y_max / y_step) * y_step
        axes = Axes(
            x_range=[0, x_max, x_step],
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
            x_label=Text(self.x_label, font_size=22),
            y_label=Text(self.y_label, font_size=22),
        )
        graphs = [
            axes.plot_line_graph(
                x_values=plot_x_values,
                y_values=values[indices],
                line_color=color,
                add_vertex_dots=False,
            )
            for _, values, color in series_values
        ]
        legend = VGroup()
        if self.show_legend:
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


class ThrustGraph(TrajectoryGraph):
    graph_title = "Empuje del cohete"
    y_label = "Empuje (N)"
    y_decimal_places = 0
    output_name = "empuje"
    time_limit = rocket_settings.BURN_TIME_SECONDS
    series = (
        ("Empuje", "thrust_n", YELLOW),
    )


class MassGraph(TrajectoryGraph):
    graph_title = "Masa del cohete durante el vuelo"
    y_label = "Masa (kg)"
    y_decimal_places = 0
    output_name = "masa"
    series = (
        ("Masa total", "mass_kg", GREEN),
    )


class PropellantConsumptionGraph(TrajectoryGraph):
    graph_title = "Propelente consumido"
    y_label = "Propelente consumido (kg)"
    y_decimal_places = 0
    output_name = "propelente_consumido"
    time_limit = rocket_settings.BURN_TIME_SECONDS
    series = (
        ("Consumido", "propellant_consumed_kg", ORANGE),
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
        ("Δg", "gravity_delta_m_s2", GREEN),
    )


class GravityMagnitudeGraph(TrajectoryGraph):
    graph_title = "Gravedad durante el vuelo"
    y_label = "Gravedad (m/s²)"
    y_decimal_places = 4
    output_name = "gravedad"
    series = (
        ("g", "gravity_m_s2", GREEN),
    )


class AltitudeGraph(TrajectoryGraph):
    graph_title = "Altitud del cohete"
    y_label = "Altitud (m)"
    y_decimal_places = 0
    output_name = "altitud"
    series = (
        ("Altitud", "altitude_m", BLUE),
    )

class AltitudeDistanceGraph(TrajectoryGraph):
    graph_title = "Altitud en función de la distancia recorrida"
    y_label = "Altitud (m)"
    x_label = "Distancia (km)"
    x_field = "ellipsoidal_surface_distance_m"
    x_scale = 1 / 1000
    show_legend = False
    y_decimal_places = 0
    output_name = "altitud_vs_distancia"
    series = (
        ("Altitud", "altitude_m", BLUE),
    )

class EllipsoidalDistanceGraph(TrajectoryGraph):
    graph_title = "Distancia recorrida sobre el elipsoide"
    y_label = "Distancia acumulada (m)"
    y_decimal_places = 0
    output_name = "distancia_elipsoidal"
    series = (
        ("Distancia", "ellipsoidal_surface_distance_m", GREEN),
    )


class AirResistanceGraph(TrajectoryGraph):
    graph_title = "Resistencia del aire"
    y_label = "Fuerza de arrastre (N)"
    y_decimal_places = 0
    output_name = "resistencia_aire"
    series = (
        ("Resistencia", "drag_force_n", RED),
    )


class NoseSurfaceTemperatureGraph(TrajectoryGraph):
    graph_title = "Estimación de temperatura en la punta"
    y_label = "Temperatura superficial (°C)"
    y_decimal_places = 0
    output_name = "temperatura_punta"
    series = (
        ("Temperatura", "nose_surface_temperature_c", RED),
    )


class Trajectory3DGraph(ThreeDScene):
    def construct(self):
        states = load_flight_data()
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
            phi=95 * DEGREES,
            theta=-45 * DEGREES,
            zoom=0.9,
        )
        self.add_fixed_in_frame_mobjects(title)
        self.add(axes, earth, trajectory)


def main():
    generate_flight_data()
    scenes = (
        ("ThrustGraph", "empuje"),
        ("MassGraph", "masa"),
        ("PropellantConsumptionGraph", "propelente_consumido"),
        ("AccelerationGraph", "aceleracion"),
        ("VelocityGraph", "velocidad"),
        ("GravityVariationGraph", "variacion_gravedad"),
        ("GravityMagnitudeGraph", "gravedad"),
        ("AltitudeGraph", "altitud"),
        ("AltitudeDistanceGraph", "altitud_vs_distancia"),
        ("EllipsoidalDistanceGraph", "distancia_elipsoidal"),
        ("AirResistanceGraph", "resistencia_aire"),
        ("NoseSurfaceTemperatureGraph", "temperatura_punta"),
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