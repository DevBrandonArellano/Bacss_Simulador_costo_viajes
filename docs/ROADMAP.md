# Roadmap — Plataforma de Análisis de Costos de Viajes, Vehículos y Movilidad

> Spec completo: ver mensaje original del usuario (documento de 102 secciones, 2026-08-16). Este roadmap traduce ese documento a fases verificables contra el estado real del código.

**Estado del código verificado el 2026-08-16** (no es un plan especulativo — cada ítem "Hecho" fue confirmado leyendo modelos, urls, services y tests reales; "Motor listo / no expuesto" significa que la función matemática existe en `backend/engine/` con tests pero ningún endpoint ni vista la usa todavía).

## Arquitectura actual (confirmada)

- **Backend:** Django + DRF, apps separadas por dominio bajo `backend/apps/`: `accounts`, `vehicles`, `fuel`, `trips`, `analytics`, y los stubs vacíos `comparisons`, `maintenance`, `ownership`, `reports`, `integrations`, `costs`, `core` (existen como apps Django registradas, sin modelos aún — carpetas reservadas, no basura).
- **Motor matemático:** `backend/engine/` — `conversions.py`, `fuel.py`, `precision.py` (Decimal, no floats — cumple sección 76), `trip.py`, `comparison.py`, `projection.py`, `breakeven.py`, `types.py`. Independiente de Django, con tests en `backend/tests/engine/`.
- **Frontend:** React + TS + Vite, `chart.js`/`react-chartjs-2` para gráficos. Páginas: `HomePage`, `LoginPage`, `RegisterPage`, `DashboardPage`, `CalculatorPage`, `TripsListPage`, `VehiclesPage`, `VehicleOwnershipPage`, `VehicleConsumptionPage`, `FuelLogsPage`, `FuelPricesPage`, `AnalysisPage`.
- **Infra:** `docker-compose.yml` (db/backend/frontend/nginx), Postgres 16.

## Cómo correr los tests del backend sin Postgres/WSL

Docker Desktop en esta máquina no puede levantar Postgres porque WSL no tiene ninguna distribución
instalada (`wsl -l -v` → "no installed distributions"; requiere `wsl --install` + reinicio, pendiente de
decidir con el usuario). Mientras eso no se resuelva, hay un workaround verificado (sesión 2026-08-19):

```bash
cd backend
DATABASE_URL="sqlite:///:memory:" pytest        # Windows: $env:DATABASE_URL="sqlite:///:memory:"; pytest
```

Esto corre **toda** la suite (motor + apps con DB), no solo `tests/engine/` (que de por sí no necesita
ninguna base de datos y siempre corre con `pytest tests/engine`). Estado verificado: 167/168 tests pasan;
la única falla es preexistente y no bloqueante — ver nota en "Sesión 2026-08-19" más abajo. **Limitación:**
SQLite no es Postgres — no valida constraints/índices/tipos específicos de Postgres, así que antes de un
release real sigue haciendo falta una corrida contra Postgres de verdad (`docker compose up` una vez WSL
esté instalado). Sirve como red de seguridad rápida durante desarrollo, no como reemplazo de CI/QA.

## Mapeo de fases del documento original → estado

