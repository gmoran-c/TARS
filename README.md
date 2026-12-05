# Simulación de trayectoria de un cohete

**Estado: trabajo en progreso.** Este proyecto explora una simulación 3D de la
trayectoria de un cohete y el análisis de los datos resultantes. Los parámetros
son provisionales y los resultados son ilustrativos: no representan una
predicción validada ni una reproducción confirmada de un vehículo real.

## Modelo actual

- Integra la posición en coordenadas cartesianas ECEF, con la Tierra aproximada
  por el elipsoide WGS84.
- Calcula la gravedad según la latitud y la altitud, y considera el término de
  Coriolis por la rotación terrestre.
- Modela un perfil de empuje, consumo de propelente y masa variable, además de
  resistencia aerodinámica con aire en calma que rota con la Tierra.
- Estima la temperatura superficial de la punta con calentamiento Sutton-Graves
  y enfriamiento radiativo. Es un modelo térmico concentrado: no representa
  gradientes, ablación ni fallo estructural.
- Usa parámetros genéricos configurables en
  `Simulator/Rocket/rocket_config.py`; sus fuentes y validez para un cohete real
  todavía deben verificarse.

La integración y sus supuestos se describen con más detalle en
[`MEMORIA_PROVISIONAL.md`](MEMORIA_PROVISIONAL.md).

## Datos generados

El generador produce un único archivo CSV, no una base de datos. Se guarda en
`media/flight_analysis/trajectory_data.csv` (la carpeta `media/` está excluida
de Git). Cada fila representa un estado de la simulación en un instante, y las
columnas contienen:

| Grupo | Columnas (unidades indicadas en el nombre) |
| --- | --- |
| Tiempo y recorrido | `time_s`, `range_m`, `ellipsoidal_surface_distance_m`, `east_m`, `north_m`, `altitude_m` |
| Coordenadas geodésicas | `latitude_deg`, `longitude_deg` |
| Posición ECEF | `position_ecef_x_m`, `position_ecef_y_m`, `position_ecef_z_m` |
| Velocidad ECEF | `velocity_ecef_x_m_s`, `velocity_ecef_y_m_s`, `velocity_ecef_z_m_s` |
| Motor y masa | `thrust_n`, `mass_kg`, `propellant_consumed_kg`, `propellant_remaining_kg`, `propellant_mass_flow_kg_s` |
| Atmósfera y arrastre | `air_density_kg_m3`, `air_temperature_k`, `drag_force_n`, `drag_acceleration_m_s2` |
| Calentamiento de la punta | `nose_heat_flux_w_m2`, `nose_surface_temperature_k`, `nose_surface_temperature_c` |
| Movimiento local | `acceleration_x_m_s2`, `acceleration_up_m_s2`, `velocity_x_m_s`, `velocity_up_m_s`, `velocity_east_m_s`, `velocity_north_m_s`, `acceleration_east_m_s2`, `acceleration_north_m_s2` |
| Gravedad | `gravity_m_s2`, `gravity_delta_m_s2` |

El generador de gráficas crea imágenes en
`media/flight_analysis/graficas/`: empuje, masa, propelente consumido,
aceleración, velocidad, variación y magnitud de la gravedad, altitud,
altitud frente a distancia elipsoidal, distancia elipsoidal, resistencia del
aire, temperatura estimada de la punta y trayectoria 3D.

## Ejecución

Desde la raíz del repositorio, con las dependencias instaladas en `.venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```

El segundo comando vuelve a generar los datos antes de renderizar las gráficas.
Las salidas se generan localmente y no se versionan por estar bajo `media/`.

## Pendiente

Verificar las fuentes de los parámetros físicos, consolidar los supuestos y
validar el modelo frente a datos de referencia. Los detalles y limitaciones
conocidos están en la memoria provisional.
