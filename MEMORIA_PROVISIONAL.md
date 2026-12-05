# Provisional report: 3D rocket trajectory simulation

**Date:** December 5, 2026
**Status:** Work in progress; parameters and physical model are not yet finalized.

## 1. Objective

The project simulates a rocket trajectory during powered flight and the
subsequent coast phase. Position is integrated in three dimensions relative to
Earth, represented by an ellipsoid, and gravity is updated at each time step.
The current renderer produces flight-parameter plots and a 3D view of the
trajectory over the terrestrial ellipsoid.

## 2. Earth model and coordinates

Earth's surface is represented by a WGS84 ellipsoid with an equatorial radius
of **6,378,137 m** and a configured polar radius of **6,356,752 m** (rounded).
Integration uses Earth-centered, Earth-fixed (ECEF) Cartesian coordinates.
Conversions between ECEF and geodetic coordinates provide latitude, longitude
and ellipsoidal altitude at each time step.

Gravity is calculated using the existing normal-gravity formula, which
depends on latitude, with an altitude correction. Its direction is
approximated by the local normal to the ellipsoid. The Coriolis term associated
with Earth's rotation is also included.

## 3. Thrust, mass and integration

Thrust follows a time-dependent profile with a smooth ramp-up, main burn and
gradual tail-off. Engine acceleration is calculated as thrust divided by mass;
gravity is applied as an acceleration.

Integration uses configurable time steps; the current default is `0.005 s`.
Velocity and position are updated with a semi-implicit Euler scheme. The
simulation detects impact and ends the trajectory when the rocket reaches the
surface again.

Aerodynamic drag is calculated as `F_d = 0.5 × ρ(h) × Cd × A × v²`, opposite
to velocity relative to the air. Air density `ρ(h)` uses the International
Standard Atmosphere layers up to 84.852 km and an exponential extrapolation
above that altitude. Reference area is derived from the configurable diameter
using `A = π × D² / 4`; the current diameter is `D = 3.7 m`, giving an area of
approximately `10.75 m²`. The default drag coefficient is `Cd = 0.447`. These
values need to be verified for the rocket being represented. The model assumes
still air rotating with Earth and does not model wind.

## 4. Current parameters and limitations

Shared configuration is in `Simulator/Rocket/rocket_config.py`. Current values
include an initial mass of **549,000 kg**, dry mass of **26,200 kg**, specific
impulse of **282 s**, maximum thrust of **7,600,000 N**, and a burn time of
**162 s**. Ramp-up lasts **1 s** and tail-off lasts **2 s**. The launch location
is **37.1° N, 6.7° W**, with an azimuth of **90°**, configured turn angle of
**70°**, initial altitude of **0 m**, and up to **1,000 s** of coast time. The
default time step is `0.005 s`.

Mass decreases according to thrust and specific impulse until it reaches dry
mass; lift and pressure-dependent thrust changes are not modeled.
Aerodynamic drag uses generic `Cd` and reference-area values and assumes still
air rotating with Earth. Nose temperature is a simplified estimate based on
representative properties, not measurements from a specific structure. The
parameters and assumptions still need verification. Results are illustrative
and should not be interpreted as a validated prediction or a confirmed
reproduction of a real rocket.

## 5. Visualizations and data

Time-series plots show the quantities available in the CSV. The 3D view shows
the ECEF trajectory relative to the terrestrial ellipsoid. Other plots cover
altitude, distance traveled, velocity, acceleration, thrust, mass, propellant,
gravity, drag and estimated nose temperature.

The generator writes a state-data CSV to
`media/flight_analysis/trajectory_data.csv`; it does not create database
tables. Each row represents one simulation time step. The README documents
all 36 columns, grouped by quantity and with units. They cover time and range,
geodetic and ECEF coordinates, velocity, thrust, mass and propellant,
atmospheric conditions, drag, thermal estimates, acceleration and gravity.

The renderer produces plots of thrust, mass, propellant consumed, acceleration,
velocity, gravity, altitude, altitude versus ellipsoidal distance, ellipsoidal
distance, drag, nose temperature and the 3D trajectory. Outputs are saved under
`media/flight_analysis/graficas/`. The `media/` directory is excluded from Git,
so generated outputs are recreated locally using the commands in the README.

## 6. Running the project

From the repository root, with dependencies available in `.venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```

The second command regenerates the CSV before rendering the images.

## 7. Next steps

To consolidate the project, parameter sources need to be documented and
verified, results compared with reference data, and the limitations of the
aerodynamic and thermal models assessed. The implementation and parameter
values remain under development.