| Fase (doc) | Contenido | Estado |
|---|---|---|
| 1 | Arquitectura | ✅ Hecho |
| 2 | Motor matemático | ✅ Hecho (`engine/`) |
| 3 | Tests matemáticos | ✅ Hecho (`tests/engine/`) |
| 4 | Proyecto Django | ✅ Hecho |
| 5 | Usuarios | ✅ Hecho (`accounts.User`, `UserPreference`, auth) |
| 6 | Vehículos | ✅ Hecho (`vehicles.Vehicle`, `VehicleType`) |
| 7 | Combustibles | ✅ Hecho (`fuel.FuelType`) |
| 8 | Precios históricos | ✅ Hecho (`fuel.FuelPrice` con histórico) |
| 9 | Viajes | ✅ Hecho (`trips.Trip`) |
| 10 | Calculadora | ✅ Hecho (`CalculatorPage.tsx` + `engine/trip.py`) |
| 11 | Comparador | ✅ Hecho (`TripVehicleResult`, `engine/comparison.py`) |
| 12 | Dashboard | ✅ Hecho (`analytics` app: `DashboardView`) |
| 13 | Gráficos | ✅ Hecho (`chartSetup.ts`, dashboard) |
| 14 | Historial | ✅ Hecho (`TripsListPage.tsx`) |
| 15 | Cargas de combustible | ✅ Hecho (`fuel.FuelLog` — feature de ayer) |
| 16 | Consumo real | ✅ Hecho (`VehicleConsumption.is_computed`, recompute desde `FuelLog`) |
| 17 | Peajes | ✅ Hecho (`costs.TripAdditionalCost`, category=toll) |
| 18 | Parqueaderos | ✅ Hecho (`costs.TripAdditionalCost`, category=parking) |
| 19 | Mantenimiento | ✅ Hecho (app `maintenance`: `MaintenanceType`, `MaintenanceRecord`, cost/km real) |
| 20 | Costo total por km | ✅ Hecho — `Trip.direct_cost` (combustible+peajes+parqueadero) y `vehicle-tco` (todas las categorías) |
| 21 | Proyecciones (mensual/anual) | ✅ Hecho — expuesto en `POST /api/analytics/projection/` |
| 22 | Escenarios (conservador/normal/optimista) | ✅ Hecho — motor (`engine/scenarios.py`) + `POST /api/analytics/scenarios/` + `ScenarioForm` en `AnalysisPage.tsx` |
| 23 | Punto de equilibrio | ✅ Hecho — expuesto en `POST /api/analytics/breakeven/` |
| 24 | Mapas / rutas | 🟡 Capa de abstracción `RouteProvider` lista y probada (`apps/integrations/route_providers.py`); sin proveedor real (OSM/Mapbox/Google) ni conexión a la creación de viajes — sigue siendo 100% entrada manual |
| 25 | Comparador avanzado (perfil de uso, ciudad/carretera) | ⬜ No iniciado |
| 26 | TCO (costo total de propiedad) | ✅ Hecho (app `ownership`: `Insurance`, `Tax`, `DepreciationRecord` + `GET /api/vehicles/<id>/tco/?annual_km=`) |
| 27 | Vehículos eléctricos/híbridos | ✅ Hecho — `FuelType.energy_type` (ya existía) expuesto en el flujo de creación/gestión de consumo del vehículo; `km_per_kwh`/`kwh_per_100km` seleccionables con claridad |
| 28 | Exportaciones (CSV/Excel/PDF) | ⬜ No iniciado (app `reports` es stub vacío) |
| 29 | Optimización | ⬜ No iniciado |
| 30 | Producción | 🟡 Parcial (`docker-compose.yml`, `Dockerfile`, `nginx/` existen; falta HTTPS, backups, revisión de seguridad) |

### Sesión 2026-08-16 — trabajo agregado

Se implementó backend completo (modelos, serializers, views, urls, migraciones, tests) para:
- `apps/vehicles/services.py`: `resolve_fuel_profile` — resolución compartida de consumo+precio, extraída de `trips/services.py` para eliminar duplicación (ahora la usan `trips`, `analytics` y `ownership`).
- `analytics`: `POST /api/analytics/projection/` y `POST /api/analytics/breakeven/` (conectan `engine/projection.py` y `engine/breakeven.py`, antes huérfanos).
- `costs`: `TripAdditionalCost` (peajes/parqueadero/otros) anidado bajo `/api/trips/<id>/costs/`; `Trip.direct_cost` en el serializer.
- `maintenance`: catálogo `MaintenanceType` (sembrado por migración) + `MaintenanceRecord` anidado bajo `/api/vehicles/<id>/maintenance-records/`; `GET /api/vehicles/<id>/maintenance-cost-per-km/`.
- `ownership`: `Insurance`, `Tax`, `DepreciationRecord` anidados bajo vehículo; `GET /api/vehicles/<id>/tco/?annual_km=` combina combustible+mantenimiento+seguro+impuestos+depreciación en un costo/km único con desglose.

Validado con `python manage.py check` y `makemigrations --check --dry-run` (sin errores).

