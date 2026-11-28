import csv
import math
from pathlib import Path

from Simulator.Physics import physics_formulas as pf
from Simulator.Physics import physics_constants as physical_constants
from Simulator.Rocket import rocket_config
from Simulator.Rocket.rocket import Rocket

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "media" / "flight_analysis"
CSV_PATH = OUTPUT_DIR / "trajectory_data.csv"

CSV_FIELDS = (
    "time_s",
    "range_m",
    "ellipsoidal_surface_distance_m",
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
    "mass_kg",
    "propellant_consumed_kg",
    "propellant_remaining_kg",
    "propellant_mass_flow_kg_s",
    "air_density_kg_m3",
    "air_temperature_k",
    "drag_force_n",
    "drag_acceleration_m_s2",
    "nose_heat_flux_w_m2",
    "nose_surface_temperature_k",
    "nose_surface_temperature_c",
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
)


def estimate_nose_surface_temperature(states):
    """Estimate nose temperature with lumped heating and radiation, no ablation."""
    if not states:
        raise ValueError("states no puede estar vacío")

    nose_radius = rocket_config.NOSE_TIP_RADIUS_M
    heat_capacity_per_area = (
        rocket_config.NOSE_EFFECTIVE_DENSITY_KG_M3
        * rocket_config.NOSE_EFFECTIVE_SPECIFIC_HEAT_J_KG_K
        * rocket_config.NOSE_WALL_THICKNESS_M
    )
    if nose_radius <= 0 or heat_capacity_per_area <= 0:
        raise ValueError("La geometría y capacidad térmica de la punta deben ser > 0")

    emissivity = rocket_config.NOSE_SURFACE_EMISSIVITY
    if not 0 <= emissivity <= 1:
        raise ValueError("NOSE_SURFACE_EMISSIVITY debe estar entre 0 y 1")

    first_state = states[0]
    surface_temperature = pf.air_temperature(first_state["altitude_m"])
    previous_time = first_state["time_s"]
    previous_ambient_temperature = surface_temperature
    previous_heat_flux = 0.0
    thermal_states = []

    for index, state in enumerate(states):
        ambient_temperature = pf.air_temperature(state["altitude_m"])
        speed = math.sqrt(
            state["velocity_ecef_x_m_s"] ** 2
            + state["velocity_ecef_y_m_s"] ** 2
            + state["velocity_ecef_z_m_s"] ** 2
        )
        heat_flux = (
            physical_constants.SUTTON_GRAVES_AIR_COEFFICIENT
            * math.sqrt(
                max(state["air_density_kg_m3"], 0.0) / nose_radius
            )
            * speed**3
        )

        if index:
            elapsed = state["time_s"] - previous_time
            if elapsed < 0:
                raise ValueError("Los estados deben estar ordenados por tiempo")
            substeps = max(
                1,
                math.ceil(elapsed / rocket_config.TIME_STEP_SECONDS),
            )
            step_duration = elapsed / substeps
            for substep in range(substeps):
                fraction = (substep + 0.5) / substeps
                step_heat_flux = previous_heat_flux + (
                    heat_flux - previous_heat_flux
                ) * fraction
                step_ambient_temperature = previous_ambient_temperature + (
                    ambient_temperature - previous_ambient_temperature
                ) * fraction
                radiation_loss = (
                    emissivity
                    * physical_constants.STEFAN_BOLTZMANN_CONSTANT_W_M2_K4
                    * (
                        surface_temperature**4
                        - step_ambient_temperature**4
                    )
                )
                net_heat_flux = step_heat_flux - radiation_loss
                surface_temperature += (
                    net_heat_flux * step_duration / heat_capacity_per_area
                )

        thermal_states.append({
            "air_temperature_k": ambient_temperature,
            "nose_heat_flux_w_m2": heat_flux,
            "nose_surface_temperature_k": surface_temperature,
            "nose_surface_temperature_c": surface_temperature - 273.15,
        })
        previous_time = state["time_s"]
        previous_ambient_temperature = ambient_temperature
        previous_heat_flux = heat_flux

    return thermal_states


def save_flight_data(states, csv_path=CSV_PATH):
    thermal_states = estimate_nose_surface_temperature(states)
    initial_gravity = states[0]["gravity_m_s2"]

    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for state, thermal_state in zip(states, thermal_states):
            row = dict(state)
            row.update(thermal_state)
            row["gravity_delta_m_s2"] = (
                state["gravity_m_s2"] - initial_gravity
            )
            writer.writerow(row)


def load_flight_data(csv_path=CSV_PATH):
    with Path(csv_path).open(newline="", encoding="utf-8") as csv_file:
        return [
            {name: float(value) for name, value in row.items()}
            for row in csv.DictReader(csv_file)
        ]


def generate_flight_data():
    states = Rocket().simulate_trajectory()
    save_flight_data(states)
    return states


if __name__ == "__main__":
    generate_flight_data()