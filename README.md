# Rocket trajectory simulation

**Status: work in progress.** This project explores a 3D rocket trajectory
simulation and analysis of the resulting flight data. Parameters are
provisional, and results are illustrative; they are not a validated prediction
or a confirmed reproduction of a real vehicle.

## Current model

- Integrates position in Earth-centered, Earth-fixed (ECEF) coordinates and
  approximates Earth with the WGS84 ellipsoid.
- Calculates gravity as a function of latitude and altitude and includes the
  Coriolis term from Earth's rotation.
- Models a time-dependent thrust profile, propellant consumption and changing
  vehicle mass, as well as aerodynamic drag in still, Earth-rotating air.
- Estimates nose surface temperature using Sutton-Graves heating and radiative
  cooling. This lumped thermal model does not represent temperature gradients,
  ablation or structural failure.
- Uses configurable, generic parameters in
  `Simulator/Rocket/rocket_config.py`; their sources and validity for a real
  rocket still need verification.

See [`MEMORIA_PROVISIONAL.md`](MEMORIA_PROVISIONAL.md) for further details on
the integration and its assumptions.

## Generated data

The generator writes one CSV file, not a database table:
`media/flight_analysis/trajectory_data.csv`. The `media/` directory is ignored
by Git, so generated files remain local. Each row represents one simulation
state. The CSV schema has 36 columns:

| Group | Columns (units are encoded in the names) |
| --- | --- |
| Time and range | `time_s`, `range_m`, `ellipsoidal_surface_distance_m`, `east_m`, `north_m`, `altitude_m` |
| Geodetic coordinates | `latitude_deg`, `longitude_deg` |
| ECEF position | `position_ecef_x_m`, `position_ecef_y_m`, `position_ecef_z_m` |
| ECEF velocity | `velocity_ecef_x_m_s`, `velocity_ecef_y_m_s`, `velocity_ecef_z_m_s` |
| Engine and mass | `thrust_n`, `mass_kg`, `propellant_consumed_kg`, `propellant_remaining_kg`, `propellant_mass_flow_kg_s` |
| Atmosphere and drag | `air_density_kg_m3`, `air_temperature_k`, `drag_force_n`, `drag_acceleration_m_s2` |
| Nose heating | `nose_heat_flux_w_m2`, `nose_surface_temperature_k`, `nose_surface_temperature_c` |
| Local motion | `acceleration_x_m_s2`, `acceleration_up_m_s2`, `velocity_x_m_s`, `velocity_up_m_s`, `velocity_east_m_s`, `velocity_north_m_s`, `acceleration_east_m_s2`, `acceleration_north_m_s2` |
| Gravity | `gravity_m_s2`, `gravity_delta_m_s2` |

`range_m` is the horizontal range projected onto the launch-site east/north
plane. `ellipsoidal_surface_distance_m` is the cumulative distance traveled
along the ellipsoid's surface.

The graph renderer writes images to `media/flight_analysis/graficas/`. It
generates plots of thrust, mass, propellant consumption, acceleration,
velocity, gravity variation and magnitude, altitude, altitude versus
ellipsoidal distance, ellipsoidal distance, drag, estimated nose temperature,
and the 3D trajectory.

## Run

From the repository root, with dependencies installed in `.venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```

The second command regenerates the data before rendering the graphs. Generated
outputs are local and are not versioned under `media/`.

## Work in progress

Next steps include verifying physical parameter sources, consolidating model
assumptions and validating results against reference data. Known limitations
are described in the provisional project report.