**Frontend** (mismo día): páginas y llamadas API para consumir todo lo anterior —
- `TripsListPage`: sección expandible por viaje para agregar/eliminar peajes/parqueadero y ver `direct_cost`.
- `VehicleOwnershipPage` (`/vehicles/:id/ownership`): mantenimiento (con costo/km real), seguros, impuestos y calculadora de TCO.
- `AnalysisPage` (`/analysis`): formularios de proyección mensual/anual y punto de equilibrio de compra.
- Nuevos módulos `api/costs.ts`, `api/maintenance.ts`, `api/ownership.ts`, y `api/analytics.ts` extendido con `getProjection`/`getBreakEven`.

Validado con `tsc -b` (typecheck limpio), `vite build` (build de producción exitoso) y `oxlint` (sin warnings nuevos).

**Pendiente / bloqueado:** Docker Desktop en esta máquina no puede levantar el motor porque WSL no tiene ninguna distribución instalada (`wsl -l -v` → "no installed distributions"). Sin eso no hay Postgres, y sin Postgres no se puede correr la suite de tests del backend (`pytest`) ni levantar el stack completo (`docker-compose up`). Se decidió posponer esto para el levantamiento final — requiere `wsl --install` (PowerShell elevado + reinicio) o una alternativa de Postgres local, a decidir con el usuario.

### Sesión 2026-08-16 (continuación) — Calidad del frontend según ISO/IEC 25010

El usuario pidió que el frontend cumpla con ISO/IEC 25010 (modelo de calidad de software: 8 características). Se optó por mejoras de código reales, no solo un documento de trazabilidad. Trabajo hecho, mapeado a las características que aplican:

**Fiabilidad (reliability)**
- `src/components/ErrorBoundary.tsx`: captura errores de render en cualquier página para que un fallo puntual no tumbe toda la app con una pantalla en blanco. Envuelve `<App />` en `main.tsx`.
- `src/api/errors.ts` (`getErrorMessage`): extrae el mensaje real de un error de DRF (`detail`, `non_field_errors`, error por campo) en vez de mostrar siempre el mismo texto genérico; distingue además un fallo de red ("no se pudo conectar") de un error de validación.
- Se corrigieron **handlers sin manejo de errores** que fallaban silenciosamente (unhandled promise rejection, sin feedback al usuario): `TripsListPage` (eliminar/duplicar/editar/costos), `VehiclesPage` (eliminar), `FuelLogsPage` (eliminar), `VehicleOwnershipPage` (los 6 handlers de mantenimiento/seguro/impuestos). Todos ahora capturan el error, lo muestran con `role="alert"` y, cuando aplica, ofrecen un botón "Reintentar".
- Se corrigió un bug real en `DashboardPage`: si la carga fallaba, la página se quedaba mostrando "Cargando..." para siempre (la condición era `loading || !summary`, y `loading` se ponía en `false` en el `finally` sin nunca setear `summary`). Ahora distingue error de carga vacía.

**Seguridad (security)**
- `src/api/client.ts`: interceptor de respuesta que detecta un `401` a mitad de sesión (cookie expirada/revocada) y dispara un evento (`SESSION_EXPIRED_EVENT`); excluye explícitamente el propio login y el chequeo `/auth/me/` de arranque, que son 401 esperados. `AuthContext` escucha el evento y limpia el usuario, lo que fuerza el redirect a `/login` vía `ProtectedRoute` — antes, una sesión expirada dejaba la UI mostrando datos viejos con cada acción fallando en silencio.

**Usabilidad (usability)**
- `index.html`: `lang="en"` → `lang="es"` (el idioma real de la app — importante para lectores de pantalla), `<title>` y `<meta name="description">` descriptivos en vez del `frontend` por defecto de Vite.
- `aria-live="polite"` en todos los estados "Cargando...", `aria-busy` en formularios mientras envían, `aria-expanded` en el toggle de costos de viaje.
- Mensajes de error específicos (ver `getErrorMessage` arriba) en vez de un string genérico igual para cualquier fallo.
- CSS real para toda la app (antes no había ninguno — cada página usaba elementos HTML sin estilo alguno, heredado 1:1 del boilerplate de Vite): formularios, botones, inputs, listas, mensajes de error, con foco visible (`:focus-visible`) y soporte de tema claro/oscuro ya existente en los tokens (`prefers-color-scheme`).

