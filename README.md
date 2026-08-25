# Costos de Viaje

Plataforma web para calcular, comparar y proyectar el costo de un viaje entre varios
vehículos, y para llevar el costo real de operación y propiedad de cada vehículo
(combustible, peajes, parqueaderos, mantenimiento, seguros, impuestos y depreciación).

La pregunta que responde: *"este viaje, ¿en cuál de mis vehículos me sale más barato, y
cuánto me va a costar realmente al mes o al año?"*.

## Qué hace

- **Calculadora de viaje** — distancia + consumo + precio de combustible → costo del viaje.
- **Comparador** — el mismo viaje evaluado en varios vehículos, con ranking de resultados.
- **Registro de viajes** — historial, duplicar viaje, recomparar, y costos adicionales
  (peajes / parqueaderos / otros) por viaje.
- **Cargas de combustible** — a partir de los tanqueos se calcula el **consumo real** del
  vehículo, en vez de confiar sólo en el consumo de ficha técnica.
- **Precios de combustible** con histórico.
- **Mantenimiento** — registros por vehículo y costo real por kilómetro.
- **TCO (costo total de propiedad)** — combustible + mantenimiento + seguros + impuestos +
  depreciación, consolidado en un costo/km con desglose.
- **Proyecciones** mensuales/anuales y **punto de equilibrio** de compra (cuántos km hay que
  recorrer para que un vehículo más caro pero más eficiente se pague solo).
- **Dashboard** con gráficos, historial mensual y costo por vehículo.

## Arquitectura

```
Costos_de_viaje/
├── backend/          Django 5 + Django REST Framework
│   ├── apps/         Un app Django por dominio
│   ├── engine/       Motor de cálculo puro (sin Django)
│   ├── config/       settings / urls / wsgi / asgi
│   └── tests/        pytest (tests del motor + tests de API)
├── frontend/         React 19 + TypeScript + Vite
├── nginx/            Reverse proxy (/api y /admin → backend, / → frontend)
├── docs/ROADMAP.md   Estado real de cada fase del proyecto
└── docker-compose.yml
```

### Motor de cálculo (`backend/engine/`)

La matemática vive aislada de Django y se prueba por separado:

| Módulo | Responsabilidad |
|---|---|
| `conversions.py` | Conversión entre unidades de consumo (km/L, L/100km, mpg, km/kWh, kWh/100km) |
| `fuel.py` | Combustible requerido y su costo |
| `trip.py` | Costo de un viaje |
| `comparison.py` | Comparación y ranking de vehículos para un mismo viaje |
| `projection.py` | Proyección de gasto mensual / anual |
| `breakeven.py` | Punto de equilibrio de compra |
| `precision.py` | Reglas de redondeo — todo en `Decimal`, nunca `float` |
| `types.py` | Tipos de entrada/salida del motor |

### Apps del backend

Con modelos y API: `accounts` (usuarios y preferencias), `vehicles`, `fuel`, `trips`,
`costs`, `maintenance`, `ownership`, `analytics`.
Reservadas como stubs sin modelos todavía: `comparisons`, `reports`, `integrations`, `core`.

## Puesta en marcha

### Con Docker (recomendado)

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```

Servicios: Postgres 16 (`5432`), backend (`8000`), frontend (`5173`), nginx (`80`).
La app queda en <http://localhost> y el admin de Django en <http://localhost/admin/>.

Migraciones y superusuario:

```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

> Nota: en Windows, Docker Desktop requiere WSL con una distribución instalada
> (`wsl --install` en PowerShell elevado). Ver `docs/ROADMAP.md`.

### Sin Docker

Backend (necesita un Postgres accesible vía `DATABASE_URL`):

