import numpy as np
import math

def radius(equatorial_radious, polar_radius) -> float:
    """ Class to calculate the mean radius of the planet """
    a = equatorial_radious
    b = polar_radius

    r = (a*2+b)/3 # IUGG

    return r

def gravity(gravitational_constant, mass, mean_radius) -> float:
    """ Class to calculate the gravity of a planet """
    G = gravitational_constant
    M = mass
    r = mean_radius

    g = (G*M)/r**2

    return g