**Portabilidad / Compatibilidad (portability)**
- El nuevo CSS es responsive: contenedor con `max-width` fluido, formularios que no exceden el ancho de pantalla, breakpoint a 640px heredado del tema base.

**Rendimiento (performance efficiency)**
- Code-splitting por ruta en `App.tsx` (`React.lazy` + `Suspense`): el bundle inicial bajó de **492 KB a 285 KB** (gzip 161→93 KB). El mayor beneficio es que `chart.js`/`react-chartjs-2` (185 KB) ahora solo se descargan al entrar al Dashboard, no en cada visita.

**Mantenibilidad (maintainability)**
- Se eliminó `src/App.css` — era CSS muerto del boilerplate de Vite (`.hero`, `#next-steps`, etc.) que ningún componente de la app importaba ni usaba; se verificó con grep antes de borrar.
- `getErrorMessage` centraliza la extracción de errores de API en un solo lugar en vez de repetir lógica ad-hoc por página.

**Validado con:** `tsc -b` (typecheck limpio), `vite build` (build de producción exitoso, tamaños arriba), `oxlint` (sin warnings nuevos — solo el warning preexistente de `AuthContext.tsx` no relacionado).

**No cubierto en esta sesión** (para no sobre-prometer sobre "cumple ISO 25010"): auditoría formal WCAG/axe-core, tests automatizados de UI (unitarios o e2e — el proyecto no tiene ningún framework de testing frontend instalado todavía), internacionalización real (la app está hard-codeada en español, sección 87 del documento original la deja como futura), y pruebas de compatibilidad cross-browser manuales.

### Sesión 2026-08-19 — Fase 22 (Escenarios) y Fase 24 (RouteProvider)

Docker/Postgres real sigue sin estar disponible en esta máquina (falta WSL). Se investigó una alternativa
local: `DATABASE_URL=sqlite:///:memory: pytest` corre contra SQLite en vez de Postgres. Con eso se pudo
ejecutar **toda** la suite (147 tests previos + 21 nuevos = 168), no solo `tests/engine/`: 167 pasan, 1
falla por una diferencia de formato de `Decimal` entre SQLite y Postgres en un test *preexistente* de
`maintenance` (`"5000" != "5000.0"`, no relacionado con este trabajo). No sustituye una corrida real contra
Postgres (constraints, tipos e índices específicos de Postgres no se validan), pero da bastante más
confianza que solo `tests/engine/`.

**Fase 22 — Escenarios (sección 57-58):**
- `engine/scenarios.py`: `calculate_scenario_variant`/`calculate_scenario_range`, puro (sin Django), con
  `ScenarioFactors` (multiplicadores de consumo de combustible, precio de combustible y mantenimiento) y
  tres presets `OPTIMISTIC_FACTORS`/`NORMAL_FACTORS`/`PESSIMISTIC_FACTORS`. El multiplicador se aplica al
  combustible *requerido* (no al valor crudo de consumo) para no depender de si la unidad es km/L o
  L/100km. 8 tests en `tests/engine/test_scenarios.py`, corridos sin DB.
- Expuesto en `POST /api/analytics/scenarios/` (`ScenarioView` + `ScenarioRequestSerializer`, reutiliza el
  mismo patrón que `projection`/`breakeven`): acepta los mismos inputs de distancia que `/projection/`, más
  `maintenance_cost_per_km` opcional (si se omite, usa el costo/km real calculado del vehículo —
  `apps/maintenance/services.maintenance_cost_per_km` — o 0 si no tiene historial). 5 tests de API en
  `tests/apps/analytics/test_scenarios.py`, verificados contra SQLite.
