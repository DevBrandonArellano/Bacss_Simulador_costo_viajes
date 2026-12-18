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
| 25 | Comparador avanzado (perfil de uso, ciudad/carretera) | ✅ Hecho — `Trip.city_share_percent` + `engine/usage_profile.py::blend_consumption`; consumos urbano/carretera ponderados por distancia, con respaldo a mixto/general informado en `TripVehicleResult.consumption_note` |
| 26 | TCO (costo total de propiedad) | ✅ Hecho (app `ownership`: `Insurance`, `Tax`, `DepreciationRecord` + `GET /api/vehicles/<id>/tco/?annual_km=`) |
| 27 | Vehículos eléctricos/híbridos | ✅ Hecho — `FuelType.energy_type` (ya existía) expuesto en el flujo de creación/gestión de consumo del vehículo; `km_per_kwh`/`kwh_per_100km` seleccionables con claridad |
| 28 | Exportaciones (CSV/Excel/PDF) | 🟡 CSV y Excel hechos (`GET /api/reports/trips/export/?export_format=csv\|xlsx`); PDF deliberadamente sin implementar (ver nota de la sesión 2026-08-25) |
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

## Lectura del estado

El **MVP definido en la sección 97 del documento ya está construido y funcional**: usuarios, vehículos, combustibles, viajes, calculadora, comparador, dashboard, gráficos e historial. Las fases 1-23 y 25-27 están hechas de punta a punta (motor + API + UI). La 28 está hecha salvo el PDF, que se dejó fuera a propósito.

## Qué falta (actualizado 2026-12-18)

### Fases de producto pendientes (orden propuesto)

1. **Fase 24 — Proveedor real de rutas (Google Maps)** 🟡
   - Hecho: capa `RouteProvider` con tests (`apps/integrations/route_providers.py`). Proveedor decidido: **Google Maps**.
   - Falta: crear la API key de Google Maps con facturación (**la tiene que crear el usuario**); implementar `GoogleMapsRouteProvider` (Distance Matrix/Routes API) leyendo la key de una variable de entorno, nunca hardcodeada; endpoint para sugerir la distancia origen→destino; conectarlo en la calculadora (botón "Calcular distancia", el usuario puede corregirla); manejo de cuota/errores con respaldo a la entrada manual.
   - Oportunidad ligada a la Fase 25: si la API devuelve tramos, se podría sugerir el `% ciudad` automáticamente. Fuera de alcance hasta que se decida.
2. **Fase 29 — Optimización** ⬜
   - Falta: **definir el alcance** con el usuario antes de programar (ver sección 29 del documento original). Sin eso no hay nada implementable.
3. **Fase 30 — Producción** 🟡
   - Hecho: `docker-compose.yml`, `Dockerfile`, `nginx/`, `SECRET_KEY` obligatorio en producción.
   - Falta: HTTPS (certificados en nginx o en la plataforma), backups automáticos de Postgres con prueba de restauración, revisión de seguridad (headers, `ALLOWED_HOSTS`, cookies seguras, rate limiting de login), logging/monitoreo de errores.
   - Decisión pendiente: plataforma de despliegue (Vercel + Postgres gestionado, ver [`docs/despliegue-vercel.md`](despliegue-vercel.md), o VPS con docker-compose) y proveedor de Postgres (Neon/Supabase).
4. **Fase 28 — PDF** (opcional): CSV y Excel ya están hechos; el PDF solo si el usuario lo pide (agrega `reportlab`/`weasyprint`).

### Deuda técnica y verificaciones pendientes

