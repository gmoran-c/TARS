""" Planet """

import physics_formulas as pf

class Planet:
    """Class Planet with basic atributes"""
    def __init__(self, name):
        self.name = name

        # Shape and size
        self.actual_radius = 0
        self.equatorial_radious = 0 # Unique
        self.polar_radius = 0 # Unique
        self.equatorial_circunference = 0
        self.surface_area = 0
        self.volume = 0

        # Mass and density
        self.mass = 0
        self.density = 0

        # Garvity
        self.standard_gravity = 0
        self.escape_velocity = 0
        self.gravitational_parameter = 0

        # Rotation and orbit
        self.sidereal_day = 0
        self.solar_day = 0
        self.axial_tilt = 0 # Unique
        self.orbital_period = 0
        self.mean_distance_to_sun = 0
        self.mean_orbital_speed = 0
        self.orbital_eccentricity = 0 # Unique

        #  Atmosphere and surface
        self.sea_level_presure = 0 # Unique
        self.standar_sea_level_teperature = 0 # Unique
        self.composition = [] # Unique
        self.mean_surface_temperature = 0 # Unique

        # Magnet field
        self.equatorial_surface_field = 0 # Unique


class Earth(Planet):
    """ Class for Earth """
    def __init__(self):
        super().__init__('Earth')
        self.equatorial_radious = 6378137
        self.polar_radius = 6356752

        e_r = self.equatorial_radious
        p_r = self.polar_radius
        latitude = 45

        self.actual_radius = pf.local_radius(e_r, p_r, latitude)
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
print("Miura 1 launch gravity = ", pf.normal_gravity(37.1))
print("Miura 5 launch gravity = ", pf.normal_gravity(5.2))
