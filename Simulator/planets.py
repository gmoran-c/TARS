"""Earth properties and example gravity calculations."""

from Physics import physics_formulas as pf


class Earth:
    """Store selected Earth properties."""

    def __init__(self, reference_latitude_deg=45):
        self.mass_kg = 5.9722e24
        self.reference_latitude_deg = reference_latitude_deg
        self.radius_m = pf.local_radius(reference_latitude_deg)
        self.equatorial_gravity_m_s2 = pf.normal_gravity(0)
        self.polar_gravity_m_s2 = pf.normal_gravity(90)


def main():
    earth = Earth()
    launch_altitude_m = 100

    print(
        f"Earth radius at latitude {earth.reference_latitude_deg}° = "
        f"{earth.radius_m:.2f} m"
    )
    print(f"Equatorial gravity = {earth.equatorial_gravity_m_s2:.4f} m/s²")
    print(f"Polar gravity = {earth.polar_gravity_m_s2:.4f} m/s²")
    print(
        "Miura 1 reference gravity = "
        f"{pf.actual_gravity(37.1, launch_altitude_m):.4f} m/s²"
    )
    print(
        "Miura 5 reference gravity = "
        f"{pf.actual_gravity(5.2, launch_altitude_m):.4f} m/s²"
    )


if __name__ == "__main__":
    main()
