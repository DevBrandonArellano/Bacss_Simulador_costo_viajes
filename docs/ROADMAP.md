# Roadmap — Plataforma de Análisis de Costos de Viajes, Vehículos y Movilidad

> Spec completo: ver mensaje original del usuario (documento de 102 secciones, 2026-08-16). Este roadmap traduce ese documento a fases verificables contra el estado real del código.

**Estado del código verificado el 2026-08-16** (no es un plan especulativo — cada ítem "Hecho" fue confirmado leyendo modelos, urls, services y tests reales; "Motor listo / no expuesto" significa que la función matemática existe en `backend/engine/` con tests pero ningún endpoint ni vista la usa todavía).

## Arquitectura actual (confirmada)

- **Backend:** Django + DRF, apps separadas por dominio bajo `backend/apps/`: `accounts`, `vehicles`, `fuel`, `trips`, `analytics`, y los stubs vacíos `comparisons`, `maintenance`, `ownership`, `reports`, `integrations`, `costs`, `core` (existen como apps Django registradas, sin modelos aún — carpetas reservadas, no basura).
- **Motor matemático:** `backend/engine/` — `conversions.py`, `fuel.py`, `precision.py` (Decimal, no floats — cumple sección 76), `trip.py`, `comparison.py`, `projection.py`, `breakeven.py`, `types.py`. Independiente de Django, con tests en `backend/tests/engine/`.
- **Frontend:** React + TS + Vite, `chart.js`/`react-chartjs-2` para gráficos. Páginas: `HomePage`, `LoginPage`, `RegisterPage`, `DashboardPage`, `CalculatorPage`, `TripsListPage`, `VehiclesPage`, `FuelLogsPage`, `FuelPricesPage`.
- **Infra:** `docker-compose.yml` (db/backend/frontend/nginx), Postgres 16.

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
| 22 | Escenarios (conservador/normal/optimista) | ⬜ No iniciado |
| 23 | Punto de equilibrio | ✅ Hecho — expuesto en `POST /api/analytics/breakeven/` |
| 24 | Mapas / rutas | ⬜ No iniciado |
| 25 | Comparador avanzado (perfil de uso, ciudad/carretera) | ⬜ No iniciado |
| 26 | TCO (costo total de propiedad) | ✅ Hecho (app `ownership`: `Insurance`, `Tax`, `DepreciationRecord` + `GET /api/vehicles/<id>/tco/?annual_km=`) |
| 27 | Vehículos eléctricos/híbridos | 🟡 Motor lo soporta (`ConsumptionUnit.KM_PER_KWH`/`KWH_PER_100KM`), sin flujo de UI dedicado |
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

## Lectura del estado

El **MVP definido en la sección 97 del documento ya está construido y funcional**: usuarios, vehículos, combustibles, viajes, calculadora, comparador, dashboard, gráficos e historial. Lo de ayer (`FuelLog`) va más allá del MVP mínimo — ya cubre parte de la fase 15/16.

Lo que sigue **no** es "seguir el MVP" sino decidir el orden de las fases avanzadas (17 en adelante). Dos piezas del motor matemático (proyección y punto de equilibrio) ya están implementadas y probadas pero huérfanas — nadie las llama desde la API. Son la fruta más baja: conectar motor existente a un endpoint es mucho más barato que construir peajes/mantenimiento desde cero.

## Próximas fases sugeridas (orden propuesto)

1. **Verificar que la Fase 15/16 (Fuel Logs) esté realmente completa** — correr los tests pendientes (bloqueados ayer por falta de Postgres levantado) antes de avanzar.
2. **Fase 21 — Exponer Proyecciones**: crear endpoint/vista que use `engine/projection.py` ya existente. Bajo esfuerzo, alto valor (sección 25-27 del doc: proyección mensual/anual, frecuencia de viajes).
3. **Fase 23 — Exponer Punto de equilibrio**: mismo patrón, usando `engine/breakeven.py` (sección 55 del doc).
4. **Fase 17-18 — Peajes y Parqueaderos**: extienden `Trip` con costos adicionales; requeridos antes de "costo directo" (sección 34).
5. **Fase 19 — Mantenimiento**: nuevo dominio (`apps/maintenance`), sin dependencias de los anteriores — se puede paralelizar.
6. **Fase 20 — Costo total por km**: agrega mantenimiento + peajes + parqueadero al costo directo (sección 44).
7. Fases 22 (escenarios), 24 (mapas), 25 (comparador avanzado), 26 (TCO), 27 (eléctricos), 28 (exportaciones) — a definir orden cuando lleguemos ahí.

Cada fase de esta lista se trabajará como un plan independiente (spec + tareas TDD paso a paso) cuando la abordemos, siguiendo el principio de la sección 99 del documento original: una fase a la vez, con tests, sin avanzar si hay errores.

## Decisiones pendientes antes de programar la siguiente fase

- Confirmar si el orden sugerido (proyección → punto de equilibrio → peajes/parqueaderos → mantenimiento → costo/km) es el que el usuario quiere, o si prefiere otro criterio (p. ej. "lo que más valor da al usuario final primero").
- Confirmar si `comparisons`, `costs`, `core`, `integrations` (apps stub) tienen un propósito ya decidido o si su contenido se definirá fase por fase.
