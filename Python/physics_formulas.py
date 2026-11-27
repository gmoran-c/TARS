import numpy as np
import constants as const

def local_radius(latitude) -> float:
    """ Class to calculate the mean radius of the planet """
    latitude = np.radians(latitude)
    a = const.EQUATORIAL_RADIUS
    b = const.POLAR_RADIUS

    r = np.sqrt(((a ** 2 * np.cos(latitude)) ** 2 + (b ** 2 * np.sin(latitude)
    ) ** 2) / ((a * np.cos(latitude)) ** 2 + (b * np.sin(latitude)) ** 2))

    return r

def normal_gravity(latitude) -> float:
    """ Class to calculate the gravity of a planet """
    latitude = np.radians(latitude)
    g = const.EQUATORIAL_GRAVITY * ( 1 + const.K * np.sin(latitude) ** 2
    ) / np.sqrt( 1 - const.ECCENTRICITY_SQUARED * np.sin(latitude) ** 2)

    return g

def centrifugal_acceleration(angular_velocity, r, latitudee):
    """ Class to calculate centrifugal acceleration """
    latitudee = np.radians(latitudee)
    c_a = angular_velocity**2 * r * np.cos(latitudee)**2

    return c_a

def ellipsoid_radius(equatorial_radious, polar_radius, latitude):
    """."""
    latitude = np.radians(latitude)

    a = equatorial_radious
    b = polar_radius
    eccentricity_squared = 1 - (b / a) ** 2

    prime_vertical = a / np.sqrt (1 - eccentricity_squared * np.sin(latitude))

    x = prime_vertical * np.cos(latitude)
    z = prime_vertical * (1 - eccentricity_squared) * np.sin(latitude)

    return np.sqrt(x**2 + z**2)

def actual_gravity(latitude, altitue):
    """ Gravity in a specific point """
    r = local_radius(latitude)
    g = normal_gravity(latitude) * (r / (r + altitue)) ** 2

    return g
