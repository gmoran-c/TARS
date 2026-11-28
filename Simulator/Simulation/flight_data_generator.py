import csv
from pathlib import Path

from Simulator.Rocket.rocket import Rocket

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "media" / "flight_analysis"
CSV_PATH = OUTPUT_DIR / "trajectory_data.csv"

CSV_FIELDS = (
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
)


def save_flight_data(states, csv_path=CSV_PATH):
    initial_gravity = states[0]["gravity_m_s2"]

    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for state in states:
            row = dict(state)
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