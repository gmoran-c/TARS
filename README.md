Physics engine

Gravity calculated using Somigliana

Generate the flight-data CSV:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
```

Generate the flight graphs from that CSV:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```