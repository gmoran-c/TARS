Physics engine

Gravity calculated using Somigliana

Generate the flight-data CSV:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
```

The CSV includes cumulative distance traveled by the rocket's ground projection
over the WGS84 ellipsoid; altitude is not included in this surface distance.

Generate the flight graphs from that CSV:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```

The nose-temperature curve is a rough lumped-panel estimate based on Sutton-Graves
heating and radiative cooling. It assumes representative carbon-fiber/honeycomb
properties and does not model temperature gradients, ablation, or structural failure.

Propellant flow is estimated from thrust and specific impulse. With the current
thrust profile and Isp, the engine shuts down with some propellant remaining above
the configured dry mass.