import math

import physics_formulas as pf

DEFAULT_TIME_STEP_SECONDS = 0.005


class Rocket:
    """Rocket with a time-dependent thrust profile."""

    def __init__(
        self,
        max_thrust=7600_000,
        burn_time=162,
        ramp_up_time=1,
        tail_off_time=2,
    ):
        if max_thrust < 0:
            raise ValueError("max_thrust debe ser >= 0")
        if burn_time <= 0:
            raise ValueError("burn_time debe ser > 0")
        if ramp_up_time < 0 or tail_off_time < 0:
            raise ValueError("Los tiempos de transición deben ser >= 0")
        if ramp_up_time + tail_off_time > burn_time:
            raise ValueError("Las transiciones no pueden superar burn_time")

        self.max_thrust = max_thrust
        self.burn_time = burn_time
        self.ramp_up_time = ramp_up_time
        self.tail_off_time = tail_off_time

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
        mass,
        latitude,
        initial_altitude=0,
        turn_angle_deg=5,
        coast_time=60,
        dt=DEFAULT_TIME_STEP_SECONDS,
    ):
        """Integrate a local 2D trajectory through powered and ballistic flight.

        The rocket mass is held constant. The horizontal axis follows the
        north-south direction so latitude can be updated from horizontal range.
        """
        if mass <= 0:
            raise ValueError("mass debe ser > 0")
        if not -90 <= latitude <= 90:
            raise ValueError("latitude debe estar entre -90 y 90 grados")
        if initial_altitude < 0:
            raise ValueError("initial_altitude debe ser >= 0")
        if coast_time < 0:
            raise ValueError("coast_time debe ser >= 0")
        if dt <= 0:
            raise ValueError("dt debe ser > 0")

        total_time = self.burn_time + coast_time
        step_count = math.ceil(total_time / dt)
        x = 0.0
        altitude = initial_altitude
        velocity_x = 0.0
        velocity_up = 0.0
        has_lifted = initial_altitude > 0
        states = []

        for step_index in range(step_count + 1):
            time = min(step_index * dt, total_time)
            current_latitude = latitude + math.degrees(
                x / (pf.local_radius(latitude) + altitude)
            )
            turn_fraction = min(time / self.burn_time, 1.0)
            angle = math.radians(turn_angle_deg * turn_fraction)
            thrust = self.thrust(time)
            motor_acceleration = self.engine_acceleration(mass, time)
            gravity = pf.actual_gravity(current_latitude, altitude)
            acceleration_x = motor_acceleration * math.sin(angle)
            acceleration_up = motor_acceleration * math.cos(angle) - gravity
            on_launch_pad = (
                not has_lifted and altitude <= 0 and acceleration_up <= 0
            )

            states.append({
                "time_s": time,
                "range_m": x,
                "altitude_m": altitude,
                "velocity_x_m_s": velocity_x,
                "velocity_up_m_s": velocity_up,
                "latitude_deg": current_latitude,
                "thrust_n": thrust,
                "gravity_m_s2": gravity,
                "acceleration_x_m_s2": 0.0 if on_launch_pad else acceleration_x,
                "acceleration_up_m_s2": 0.0 if on_launch_pad else acceleration_up,
            })

            if time >= total_time:
                break

            step = min(dt, total_time - time)
            if not has_lifted and altitude <= 0:
                if acceleration_up <= 0:
                    velocity_x = 0.0
                    velocity_up = 0.0
                    continue
                has_lifted = True

            previous_altitude = altitude
            previous_x = x
            previous_velocity_x = velocity_x
            previous_velocity_up = velocity_up
            velocity_x += acceleration_x * step
            velocity_up += acceleration_up * step
            next_x = x + velocity_x * step
            next_altitude = altitude + velocity_up * step

            if has_lifted and previous_altitude > 0 and next_altitude <= 0:
                impact_fraction = previous_altitude / (
                    previous_altitude - next_altitude
                )
                impact_time = time + impact_fraction * step
                x = previous_x + (next_x - previous_x) * impact_fraction
                altitude = 0.0
                velocity_x = previous_velocity_x + (
                    velocity_x - previous_velocity_x
                ) * impact_fraction
                velocity_up = previous_velocity_up + (
                    velocity_up - previous_velocity_up
                ) * impact_fraction
                impact_latitude = latitude + math.degrees(
                    x / pf.local_radius(latitude)
                )
                impact_gravity = pf.actual_gravity(impact_latitude, altitude)
                impact_thrust = self.thrust(impact_time)
                impact_angle = math.radians(
                    turn_angle_deg * min(impact_time / self.burn_time, 1.0)
                )
                impact_motor_acceleration = impact_thrust / mass
                states.append({
                    "time_s": impact_time,
                    "range_m": x,
                    "altitude_m": altitude,
                    "velocity_x_m_s": velocity_x,
                    "velocity_up_m_s": velocity_up,
                    "latitude_deg": impact_latitude,
                    "thrust_n": impact_thrust,
                    "gravity_m_s2": impact_gravity,
                    "acceleration_x_m_s2": (
                        impact_motor_acceleration * math.sin(impact_angle)
                    ),
                    "acceleration_up_m_s2": (
                        impact_motor_acceleration * math.cos(impact_angle)
                        - impact_gravity
                    ),
                })
                break

            x = next_x
            altitude = max(0.0, next_altitude)

        return states
