import numpy as np
import math

def radius(equatorial_radious, polar_radius) -> float:
    """ Class to calculate the mean radius of the planet """
    a = equatorial_radious
    b = polar_radius

    r = (a*2+b)/3 # IUGG

    return r

def gravity(gravitational_constant, mass, r) -> float:
    """ Class to calculate the gravity of a planet """
    G = gravitational_constant
    M = mass

    g = ((G*M)/r**2)

    return g

def real_gravity(gravitational_constant, mass, r, c_a) -> float:
    """ Class to calculate the gravity of a planet """
    G = gravitational_constant
    M = mass

    g = ((G*M)/r**2)-c_a

    return g

def centrifugal_acceleration(angular_velocity, r, l_t):
    """ Class to calculate centrifugal acceleration """
    l_t = np.radians(l_t)
    c_a = angular_velocity**2 * r * np.cos(l_t)**2

    return c_a
