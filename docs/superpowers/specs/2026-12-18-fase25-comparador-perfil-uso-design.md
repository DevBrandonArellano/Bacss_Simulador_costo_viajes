# Fase 25 — Comparador avanzado por perfil de uso (ciudad/carretera)

Fecha: 2026-12-18 · Estado: aprobado por el usuario

## Intención

Que la comparación de un viaje entre vehículos refleje cómo se va a usar cada vehículo en
ese viaje: un vehículo que rinde bien en carretera pero mal en ciudad no debe ganar un viaje
urbano. Hoy el comparador ignora el escenario (`VehicleConsumption.scenario`) y usa "el último
consumo cargado" de la fuente elegida (`apps/vehicles/services.py::resolve_consumption`), así
que el resultado depende del orden de carga de datos.

## Objetivos

- El usuario indica, por viaje, un **perfil de uso** como reparto `% ciudad / % carretera`.
- Cada vehículo se calcula con sus consumos urbano y de carretera (de la fuente elegida),
  **ponderados por distancia**: `combustible = km_ciudad / rendimiento_urbano + km_carretera / rendimiento_carretera`.
- Si falta el consumo de un escenario, se usa como respaldo el Mixto, luego el sin
  escenario y por último el del otro escenario, y el resultado **lo informa** ("Usó consumo mixto en lugar de carretera"). No da error
  salvo que no exista ningún consumo de esa fuente (igual que hoy).
- El viaje guardado conserva el perfil usado y el consumo efectivamente aplicado (snapshot,
  sección 11): el costo histórico nunca cambia.
- Sin perfil ("Sin especificar"), el resolutor prefiere Mixto → sin escenario → el más
  reciente de cualquier escenario, en vez de "el último cargado".

## No-objetivos

- Detectar automáticamente el reparto ciudad/carretera desde una ruta (eso es Fase 24).
- Perfil de uso en proyecciones, punto de equilibrio o escenarios de `analytics` (siguen
  usando el resolutor sin perfil; sí heredan la nueva preferencia Mixto → sin escenario).
- Más de dos tramos (p. ej. "autopista vs. carretera secundaria").

## Anti-objetivos

- Que un viaje existente cambie de costo al migrar.
- Que el consumo personalizado (custom) se pondere: un consumo custom es explícito y se usa tal cual.

## Restricciones

- El motor (`backend/engine/`) sigue siendo puro (Decimal, sin Django). La ponderación vive en
  el motor, con tests en `tests/engine/`.
- Unidades distintas entre lecturas (km/L vs L/100km) se normalizan con `engine/conversions.py`.
- Lógica de resolución de consumo en un solo lugar (`apps/vehicles/services.py`).

## Enfoques considerados

1. **Un solo tipo por viaje (Urbano/Carretera/Mixto).** Simple, pero irreal para viajes
   mixtos.
2. **Reparto en % ciudad/carretera con ponderación por distancia** — *elegido*. Más realista,
   reutiliza los datos ya existentes, solo agrega un deslizador en la UI.
3. **Tramos explícitos (lista de segmentos km+tipo).** Máxima precisión, pero UI pesada y
   solapa con Fase 24.

## Diseño

**Motor:** función nueva (p. ej. `engine/usage_profile.py::blend_consumption`) que recibe
`city_share` (0–100), consumo urbano y de carretera (`ConsumptionRate`) y devuelve un
`ConsumptionRate` efectivo en km/unidad, equivalente exacto a la ponderación por distancia
(media armónica ponderada de rendimientos). Casos borde: 0 % o 100 % → el consumo del único
escenario usado.

**Resolución (backend):** `resolve_consumption(vehicle, spec, city_share=None)`:
- custom → igual que hoy.
- `city_share is None` → preferencia mixed → "" → cualquiera (más reciente).
- con `city_share` → busca urban y highway de la fuente; cada faltante cae a mixed → "".
  Si 0 % o 100 %, solo se necesita el escenario usado. Devuelve además una nota legible de
  respaldo (vacía si no hubo respaldo).

**Modelo/API:**
- `Trip.city_share_percent` (entero 0–100, nullable; null = sin especificar).
- `TripVehicleResult.consumption_note` (texto, blank): nota de respaldo. `consumption_value`/
  `consumption_unit` guardan el consumo **efectivo** aplicado.
- `TripCreateSerializer` acepta `city_share_percent` opcional; `duplicate` lo copia del original.
- Migración aditiva: viajes existentes quedan con null y nota vacía.

**Frontend (`CalculatorPage.tsx`):** control "Perfil de uso" con opción "Sin especificar" y
un deslizador `% ciudad` (carretera = 100 − ciudad). Resultados muestran la nota de respaldo
por vehículo cuando existe; el detalle/listado de viajes muestra el perfil usado.

## Decisiones del implementador (mías, revisables)

- Nombre del campo `city_share_percent` y granularidad entera (1 %).
- El deslizador va en pasos de 5 % para facilitar el uso; el API acepta cualquier entero 0–100.
- La exportación CSV/Excel incluye una columna "% ciudad".
