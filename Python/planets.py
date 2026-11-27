""" Planet """

import physics_formulas as pf

class Earth:
    """ Class for Earth """
    def __init__(self):
        latitude = 45

        self.actual_radius = pf.local_radius(latitude)
        a_r = self.actual_radius

        self.mass = 5.9722e24

        latitude = 0
        self.equatorial_gravity = pf.normal_gravity(latitude)

        latitude = 90
        self.polar_gravity = pf.normal_gravity(latitude)

earth = Earth()


print("Actual radius at latitude 0º = ", earth.actual_radius)
print("Ecuatorial gravity = ", earth.equatorial_gravity)
print("Polar gravity = ", earth.polar_gravity)
print("Miura 1 launch gravity = ", pf.actual_gravity(37.1, 100))
print("Miura 5 launch gravity = ", pf.actual_gravity(5.2, 100))