- **Frontend (sesión 2026-08-21):** `ScenarioForm` en `AnalysisPage.tsx` (`/analysis`), mismo patrón que
  `ProjectionForm`/`BreakEvenForm` — vehículo, distancia de ida, ida/vuelta, veces al mes, más un campo
  opcional de costo de mantenimiento/km. Resultado en tabla comparando combustible/mantenimiento/total
  para los tres escenarios. `api/analytics.ts` (`getScenarios`) y tipos nuevos en `api/types.ts`
  (`ScenarioInputPayload`, `ScenarioVariant`, `ScenarioResult`). Validado con `tsc -b`, `vite build`,
  `oxlint` (sin warnings nuevos) y con un smoke test end-to-end real: backend + `vite dev` levantados
  contra una base SQLite descartable, login por sesión+CSRF y `POST /analytics/scenarios/` a través del
  mismo proxy `:5173/api → :8000` que usa el navegador, confirmando que la respuesta coincide exactamente
  con lo que consume la UI. **No verificado:** el render visual en un navegador real — la extensión de
  Chrome no estaba conectada en esa sesión, así que el contrato de datos quedó probado pero no la
  presentación (tabla, estilos, accesibilidad).

**Fase 24 — Capa de abstracción de mapas (secciones 64-68):**
- `apps/integrations/route_providers.py`: interfaz abstracta `RouteProvider` (Strategy) con
  `is_available()`/`get_route()`, dataclass `RouteResult`, e implementación `ManualRouteProvider` — el
  comportamiento actual (el usuario escribe `one_way_km`), siempre disponible, sin dependencia externa.
  `get_route_provider()` es el único punto donde se elegiría un proveedor real en el futuro. Sin modelos
  Django (no lo necesita); 8 tests en `tests/apps/integrations/test_route_provider.py` corridos **sin
  Postgres** (sin `pytest.mark.django_db`, a propósito — la abstracción no depende de la DB).
- **Pendiente:** ningún proveedor real (OpenStreetMap/Mapbox/Google) implementado — no se pidió para esta
  fase — y la capa todavía no está conectada a `apps/trips` (la creación de viajes no llama a
  `get_route_provider()` en ningún punto; seguir siendo 100% manual). Eso queda para cuando se decida
  integrar un proveedor real.

### Sesión 2026-08-24 — Fase 27 (Vehículos eléctricos/híbridos)

**Hallazgo inicial (backend):** al investigar si `FuelType`/`Vehicle` necesitaban un campo nuevo para
distinguir eléctrico/híbrido de combustión, resultó que **ya existía y ya estaba sembrado por
migración**: `FuelType.energy_type` (`liquid`/`electric`/`hybrid`, `apps/fuel/models.py`) con los
catálogos `hibrido`/`electricidad` creados en `apps/fuel/migrations/0002_seed_fuel_types.py`. El motor
(`engine/types.py::ConsumptionUnit.KM_PER_KWH`/`KWH_PER_100KM`) y `VehicleConsumption.UNIT_CHOICES`
también ya los soportaban. **No hizo falta ninguna migración** — se confirmó con
`python manage.py makemigrations --check --dry-run` (sin cambios) y `python manage.py check` (sin
errores), ambos con `DATABASE_URL="sqlite:///:memory:"`.

**Bug real encontrado y corregido (backend, con TDD):** `apps/fuel/services.py::recompute_real_consumption`
etiquetaba *siempre* el consumo real auto-calculado desde `FuelLog` como `km_per_liter`, sin mirar el
`energy_type` del vehículo — un vehículo eléctrico que registrara sus cargas (reutilizando
`liters`/`price_per_liter` como kWh/precio por kWh, ver decisión de diseño abajo) habría terminado con
un consumo real mal etiquetado (`km_per_liter` en vez de `km_per_kwh`), rompiendo cualquier cálculo
downstream que confíe en la unidad. Se agregaron primero los tests que fallaban
(`test_real_consumption_uses_kwh_unit_for_electric_vehicle`,
`test_real_consumption_uses_liter_unit_for_hybrid_vehicle` en `tests/apps/fuel/test_fuel_logs.py`), se
confirmó el fallo, y luego se implementó `_real_consumption_unit(vehicle)` para elegir `km_per_kwh` solo
cuando `fuel_type.energy_type == "electric"`.

