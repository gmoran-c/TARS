# Memoria provisional: simulación 3D de la trayectoria de un cohete

**Fecha:** 28 de noviembre de 2026  
**Estado:** Provisional; parámetros y modelo físico pendientes de consolidación.

## 1. Objetivo

El proyecto simula la trayectoria de un cohete durante la fase propulsada y el vuelo posterior. La posición se integra en tres dimensiones respecto a la Tierra, representada mediante un elipsoide, y la gravedad se actualiza en cada paso temporal. La animación presenta la trayectoria como una parábola 3D local, sin dibujar el globo, y muestra el tiempo, la altitud, la latitud y la longitud.

## 2. Modelo terrestre y coordenadas

La superficie terrestre se representa mediante un elipsoide WGS84 con radio ecuatorial de **6.378.137 m** y radio polar configurado en **6.356.752 m** (redondeado). La integración emplea coordenadas cartesianas ECEF; las conversiones entre ECEF y coordenadas geodésicas permiten obtener latitud, longitud y altura elipsoidal en cada instante.

La gravedad se calcula con la fórmula de gravedad normal existente, depen
diente de la latitud, y una corrección por altura. Su dirección se aproxima mediante la normal local al elipsoide. También se incorpora el término de Coriolis asociado a la rotación terrestre.

## 3. Empuje, masa e integración

El empuje usa un perfil temporal con subida suave, tramo principal y apagado progresivo. La aceleración debida al motor se obtiene como empuje dividido por masa; la gravedad se aplica como aceleración.

La integración utiliza pasos temporales configurables. El valor predeterminado actual es `0.005 s`. La actualización de velocidad y posición corresponde a un esquema Euler semiimplícito. La simulación detecta el impacto y termina la trayectoria al alcanzar de nuevo la superficie.

La resistencia aerodinámica se calcula con `F_d = 0.5 × ρ(h) × Cd × A × v²`, en sentido opuesto a la velocidad relativa respecto al aire. La densidad `ρ(h)` usa capas de la Atmósfera Estándar Internacional hasta 84,852 km y una extrapolación exponencial por encima. El área frontal se obtiene del diámetro configurable mediante `A = π × D² / 4`; el valor actual configurado es `D = 3,7 m`, que da un área aproximada de `10,75 m²`. El coeficiente de arrastre predeterminado es `Cd = 0.447`. Estos valores deben confirmarse para el cohete representado. Se supone aire en calma que rota con la Tierra; no se modelan vientos.

## 4. Parámetros actuales y discrepancias

La clase `Rocket` tiene como valores predeterminados un empuje máximo de **7.600.000 N**, un tiempo de combustión de **162 s**, una subida de **1 s** y un apagado de **2 s**. Ambos generadores leen ahora la misma configuración desde `Python/simulation_config.py`: masa **549.000 kg**, latitud **37,1°**, longitud **−6,7°**, azimut **90°**, variación angular **1°**, altitud inicial **0 m** y hasta **1.000 s** de vuelo posterior al apagado. También usan el mismo paso temporal predeterminado y la misma configuración del objeto `Rocket`.

Además, el modelo mantiene la masa constante durante el vuelo y no calcula consumo de combustible, sustentación ni cambios de empuje por presión atmosférica. La resistencia del aire depende de valores genéricos de `Cd` y área, no de datos confirmados del vehículo. Por ello, los resultados actuales son ilustrativos y no deben interpretarse como una predicción validada de un cohete real ni como una reproducción confirmada del MIURA 1.

## 5. Visualizaciones y datos

La animación representa el desplazamiento relativo al lugar de lanzamiento en ejes **Este, Norte y Altitud**, diferenciando el tramo con motor encendido del vuelo balístico. La trayectoria física se sigue calculando en ECEF con gravedad basada en el elipsoide; el globo simplemente no se dibuja en esta vista. Los rangos de cada eje se ajustan por separado para que la parábola sea visible, por lo que la proporción visual entre ejes no es uniforme.

El generador de gráficas exporta imágenes de aceleración, velocidad, variación de gravedad y trayectoria 3D, además de un CSV con los estados simulados, incluida la densidad atmosférica y la fuerza y aceleración de arrastre.

Los archivos generados se guardan bajo `media/test 1/`. `Python/executable.py` está ignorado por Git en la configuración local actual.

## 6. Comandos de renderización

_Apartado reservado para incorporar los comandos de renderización._

## 7. Próximos pasos

Para aumentar el realismo físico, habría que incorporar consumo de masa y documentar las fuentes de los parámetros del vehículo.
