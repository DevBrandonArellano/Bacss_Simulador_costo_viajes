# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [Sin publicar]

### Agregado

- **Nueva interfaz alineada con Bacss Citas**: barra lateral con íconos (colapsable) y barra superior,
  modo claro/oscuro/sistema, tipografía Inter, login y registro con panel de presentación (el login
  ahora enlaza a "Crear cuenta"), dashboard con tarjetas de indicadores y calculadora con el resultado
  al lado del formulario. Solo cambia la presentación: la lógica y la API son las mismas.
- **Comparador por perfil de uso (ciudad/carretera)**: al calcular un viaje se puede indicar qué
  porcentaje del recorrido es en ciudad y cuánto en carretera. Cada vehículo se calcula con su consumo
  urbano y de carretera ponderados por distancia, así un vehículo que rinde bien en carretera pero mal en
  ciudad ya no gana un viaje urbano. Si a un vehículo le falta uno de esos consumos se usa el mixto o el
  general y el resultado lo indica. El perfil se guarda con el viaje, se conserva al duplicarlo y aparece
  en la exportación CSV/Excel.
- **Simulador de escenarios optimista/normal/pesimista**: permite proyectar el gasto mensual de un
  vehículo bajo tres escenarios que varían el precio de combustible, el consumo y el costo de
  mantenimiento, para ver un rango de resultados en vez de un único número. Backend vía
  `POST /api/analytics/scenarios/`; pantalla nueva en `/analysis` (sección "Rango de escenarios") con
  formulario y tabla comparativa de los tres escenarios.
- **Capa de abstracción para proveedores de rutas/mapas**: preparación interna para poder conectar en el
  futuro un servicio externo (OpenStreetMap, Mapbox, Google Maps) que sugiera la distancia de un viaje
  automáticamente. No cambia el comportamiento actual de la aplicación — el usuario sigue ingresando la
  distancia manualmente en todos los casos; esta pieza todavía no está conectada a la creación de viajes.
- **Soporte para vehículos eléctricos e híbridos**: al dar de alta un vehículo ahora se elige su tipo de
  energía (combustión, eléctrico o híbrido) y la app pide las unidades de consumo correctas para ese tipo
  (km/kWh o kWh/100km en vez de km/L o L/100km); un híbrido puede registrar ambos. El consumo real que la
  app calcula automáticamente a partir de las cargas registradas también usa ahora la unidad correcta para
  un vehículo eléctrico — antes se mostraba siempre en km/L, incluso para un eléctrico.

### Corregido

- El comparador ignoraba si un consumo registrado era urbano, de carretera o mixto y usaba simplemente el
  último que se había cargado, por lo que el costo de un viaje dependía del orden de carga. Ahora, sin
  perfil de uso, se prefiere el consumo mixto o el general.
- El consumo real calculado automáticamente para un vehículo eléctrico se mostraba en km/L (unidad de
  combustible líquido) en vez de km/kWh — corregido junto con el soporte de vehículos eléctricos/híbridos.

### Notas conocidas

- Se detectó una falla en un test preexistente de mantenimiento (`test_maintenance_cost_per_km_from_two_records`)
  al correr la suite contra SQLite en lugar de Postgres. **No es un bug de la aplicación ni se originó en
  este ciclo de trabajo**: es una diferencia de formato de números decimales entre las dos bases de datos
  (SQLite devuelve `"5000"`, Postgres devuelve `"5000.0"`). Se documenta aquí para que no se confunda con
  una regresión real; ver `docs/ROADMAP.md` para el detalle técnico y el workaround de tests sin Postgres.
- La pantalla de "Rango de escenarios" se validó con `tsc`, `vite build`, `oxlint` y un smoke test
  end-to-end del contrato de datos (backend real + `vite dev`, mismo proxy que usa el navegador), pero
  **no** con una verificación visual en navegador — la extensión de Chrome no estaba disponible en esa
  sesión. Pendiente confirmar que la tabla se ve y se comporta bien en un navegador real.
- Lo mismo aplica a las pantallas nuevas de vehículos eléctricos/híbridos (alta de vehículo, gestión de
  consumo oficial): validadas con `tsc`, `vite build` y `oxlint`, sin verificación visual en navegador
  real todavía.