**Decisión de diseño (no especificada en el roadmap):** un híbrido no enchufable sigue cargando
combustible líquido, así que su consumo real auto-calculado se queda en `km_per_liter` — igual que un
vehículo de combustión. Se mantuvo así también en el frontend (`FuelLogsPage` no le cambia las etiquetas
"Litros"/"Tanque lleno" a un híbrido) y se documentó con un aviso en pantalla + link a "Consumo" para
quien tenga un híbrido enchufable y quiera registrar manualmente su lado eléctrico como una entrada de
consumo separada (`VehicleConsumption` admite múltiples entradas por vehículo, con fuente/escenario/unidad
independientes — no hizo falta ningún cambio de modelo para esto). `FuelLog.liters`/`price_per_liter` **no
se renombraron ni se migraron** — para un vehículo eléctrico se reutilizan tal cual para representar
kWh/precio por kWh, solo relabeladas en la UI ("kWh cargados", "Precio por kWh", "Carga completa (100%)"
en vez de "Tanque lleno"); cambiar el esquema para generalizar "litros" a "cantidad" habría sido una
migración más invasiva sin necesidad real, dado que el campo ya es un `DecimalField` genérico.

**Frontend — hallazgo previo:** no existía **ningún** flujo de UI para crear/editar entradas de
`VehicleConsumption` (ni oficiales ni de ningún tipo) — `VehiclesPage` solo creaba el vehículo
(nombre/marca/modelo/combustible/tipo) y la única vía para registrar consumo era la API directa. Sin esto,
"exponer con claridad" las unidades eléctricas no tenía dónde vivir, así que se construyó el flujo
completo, no solo el selector de unidad:

- `frontend/src/features/vehicles/consumptionUnits.ts` (nuevo): módulo compartido que mapea
  `FuelType.energy_type` → los grupos de unidades de consumo que tiene sentido ofrecer
  (`liquid` → km/L, L/100km, mpg · `electric` → km/kWh, kWh/100km · `hybrid` → ambos grupos, con
  `<optgroup>` separados, porque un híbrido enchufable puede querer registrar los dos lados), más
  `CONSUMPTION_UNIT_LABELS`, `defaultConsumptionUnit`, `isElectric`, `findFuelType`. Un solo lugar para
  que `VehiclesPage`, `VehicleConsumptionPage` y `FuelLogsPage` usen exactamente la misma lógica (sin
  duplicar el mapeo por página).
- `frontend/src/api/vehicleConsumption.ts` (nuevo): `listVehicleConsumptions`/`createVehicleConsumption`/
  `deleteVehicleConsumption` contra `/vehicles/<id>/consumptions/`, que ya existía en el backend
  (`apps/vehicles/urls.py`) pero no tenía ningún cliente en el frontend. Tipo `VehicleConsumptionPayload`
  agregado a `api/types.ts`.
- `VehiclesPage.tsx`: el formulario "Agregar vehículo" ahora incluye un bloque "Consumo oficial
  (opcional)" — al elegir el combustible, el selector de unidad se resetea automáticamente al primer valor
  sensato para ese `energy_type` (p. ej. cambiar a "Electricidad" salta a km/kWh en vez de dejar un km/L
  heredado), con un mensaje contextual explicando por qué. Si se llena un valor, se crea el vehículo y
  luego su entrada de consumo oficial en una segunda llamada (si esta segunda falla, se avisa por separado
  sin dar a entender que el vehículo no se creó). La lista de vehículos ahora muestra una insignia
  "Eléctrico"/"Híbrido" (`.energy-badge` en `index.css`, reutiliza los tokens de acento claro/oscuro ya
  definidos) y un link nuevo "Consumo" por vehículo.
- `VehicleConsumptionPage.tsx` (nuevo, ruta `/vehicles/:vehicleId/consumption` registrada en `App.tsx` con
  `React.lazy` igual que las demás páginas de vehículo): gestión completa de las entradas de
  `VehicleConsumption` de un vehículo — listar, crear (fuente oficial/real/personalizado, escenario
  urbano/carretera/mixto opcional, unidad agrupada por `energy_type` del vehículo, valor) y eliminar.
  Mismo patrón que `VehicleOwnershipPage.tsx` (carga con `Promise.all`, `loadError` con botón
  "Reintentar", `actionError` para fallos de acción, `aria-live`/`aria-busy`, `getErrorMessage`).