- ✅ **Suite verificada contra Postgres real (2026-12-18):** `docker compose up -d db` (Postgres 16) → **196/196 tests pasan**, incluido el de mantenimiento que solo falla en SQLite por el formato de `Decimal`. La migración `trips/0003` se aplicó sin problemas a la base de Docker y `makemigrations --check` no detecta cambios pendientes. Docker Desktop arrancó sin WSL instalado (`wsl -l -v` sigue diciendo que no está instalado), así que la nota sobre WSL de la sección "Cómo correr los tests" ya no bloquea.
- **CSRF en desarrollo local con Vite.** `config/settings.py` no define `CSRF_TRUSTED_ORIGINS`, así que con el proxy de Vite (`localhost:5173` → `:8000`) los POST fallan con "Origin checking failed". Propuesta: leerlo de una variable de entorno (como `CORS_ALLOWED_ORIGINS`) y documentarlo en `.env.example`.
- **Advertencia de oxlint** en `frontend/src/features/auth/AuthContext.tsx` (`only-export-components`): mover el hook/constantes a otro archivo. Ya existía.
- **Apps vacías** `comparisons` y `core`: decidir si se usan o se eliminan.
- **Levantar docker-compose requiere `backend/.env` y `frontend/.env`** (no versionados): copiar de los `.env.example`, generar `DJANGO_SECRET_KEY` y agregar `backend` a `DJANGO_ALLOWED_HOSTS` (el proxy de Vite usa ese host). Conviene documentarlo en el README o crearlos con un script.
- ✅ **La pantalla de login ya enlaza a `/register`** ("Crear cuenta"), resuelto con el rediseño de la interfaz.
- ✅ **Interfaz alineada con Bacss Citas (2026-12-18, rama `ui-sistema-diseno-bacss`):** Tailwind v4 + tokens de color compartidos, Inter, modo claro/oscuro/sistema, barra lateral colapsable + barra superior, login/registro con panel de presentación, dashboard con tarjetas de indicadores, calculadora a dos columnas. Pendiente opcional: convertir las listas de viajes/vehículos en tablas y usar los componentes `ui/` también dentro de los formularios.
- **Frontend sin tests automatizados**: hoy se valida con `tsc`/`oxlint`/`build` y pruebas manuales.
- **Mejoras menores de la Fase 25** (señaladas en la revisión final, no bloqueantes):
  - El mensaje "unidades de energía incompatibles" menciona "urbano y de carretera" aunque una de las lecturas usadas sea de respaldo (mixto/general). Debería nombrar las lecturas realmente usadas.
  - "Duplicar / Comparar nuevamente" copia el perfil de uso pero no permite cambiarlo ni quitarlo. Para probar otro reparto hay que crear un viaje nuevo.
  - La calculadora usa una casilla "Especificar perfil de uso" en vez de una opción explícita "Sin especificar". Funciona igual; solo cambia la presentación.

### Pasos de integración de la Fase 25

- ✅ Rama `fase25-comparador-perfil-uso` fusionada en `main` y subida a `origin` el 2026-12-18 (suite 196/196 en Postgres tras la fusión).
- ✅ Validada con el stack completo de docker-compose (db + backend + frontend + nginx en `http://localhost`): login y POST con CSRF funcionan a través de nginx; 3 vehículos (urbano/carretera, solo urbano + mixto, híbrido) dan sin perfil, 30 % y 90 % ciudad los valores esperados (p. ej. Corolla 13,5593 km/L → $20,65; nota "Usó consumo mixto en lugar de carretera"); `city_share_percent=150` → 400.

Cada fase de esta lista se trabajará como un plan independiente (spec + tareas TDD paso a paso) cuando la abordemos, siguiendo el principio de la sección 99 del documento original: una fase a la vez, con tests, sin avanzar si hay errores.

### Sesión 2026-08-25 — Fase 28 (CSV), auditoría de hardcodeos/mocks y hardening de settings

**Fase 28 (CSV + Excel):** `apps/reports/services.py::trip_export_rows` (filas puras, sin
renderizar) alimenta tanto `render_trips_csv` como `render_trips_xlsx` (`openpyxl`, nuevo
dependency — PDF se dejó fuera a propósito: `reportlab`/`weasyprint` pesan bastante más para un
caso de uso menor, imprimir bonito en vez de manejar datos). Un solo endpoint,
`GET /api/reports/trips/export/?export_format=csv|xlsx` (`TripsExportView`), scoped a
`request.user` igual que `TripViewSet`. **Nota técnica real encontrada esta sesión:** el parámetro
se llama `export_format`, no `format` — DRF reserva `?format=` para su propia negociación de
contenido (`URL_FORMAT_OVERRIDE`), y usarlo devolvía 404 para cualquier valor sin renderer
registrado (p.ej. "csv") antes de que la vista llegara a ejecutarse. Se extrajo
`apps.trips.services.compute_direct_cost` (antes vivía inline en `TripSerializer.get_direct_cost`)
para que el export y la API nunca calculen el costo directo de forma distinta. Frontend: botones
"Exportar a CSV"/"Exportar a Excel" en `TripsListPage` (descarga vía blob URL, mismo patrón de
`getErrorMessage`/`actionError` que el resto de la página). 9 tests backend nuevos (167/167 en
verde contra Postgres real), `tsc -b`/`oxlint`/`vite build` limpios.

