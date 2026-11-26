import numpy as np 

class Planet:
    """Class Planet with basic atributes"""
    def __init__(self, nombre):
        # Shape and size
        self.radious = 0
        self.equatorial_radious = 0
        self.polar_radius = 0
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
        self.axial_tilt = 0
        self.orbital_period = 0
        self.mean_distance_to_sun = 0
        self.mean_orbital_speed = 0
        self.orbital_eccentricity = 0

        #  Atmosphere and surface
        self.sea_level_presure = 0
        self.standar_sea_level_teperature = 0
        self.composition = []
        self.mean_surface_temperature = 0

        # Magnet field
        self.equatorial_surface_field = 0


    class Earth(Planet):

        def __init__(self):
            super().__init__('Earth')