- `FuelLogsPage.tsx`: ahora carga también el catálogo de tipos de combustible para resolver el
  `energy_type` del vehículo. Para un vehículo eléctrico, relabela el formulario e historial
  ("Cargas de electricidad", "kWh cargados", "Precio por kWh", "Carga completa (100%)" en vez de
  "Tanque lleno", insignia "Eléctrico" en el título) y muestra la unidad real del consumo calculado
  (`CONSUMPTION_UNIT_LABELS[realConsumption.unit]`) en vez del "km/L" fijo que había antes (que habría
  sido literalmente incorrecto para un eléctrico incluso después del fix de backend). Para un híbrido,
  mantiene las etiquetas de combustible líquido y agrega un aviso con link a "Consumo" para el lado
  eléctrico.

**Validado con:**
- Backend: `DATABASE_URL="sqlite:///:memory:" pytest` → **156 passed, 1 failed** (156 = 154 previos + 2
  tests nuevos de esta fase; la única falla sigue siendo la preexistente de `maintenance`
  ya documentada en "Sesión 2026-08-19", sin relación con este trabajo).
  `DATABASE_URL="sqlite:///:memory:" python manage.py makemigrations --check --dry-run` → "No changes
  detected". `python manage.py check` → sin errores.
- Frontend: `npx tsc -b` (sin salida = typecheck limpio), `npx vite build` (build exitoso, bundles nuevos
  `VehicleConsumptionPage` 3.93 kB/gzip 1.64 kB y `consumptionUnits` 0.53 kB/gzip 0.28 kB, ambos
  code-split por ruta), `npx oxlint` (mismo único warning preexistente de `AuthContext.tsx`, sin warnings
  nuevos).

**Pendiente / fuera de alcance de esta sesión:** no se agregó ningún framework de testing frontend (sigue
sin existir ninguno instalado — se confirmó de nuevo revisando `package.json`, mismo estado que sesiones
anteriores), así que el flujo nuevo no tiene tests automatizados de UI, solo verificación de tipos/build/
lint (no se validó visualmente en un navegador real — la extensión de Chrome no se usó en esta sesión).
`CalculatorPage`/creación de viajes sigue sin exponer `custom_consumption_value`/`custom_consumption_unit`
(ya era así antes de esta fase, no es parte de lo pedido). El proveedor real de rutas (Fase 24) y el
comparador avanzado (Fase 25) siguen sin iniciar.

### Sesión 2026-09-08 — Validación en navegador + auditoría de configuración/prácticas

Sesión externa al roadmap de fases: primero una validación en Chrome real
("puntos de mejora para navegadores actuales" — funcional, responsive,
rendimiento, accesibilidad) y después una auditoría de configuración y
malas prácticas de desarrollo, con corrección inmediata de lo confirmado.

**Bug real encontrado en el navegador (backend caído, como está en este
entorno):** la ruta raíz (`/`) se quedaba atascada indefinidamente en
"Cargando..." en vez de caer a `/login`. Causa: `AuthContext.tsx` llamaba
`fetchCsrfCookie()` sin su propio try/catch — si tira (502, conexión
rechazada), el resto del `useEffect` nunca corre y `loading` no pasa nunca a
`false`. **Corregido**: `fetchCsrfCookie()` ahora tiene su propio try/catch;
si falla, sigue igual hacia `fetchCurrentUser()` (que también falla) y
termina en `/login` como debería. Verificado en vivo con el backend caído:
ahora sí redirige.

**Auditoría de configuración — hallazgos y correcciones:**
1. `backend/config/settings.py:20` — `DEBUG` tenía default inseguro
   (`True`), y además el schema de `environ.Env()` registraba la key
   `"DEBUG"` mientras el código leía `"DJANGO_DEBUG"` — el cast a booleano
   nunca se aplicaba a esa variable. Corregido: `env.bool("DJANGO_DEBUG",
   default=False)` con el schema alineado. No afecta el `.env` real de
   desarrollo (ya tiene `DJANGO_DEBUG=True` explícito).
2. `nginx/nginx.conf` — el proxy público (único servicio con `depends_on` en
   el compose) no agregaba headers de seguridad. Agregados
   `X-Frame-Options`, `X-Content-Type-Options` y `Strict-Transport-Security`
   (este último sin efecto hasta que haya TLS delante, pero ya queda listo).