```bash
cd backend
python -m venv .venv && .venv/Scripts/activate   # Windows
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py runserver
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Variables de entorno

`backend/.env` (ver `backend/.env.example`):

| Variable | Descripción |
|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django — cambiar en producción |
| `DJANGO_DEBUG` | `True` en desarrollo, `False` en producción |
| `DJANGO_ALLOWED_HOSTS` | Hosts permitidos, separados por coma |
| `DATABASE_URL` | Cadena de conexión a Postgres |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | Credenciales del contenedor de Postgres |
| `CORS_ALLOWED_ORIGINS` | Orígenes permitidos para el frontend |

`frontend/.env` (ver `frontend/.env.example`):

| Variable | Descripción |
|---|---|
| `VITE_API_BASE_URL` | Base de la API desde el navegador (por defecto `/api`) |
| `VITE_BACKEND_URL` | Backend al que apunta el proxy de Vite |

## API

Todo cuelga de `/api/`. La autenticación es por **sesión con cookie + CSRF**
(`GET /api/auth/csrf/` antes de enviar formularios).

**Autenticación**

| Método | Ruta |
|---|---|
| GET | `/api/auth/csrf/` |
| POST | `/api/auth/register/` |
| POST | `/api/auth/login/` |
| POST | `/api/auth/logout/` |
| GET | `/api/auth/me/` |
| GET/PUT | `/api/auth/me/preferences/` |

**Vehículos y combustible**

| Ruta | Descripción |
|---|---|
| `/api/vehicle-types/`, `/api/vehicles/` | Catálogo y vehículos del usuario |
| `/api/vehicles/<id>/consumptions/` | Consumos declarados y calculados |
| `/api/fuel-types/`, `/api/fuel-prices/` | Combustibles y precios históricos |
| `/api/vehicles/<id>/fuel-logs/` | Cargas de combustible (base del consumo real) |

**Viajes y costos**

| Ruta | Descripción |
|---|---|
| `/api/trips/` | CRUD de viajes |
| `POST /api/trips/<id>/duplicate/` | Duplicar y recomparar un viaje |
| `/api/trips/<id>/costs/` | Peajes, parqueaderos y otros costos del viaje |

**Propiedad y mantenimiento**

| Ruta | Descripción |
|---|---|
| `/api/maintenance-types/`, `/api/vehicles/<id>/maintenance-records/` | Mantenimiento |
| `GET /api/vehicles/<id>/maintenance-cost-per-km/` | Costo de mantenimiento por km |
| `/api/vehicles/<id>/insurances/`, `/taxes/`, `/depreciation-records/` | Costos de propiedad |
| `GET /api/vehicles/<id>/tco/?annual_km=` | Costo total de propiedad por km, con desglose |

**Analítica**

| Ruta | Descripción |
|---|---|
| `GET /api/analytics/dashboard/` | Resumen del dashboard |
| `GET /api/analytics/monthly-history/` | Historial mensual |
| `GET /api/analytics/by-vehicle/` | Costo por vehículo |
| `POST /api/analytics/projection/` | Proyección mensual / anual |
| `POST /api/analytics/breakeven/` | Punto de equilibrio de compra |

## Rutas del frontend

`/login`, `/register`, `/` (inicio), `/vehicles`, `/vehicles/:vehicleId/fuel-logs`,
`/vehicles/:vehicleId/ownership`, `/fuel-prices`, `/calculator`, `/trips`, `/dashboard`,
`/analysis`. Todas menos login/register están detrás de `ProtectedRoute`, y se cargan con
code-splitting por ruta.

## Desarrollo

```bash
# Backend
cd backend
pytest                                     # tests del motor y de la API (requiere Postgres)
python manage.py check
python manage.py makemigrations --check --dry-run

# Frontend
cd frontend
npm run lint      # oxlint
npm run build     # tsc -b + vite build
```

Convenciones del proyecto:

- Todo cálculo monetario usa `Decimal`; el redondeo sólo ocurre en el borde
  (persistencia/presentación), según `engine/precision.py`.
- La lógica matemática nueva va en `engine/` con sus tests, no dentro de las vistas.
- La app está en español (`lang="es"`); no hay i18n todavía.

## Estado y roadmap

El MVP está construido y funcional. `docs/ROADMAP.md` mantiene el mapeo fase por fase
contra el código real, incluyendo lo que **no** está hecho: escenarios
(conservador/normal/optimista), mapas y rutas, comparador avanzado por perfil de uso,
exportaciones CSV/Excel/PDF, optimización, y el endurecimiento de producción
(HTTPS, backups, revisión de seguridad).
