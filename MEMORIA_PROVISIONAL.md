# Memoria provisional: simulación 3D de la trayectoria de un cohete

**Fecha:** 5 de diciembre de 2026
**Estado:** Trabajo en progreso; parámetros y modelo físico pendientes de consolidación.

## 1. Objetivo

El proyecto simula la trayectoria de un cohete durante la fase propulsada y el vuelo posterior. La posición se integra en tres dimensiones respecto a la Tierra, representada mediante un elipsoide, y la gravedad se actualiza en cada paso temporal. El renderizador actual produce gráficas de magnitudes del vuelo y una vista 3D de la trayectoria sobre el elipsoide terrestre.

## 2. Modelo terrestre y coordenadas

La superficie terrestre se representa mediante un elipsoide WGS84 con radio ecuatorial de **6.378.137 m** y radio polar configurado en **6.356.752 m** (redondeado). La integración emplea coordenadas cartesianas ECEF; las conversiones entre ECEF y coordenadas geodésicas permiten obtener latitud, longitud y altura elipsoidal en cada instante.

La gravedad se calcula con la fórmula de gravedad normal existente, dependiente
de la latitud, y una corrección por altura. Su dirección se aproxima mediante
la normal local al elipsoide. También se incorpora el término de Coriolis
asociado a la rotación terrestre.

## 3. Empuje, masa e integración

El empuje usa un perfil temporal con subida suave, tramo principal y apagado progresivo. La aceleración debida al motor se obtiene como empuje dividido por masa; la gravedad se aplica como aceleración.

La integración utiliza pasos temporales configurables. El valor predeterminado actual es `0.005 s`. La actualización de velocidad y posición corresponde a un esquema Euler semiimplícito. La simulación detecta el impacto y termina la trayectoria al alcanzar de nuevo la superficie.

La resistencia aerodinámica se calcula con `F_d = 0.5 × ρ(h) × Cd × A × v²`, en sentido opuesto a la velocidad relativa respecto al aire. La densidad `ρ(h)` usa capas de la Atmósfera Estándar Internacional hasta 84,852 km y una extrapolación exponencial por encima. El área frontal se obtiene del diámetro configurable mediante `A = π × D² / 4`; el valor actual configurado es `D = 3,7 m`, que da un área aproximada de `10,75 m²`. El coeficiente de arrastre predeterminado es `Cd = 0.447`. Estos valores deben confirmarse para el cohete representado. Se supone aire en calma que rota con la Tierra; no se modelan vientos.

## 4. Parámetros actuales y limitaciones

La configuración compartida está en `Simulator/Rocket/rocket_config.py`. Los
valores actuales incluyen masa inicial de **549.000 kg**, masa seca de
**26.200 kg**, impulso específico de **282 s**, empuje máximo de **7.600.000 N**
y combustión de **162 s**. La rampa de subida es de **1 s** y el apagado
progresivo de **2 s**. La ubicación inicial es **37,1° N, 6,7° O**, con azimut
de **90°**, giro configurado de **70°**, altitud inicial de **0 m** y hasta
**1.000 s** de vuelo después del periodo de combustión. El paso temporal
predeterminado es `0.005 s`.

La masa disminuye según el empuje y el impulso específico hasta alcanzar la
masa seca; no se modelan sustentación ni cambios de empuje por presión
atmosférica. La resistencia aerodinámica usa valores genéricos de `Cd` y área,
y supone aire en calma que rota con la Tierra. La temperatura de la punta es
una estimación simplificada basada en propiedades representativas, no medidas
de una estructura concreta. Los parámetros y supuestos todavía deben
verificarse. Por ello, los resultados son ilustrativos y no deben interpretarse
como una predicción validada ni como una reproducción confirmada de un cohete
real.

## 5. Visualizaciones y datos

Las gráficas temporales muestran las magnitudes disponibles en el CSV. La vista
3D representa la posición ECEF respecto al elipsoide terrestre; las demás
gráficas incluyen altitud, distancia recorrida, velocidad, aceleración, empuje,
masa, propelente, gravedad, arrastre y temperatura estimada de la punta.

El generador exporta un CSV de estados en
`media/flight_analysis/trajectory_data.csv`; no se generan tablas de una base
de datos. Cada fila es un instante de la simulación. El esquema completo de sus
36 columnas, agrupadas por magnitud y con unidades, está documentado en el
README. Incluye tiempo, recorrido, coordenadas geodésicas y ECEF, velocidad,
empuje, masa y propelente, atmósfera, arrastre, estimación térmica, aceleración
y gravedad.

El renderizador produce imágenes de empuje, masa, propelente consumido,
aceleración, velocidad, gravedad, altitud, altitud frente a distancia
elipsoidal, distancia elipsoidal, arrastre, temperatura de la punta y
trayectoria 3D. Los resultados se guardan bajo
`media/flight_analysis/graficas/`. `media/` está excluida de Git, por lo que
los resultados se regeneran localmente con los comandos del README.

## 6. Ejecución

Desde la raíz del repositorio y con las dependencias disponibles en `.venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_generator
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m Simulator.Simulation.flight_data_graphs
```

El segundo comando vuelve a generar el CSV antes de renderizar las imágenes.

## 7. Próximos pasos

Para consolidar el proyecto, falta documentar y verificar las fuentes de los
parámetros, contrastar los resultados con datos de referencia y evaluar las
limitaciones de los modelos aerodinámico y térmico. La implementación y estos
valores siguen en desarrollo.