**Hardening real de seguridad (auditoría "nada hardcodeado/mockeado" pedida por el usuario):**
`SECRET_KEY` caía a `insecure-dev-key-change-me` en producción si `DJANGO_SECRET_KEY` faltaba —
peor aún, ni siquiera detectaba si alguien copiaba el placeholder de `.env.example`
(`change-me-in-production`) tal cual a un `.env` real. Ahora `config/settings.py` falla al
arrancar (`ImproperlyConfigured`) si `DEBUG=False` y el secreto sigue siendo cualquiera de esos
dos valores conocidos. Verificado con Postgres real: falla sin la variable, falla con el
placeholder, funciona con un secreto real, dev sigue funcionando sin configurar nada. También se
limpiaron dos comentarios obsoletos (decisión de auth "pendiente" que ya estaba tomada hace
tiempo, y un docstring que describía el settings.py como "esqueleto de Fase 4").

### Sesión 2026-12-18 — Fase 25 (comparador por perfil de uso ciudad/carretera)

Spec: `docs/superpowers/specs/2026-12-18-fase25-comparador-perfil-uso-design.md`; plan:
`docs/superpowers/plans/2026-12-18-fase25-comparador-perfil-uso.md`.

**Bug real encontrado al analizar la fase:** `resolve_consumption` ignoraba `VehicleConsumption.scenario`
y tomaba "el último consumo cargado" de la fuente elegida, así que el costo de un viaje dependía del orden
en que el usuario registró sus consumos. Ahora, sin perfil, se prefiere mixto → general (sin escenario) →
el más reciente de cualquier escenario.

**Perfil de uso:** cada viaje puede llevar `city_share_percent` (0–100, null = sin especificar). Con
perfil, cada vehículo usa sus consumos urbano y de carretera ponderados por distancia
(`engine/usage_profile.py::blend_consumption`, media armónica ponderada, Decimal). Si falta un escenario
se usa mixto → general y la nota queda en `TripVehicleResult.consumption_note` ("Usó consumo mixto en
lugar de carretera"). El consumo custom nunca se pondera. `duplicate` conserva el perfil; el export
CSV/Excel suma la columna "% ciudad". Frontend: casilla + deslizador "Perfil de uso" en la calculadora,
notas en resultados, perfil en la lista de viajes. Migración aditiva `trips/0003`.

Tests: 196/196 contra Postgres 16 en Docker (en SQLite 195/196: la única falla es la preexistente de
`maintenance`). `tsc -b`/`oxlint`/`vite build` limpios. Verificado a mano en el navegador
(100 km, 30 % ciudad, 10/16 km/L, $2,80 → $20,65).

**Nota de entorno:** en desarrollo local con el proxy de Vite (`localhost:5173` → `:8000`), los POST
fallan con "CSRF Failed: Origin checking failed" porque `settings.py` no define
`CSRF_TRUSTED_ORIGINS`. Preexistente; no afecta a docker-compose/nginx (mismo origen). Pendiente de
decidir si se agrega como variable de entorno.

## Decisiones pendientes antes de programar la siguiente fase

- **Despliegue en Vercel:** investigado el 2026-08-25, ver [`docs/despliegue-vercel.md`](despliegue-vercel.md) —
  es viable sin reescribir lógica de negocio (a diferencia de proyectos con Celery), pero falta decidir
  proveedor de Postgres (Neon/Supabase) y crear las credenciales antes de configurar el despliegue real.
- **Fase 24:** ~~qué proveedor de rutas/mapas usar~~ — **resuelto el 2026-12-18: Google Maps.** Queda pendiente crear la API key (con facturación) antes de implementar.
- Confirmar el orden real deseado entre 24/25/28/29/30, o si prefiere otro criterio (p. ej. "lo que más valor da al usuario final primero").
- Confirmar si `comparisons`, `costs`, `core`, `integrations` (apps stub) tienen un propósito ya decidido o si su contenido se definirá fase por fase — `costs` e `integrations` ya tienen contenido real (`TripAdditionalCost`, `route_providers.py`); `comparisons` y `core` siguen vacíos.
