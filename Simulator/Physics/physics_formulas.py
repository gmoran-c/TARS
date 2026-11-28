import numpy as np
from . import physics_constants as const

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
    c_a = angular_velocity ** 2 * r * np.cos(latitudee) ** 2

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


def air_temperature(altitude_m):
    """Approximate ISA ambient temperature in kelvins."""
    altitude_m = float(altitude_m)
    if not np.isfinite(altitude_m):
        raise ValueError("altitude_m debe ser un valor finito")

    altitude_m = max(altitude_m, 0.0)
    earth_radius = const.EQUATORIAL_RADIUS
    geopotential_altitude = (
        earth_radius * altitude_m / (earth_radius + altitude_m)
    )
    temperature = const.ISA_SEA_LEVEL_TEMPERATURE
    base_altitude = 0.0
    lapse_rate = const.ISA_LAYERS[0][1]

    for next_base_altitude, next_lapse_rate in const.ISA_LAYERS[1:]:
        if geopotential_altitude < next_base_altitude:
            break
        temperature += lapse_rate * (next_base_altitude - base_altitude)
        base_altitude = next_base_altitude
        lapse_rate = next_lapse_rate

    return temperature + lapse_rate * (geopotential_altitude - base_altitude)


def air_density(altitude_m):
    """Approximate dry-air density using ISA layers up to 84.852 km."""
    altitude_m = float(altitude_m)
    if not np.isfinite(altitude_m):
        raise ValueError("altitude_m debe ser un valor finito")

    altitude_m = max(altitude_m, 0.0)
    earth_radius = const.EQUATORIAL_RADIUS
    geopotential_altitude = (
        earth_radius * altitude_m / (earth_radius + altitude_m)
    )
    standard_gravity = const.ISA_STANDARD_GRAVITY
    specific_gas_constant = const.DRY_AIR_SPECIFIC_GAS_CONSTANT
    temperature = const.ISA_SEA_LEVEL_TEMPERATURE
    pressure = const.ISA_SEA_LEVEL_PRESSURE
    base_altitude = 0.0
    lapse_rate = const.ISA_LAYERS[0][1]

    for next_base_altitude, next_lapse_rate in const.ISA_LAYERS[1:]:
        if geopotential_altitude < next_base_altitude:
            break

        layer_height = next_base_altitude - base_altitude
        if lapse_rate == 0:
            pressure *= np.exp(
                -standard_gravity
                * layer_height
                / (specific_gas_constant * temperature)
            )
        else:
            next_temperature = temperature + lapse_rate * layer_height
            pressure *= (
                next_temperature / temperature
            ) ** (
                -standard_gravity
                / (specific_gas_constant * lapse_rate)
            )
            temperature = next_temperature

        base_altitude = next_base_altitude
        lapse_rate = next_lapse_rate

    layer_height = geopotential_altitude - base_altitude
    temperature_at_altitude = temperature + lapse_rate * layer_height
    if lapse_rate == 0:
        pressure_at_altitude = pressure * np.exp(
            -standard_gravity
            * layer_height
            / (specific_gas_constant * temperature)
        )
    else:
        pressure_at_altitude = pressure * (
            temperature_at_altitude / temperature
        ) ** (
            -standard_gravity
            / (specific_gas_constant * lapse_rate)
        )

    return pressure_at_altitude / (
        specific_gas_constant * temperature_at_altitude
    )


def geodetic_to_ecef(latitude, longitude, altitude):
    """Convert geodetic degrees and ellipsoid height to WGS84 ECEF metres."""
    latitude = np.radians(latitude)
    longitude = np.radians(longitude)
    a = const.EQUATORIAL_RADIUS
    b = const.POLAR_RADIUS
    eccentricity_squared = 1 - (b / a) ** 2
    prime_vertical = a / np.sqrt(
        1 - eccentricity_squared * np.sin(latitude) ** 2
    )

    x = (prime_vertical + altitude) * np.cos(latitude) * np.cos(longitude)
    y = (prime_vertical + altitude) * np.cos(latitude) * np.sin(longitude)
    z = (
        prime_vertical * (1 - eccentricity_squared) + altitude
    ) * np.sin(latitude)
    return np.array([x, y, z], dtype=float)


def ecef_to_geodetic(x, y, z):
    """Convert WGS84 ECEF metres to geodetic degrees and ellipsoid height."""
    a = const.EQUATORIAL_RADIUS
    b = const.POLAR_RADIUS
    eccentricity_squared = 1 - (b / a) ** 2
    horizontal_radius = np.hypot(x, y)
    longitude = np.arctan2(y, x)

    if horizontal_radius < 1e-9:
        latitude = np.copysign(np.pi / 2, z)
        altitude = abs(z) - b
        if abs(altitude) < 1e-6:
            altitude = 0.0
        return np.degrees(latitude), np.degrees(longitude), altitude

    latitude = np.arctan2(z, horizontal_radius * (1 - eccentricity_squared))
    for _ in range(10):
        sin_latitude = np.sin(latitude)
        prime_vertical = a / np.sqrt(
            1 - eccentricity_squared * sin_latitude**2
        )
        altitude = horizontal_radius / np.cos(latitude) - prime_vertical
        next_latitude = np.arctan2(
            z,
            horizontal_radius
            * (
                1
                - eccentricity_squared
                * prime_vertical
                / (prime_vertical + altitude)
            ),
        )
        if abs(next_latitude - latitude) < 1e-13:
            latitude = next_latitude
            break
        latitude = next_latitude

    sin_latitude = np.sin(latitude)
    prime_vertical = a / np.sqrt(
        1 - eccentricity_squared * sin_latitude**2
    )
    altitude = horizontal_radius / np.cos(latitude) - prime_vertical
    if abs(altitude) < 1e-6:
        altitude = 0.0
    return np.degrees(latitude), np.degrees(longitude), altitude


def local_enu_basis(latitude, longitude):
    """Return east, north and ellipsoid-normal up unit vectors in ECEF."""
    latitude = np.radians(latitude)
    longitude = np.radians(longitude)
    sin_latitude = np.sin(latitude)
    cos_latitude = np.cos(latitude)
    sin_longitude = np.sin(longitude)
    cos_longitude = np.cos(longitude)

    east = np.array([-sin_longitude, cos_longitude, 0.0])
    north = np.array([
        -sin_latitude * cos_longitude,
        -sin_latitude * sin_longitude,
        cos_latitude,
    ])
    up = np.array([
        cos_latitude * cos_longitude,
        cos_latitude * sin_longitude,
        sin_latitude,
    ])
    return east, north, up