3. 7 comentarios en inglés traducidos al español (`settings.py` x4,
   `frontend/src/api/client.ts` x2, `VehiclesPage.tsx` x1) — el resto del
   proyecto ya estaba consistentemente en español.

**Verificado:** `DATABASE_URL="sqlite:///:memory:" pytest` → 156 passed, 1
failed (la misma falla preexistente de `maintenance`, sin relación con estos
cambios). `manage.py check` sin errores. Frontend: `npx tsc -b` limpio,
`npx oxlint` sin warnings nuevos. `nginx.conf` **no** se pudo validar en
vivo (Docker/WSL sigue sin disponibilidad en esta máquina, mismo bloqueador
documentado arriba) — la sintaxis se revisó a mano, es la forma estándar de
`add_header`, pero queda pendiente un `nginx -t` real la próxima vez que
Docker esté disponible.

**Fuera de alcance de esta sesión:** no se tocó nada de las fases 24, 25,
28, 29, 30 ni se agregó CI (sigue sin `.github/workflows/`, a diferencia de
los otros tres proyectos del portafolio).

## Lectura del estado

El **MVP definido en la sección 97 del documento ya está construido y funcional**: usuarios, vehículos, combustibles, viajes, calculadora, comparador, dashboard, gráficos e historial. Todo lo de la tabla de fases 1-23, 26 y 27 (proyección, punto de equilibrio, peajes/parqueadero, mantenimiento, costo/km, TCO, escenarios, vehículos eléctricos/híbridos) está hecho de punta a punta (motor + API + UI).

Lo que queda **no** es "seguir el MVP" sino decidir el orden de las fases avanzadas restantes (24, 25, 28, 29, 30), varias de las cuales dependen de decisiones externas (qué proveedor de mapas, si vale la pena un comparador de perfil de uso todavía, formato de exportación) más que de trabajo técnico bloqueado.

## Próximas fases sugeridas (orden propuesto)

1. **Fase 24 — Conectar un proveedor real de rutas/mapas**: la capa `RouteProvider` ya existe y está probada; falta elegir un proveedor (OpenStreetMap/Mapbox/Google — ver "Decisiones pendientes") y conectarlo a la creación de viajes en `apps/trips`.
2. **Fase 25 — Comparador avanzado (perfil de uso, ciudad/carretera)**: no iniciado; requiere decidir cómo se captura el perfil de uso (¿consumo distinto por escenario urban/highway ya existe en `VehicleConsumption.scenario`, falta usarlo en el comparador?).
3. **Fase 28 — Exportaciones (CSV/Excel/PDF)**: no iniciado; app `reports` es stub vacío.
4. **Fase 29 — Optimización**: no iniciado; sin alcance definido todavía (ver sección 29 del documento original).
5. **Fase 30 — Endurecimiento de producción**: HTTPS, backups, revisión de seguridad — antes de cualquier despliegue real, independiente del orden de las fases de producto.

(Fase 27 — vehículos eléctricos/híbridos — completada en la sesión 2026-08-24, ver arriba.)

Cada fase de esta lista se trabajará como un plan independiente (spec + tareas TDD paso a paso) cuando la abordemos, siguiendo el principio de la sección 99 del documento original: una fase a la vez, con tests, sin avanzar si hay errores.

## Decisiones pendientes antes de programar la siguiente fase

- **Fase 24:** qué proveedor de rutas/mapas usar (OpenStreetMap/Nominatim es gratuito pero con límites de uso, Mapbox y Google Maps requieren API key y tienen costo) — impacta si esta fase se puede completar sin gestionar credenciales nuevas.
- Confirmar el orden real deseado entre 24/25/28/29/30, o si prefiere otro criterio (p. ej. "lo que más valor da al usuario final primero").
- Confirmar si `comparisons`, `costs`, `core`, `integrations` (apps stub) tienen un propósito ya decidido o si su contenido se definirá fase por fase — `costs` e `integrations` ya tienen contenido real (`TripAdditionalCost`, `route_providers.py`); `comparisons` y `core` siguen vacíos.
