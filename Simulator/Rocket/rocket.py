import math
import numpy as np

from . import rocket_config as config
from Simulator.Physics import physics_constants as physical_constants
from Simulator.Physics import physics_formulas as pf

class Rocket:
    """Rocket with a time-dependent thrust profile."""

    def __init__(
        self,
        max_thrust=config.MAX_THRUST_N,
        burn_time=config.BURN_TIME_SECONDS,
        ramp_up_time=config.RAMP_UP_TIME_SECONDS,
        tail_off_time=config.TAIL_OFF_TIME_SECONDS,
        drag_coefficient=config.DRAG_COEFFICIENT,
        diameter_m=config.ROCKET_DIAMETER_M,
    ):
        if max_thrust < 0:
            raise ValueError("max_thrust debe ser >= 0")
        if burn_time <= 0:
            raise ValueError("burn_time debe ser > 0")
        if ramp_up_time < 0 or tail_off_time < 0:
            raise ValueError("Los tiempos de transición deben ser >= 0")
        if ramp_up_time + tail_off_time > burn_time:
            raise ValueError("Las transiciones no pueden superar burn_time")
        if not math.isfinite(drag_coefficient) or drag_coefficient < 0:
            raise ValueError("drag_coefficient debe ser finito y >= 0")
        if not math.isfinite(diameter_m) or diameter_m < 0:
            raise ValueError("diameter_m debe ser finito y >= 0")

        self.max_thrust = max_thrust
        self.burn_time = burn_time
        self.ramp_up_time = ramp_up_time
        self.tail_off_time = tail_off_time
        self.drag_coefficient = drag_coefficient
        self.diameter_m = diameter_m
        self.reference_area_m2 = math.pi * diameter_m**2 / 4

    @staticmethod
    def _smoothstep(x):
        return x * x * (3 - 2 * x)

    def thrust(self, t):
        """Empuje en newtons para el instante t, en segundos."""
        if t < 0 or t >= self.burn_time:
            return 0.0

        if self.ramp_up_time and t < self.ramp_up_time:
            x = t / self.ramp_up_time
            return self.max_thrust * self._smoothstep(x)

        tail_start = self.burn_time - self.tail_off_time
        if self.tail_off_time and t >= tail_start:
            x = (t - tail_start) / self.tail_off_time
            return self.max_thrust * (1 - self._smoothstep(x))

        return self.max_thrust

    def engine_acceleration(self, mass, t):
        if mass <= 0:
            raise ValueError("mass debe ser > 0")

        return self.thrust(t) / mass
    
    def simulate_trajectory(
        self,
        mass=config.ROCKET_MASS_KG,
        latitude=config.LAUNCH_LATITUDE_DEG,
        initial_altitude=config.INITIAL_ALTITUDE_M,
        turn_angle_deg=config.TURN_ANGLE_DEG,
        coast_time=config.COAST_TIME_SECONDS,
        dt=config.TIME_STEP_SECONDS,
        longitude=config.LAUNCH_LONGITUDE_DEG,
        azimuth_deg=config.AZIMUTH_DEG,
        dry_mass=config.ROCKET_DRY_MASS_KG,
        specific_impulse=config.ROCKET_SPECIFIC_IMPULSE_S,
    ):
        """Integrate a 3D trajectory in Earth-fixed coordinates.

        Gravity magnitude comes from the existing latitude/altitude model;
        its direction follows the WGS84 ellipsoid normal. Drag assumes still
        air co-rotating with Earth. Vehicle mass decreases with propellant use;
        drag coefficient and reference area remain fixed.
        """
        if not math.isfinite(mass) or mass <= 0:
            raise ValueError("mass debe ser > 0")
        if not math.isfinite(dry_mass) or not 0 < dry_mass <= mass:
            raise ValueError("dry_mass debe estar entre 0 y mass")
        if not math.isfinite(specific_impulse) or specific_impulse <= 0:
            raise ValueError("specific_impulse debe ser finito y > 0")
        if not -90 <= latitude <= 90:
            raise ValueError("latitude debe estar entre -90 y 90 grados")
        if not -180 <= longitude <= 180:
            raise ValueError("longitude debe estar entre -180 y 180 grados")
        if initial_altitude < 0:
            raise ValueError("initial_altitude debe ser >= 0")
        if coast_time < 0:
            raise ValueError("coast_time debe ser >= 0")
        if dt <= 0:
            raise ValueError("dt debe ser > 0")

        total_time = self.burn_time + coast_time
        step_count = math.ceil(total_time / dt)
        initial_mass = mass
        current_mass = mass
        exhaust_velocity = (
            specific_impulse * physical_constants.ISA_STANDARD_GRAVITY
        )
        position = pf.geodetic_to_ecef(latitude, longitude, initial_altitude)
        launch_position = position.copy()
        velocity = np.zeros(3, dtype=float)
        launch_east, launch_north, _ = pf.local_enu_basis(latitude, longitude)
        azimuth = math.radians(azimuth_deg % 360)
        launch_heading = (
            math.cos(azimuth) * launch_north
            + math.sin(azimuth) * launch_east
        )
        has_lifted = initial_altitude > 0
        states = []

        def evaluate_state(
            time, current_position, current_velocity, state_mass, lifted
        ):
            current_latitude, current_longitude, altitude = pf.ecef_to_geodetic(
                *current_position
            )
            east, north, up = pf.local_enu_basis(
                current_latitude, current_longitude
            )
            heading = (
                math.cos(azimuth) * north + math.sin(azimuth) * east
            )
            angle = math.radians(
                turn_angle_deg * min(time / self.burn_time, 1.0)
            )
            thrust = self.thrust(time) if state_mass > dry_mass else 0.0
            mass_flow_rate = thrust / exhaust_velocity
            motor_acceleration = thrust / state_mass
            gravity = pf.actual_gravity(current_latitude, altitude)
            density = pf.air_density(altitude)
            air_relative_speed = float(np.linalg.norm(current_velocity))
            drag_acceleration = (
                -0.5
                * density
                * self.drag_coefficient
                * self.reference_area_m2
                / state_mass
                * air_relative_speed
                * current_velocity
            )
            drag_force = (
                0.5
                * density
                * self.drag_coefficient
                * self.reference_area_m2
                * air_relative_speed**2
            )
            thrust_direction = (
                math.cos(angle) * up + math.sin(angle) * heading
            )
            coriolis_acceleration = -2 * np.cross(
                np.array([0.0, 0.0, config.EARTH_ROTATION_RATE_RAD_S]),
                current_velocity,
            )
            acceleration = (
                motor_acceleration * thrust_direction
                - gravity * up
                + coriolis_acceleration
                + drag_acceleration
            )
            on_launch_pad = (
                not lifted
                and altitude <= 0
                and np.dot(acceleration, up) <= 0
            )
            displacement = current_position - launch_position
            east_range = float(np.dot(displacement, launch_east))
            north_range = float(np.dot(displacement, launch_north))
            state = {
                "time_s": time,
                "range_m": math.hypot(east_range, north_range),
                "east_m": east_range,
                "north_m": north_range,
                "altitude_m": altitude,
                "latitude_deg": current_latitude,
                "longitude_deg": current_longitude,
                "position_ecef_x_m": current_position[0],
                "position_ecef_y_m": current_position[1],
                "position_ecef_z_m": current_position[2],
                "velocity_ecef_x_m_s": current_velocity[0],
                "velocity_ecef_y_m_s": current_velocity[1],
                "velocity_ecef_z_m_s": current_velocity[2],
                "velocity_x_m_s": float(np.dot(current_velocity, heading)),
                "velocity_up_m_s": float(np.dot(current_velocity, up)),
                "velocity_east_m_s": float(np.dot(current_velocity, east)),
                "velocity_north_m_s": float(np.dot(current_velocity, north)),
                "thrust_n": thrust,
                "mass_kg": state_mass,
                "propellant_consumed_kg": initial_mass - state_mass,
                "propellant_remaining_kg": max(state_mass - dry_mass, 0.0),
                "propellant_mass_flow_kg_s": mass_flow_rate,
                "gravity_m_s2": gravity,
                "air_density_kg_m3": density,
                "drag_force_n": drag_force,
                "drag_acceleration_m_s2": float(
                    np.linalg.norm(drag_acceleration)
                ),
                "acceleration_x_m_s2": (
                    0.0 if on_launch_pad else float(np.dot(acceleration, heading))
                ),
                "acceleration_up_m_s2": (
                    0.0 if on_launch_pad else float(np.dot(acceleration, up))
                ),
                "acceleration_east_m_s2": (
                    0.0 if on_launch_pad else float(np.dot(acceleration, east))
                ),
                "acceleration_north_m_s2": (
                    0.0 if on_launch_pad else float(np.dot(acceleration, north))
                ),
            }
            return state, acceleration, up, altitude

        for step_index in range(step_count + 1):
            time = min(step_index * dt, total_time)
            state, acceleration, up, altitude = evaluate_state(
                time, position, velocity, current_mass, has_lifted
            )
            states.append(state)

            if time >= total_time:
                break

            step = min(dt, total_time - time)
            end_time = time + step
            if current_mass > dry_mass:
                start_thrust = self.thrust(time)
                end_thrust = self.thrust(end_time)
                average_mass_flow = (
                    (start_thrust + end_thrust) / 2 / exhaust_velocity
                )
                next_mass = max(
                    dry_mass,
                    current_mass - average_mass_flow * step,
                )
            else:
                next_mass = current_mass

            if not has_lifted and altitude <= 0 and np.dot(acceleration, up) <= 0:
                current_mass = next_mass
                continue
            if not has_lifted:
                has_lifted = True

            next_velocity = velocity + acceleration * step
            next_position = position + next_velocity * step
            _, _, next_altitude = pf.ecef_to_geodetic(*next_position)

            if has_lifted and altitude > 0 and next_altitude <= 0:
                impact_fraction = altitude / (altitude - next_altitude)
                impact_time = time + impact_fraction * step
                impact_position = position + (
                    next_position - position
                ) * impact_fraction
                impact_latitude, impact_longitude, _ = pf.ecef_to_geodetic(
                    *impact_position
                )
                impact_position = pf.geodetic_to_ecef(
                    impact_latitude, impact_longitude, 0.0
                )
                impact_velocity = velocity + (
                    next_velocity - velocity
                ) * impact_fraction
                impact_mass = current_mass + (
                    next_mass - current_mass
                ) * impact_fraction
                impact_state, _, _, _ = evaluate_state(
                    impact_time,
                    impact_position,
                    impact_velocity,
                    impact_mass,
                    True,
                )
                states.append(impact_state)
                break

            position = next_position
            velocity = next_velocity
            current_mass = next_mass

        surface_distance = 0.0
        for index, state in enumerate(states):
            if index:
                previous_state = states[index - 1]
                surface_distance += pf.ellipsoidal_surface_distance(
                    previous_state["latitude_deg"],
                    previous_state["longitude_deg"],
                    state["latitude_deg"],
                    state["longitude_deg"],
                )
            state["ellipsoidal_surface_distance_m"] = surface_distance

        return states
