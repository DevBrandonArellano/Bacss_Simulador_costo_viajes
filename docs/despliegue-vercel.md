# Despliegue en Vercel — viabilidad y plan

Investigación pedida por el usuario (2026-08-25): ¿puede el stack completo (Django + DRF + PostgreSQL +
React + Nginx) desplegarse en Vercel? A diferencia de `Bacss_Calendario_Operaciones_Citas`, este proyecto
**no usa Celery ni Redis**, así que el obstáculo principal de ese otro proyecto no aplica aquí — Vercel es
una opción realista sin reescribir lógica de negocio.

## Qué cambia respecto al `docker-compose.yml` actual

Vercel en 2026 soporta Django nativamente como Vercel Function (WSGI), detectando `manage.py` y
`WSGI_APPLICATION` automáticamente ([docs/frameworks/full-stack/django](https://vercel.com/docs/frameworks/full-stack/django),
verificado 2026-08-25). Con eso:

- **`nginx/`** deja de tener rol: Vercel ya enruta `/api/*` al backend y sirve el frontend estático — el
  reverse proxy manual que hace `nginx.conf` (`/api` y `/admin` → backend, `/` → frontend) lo resuelve
  Vercel mismo. El `Dockerfile` de nginx y su config quedan solo para el despliegue self-hosted vía
  `docker compose`, no para Vercel.
- **`db` (Postgres en contenedor)** → una integración del Vercel Marketplace: Neon o Supabase (Vercel dejó
  de ofrecer Postgres propio en dic. 2024; ver [guía de transición](https://neon.com/docs/guides/vercel-postgres-transition-guide)).
  Ambos soportan Postgres 16 real, así que no hay pérdida de compatibilidad. Hace falta pooling de
  conexiones (el pooler de Neon/Supabase, no conexión directa) porque cada invocación de función abre su
  propia conexión — mismo patrón que ya usa `Bacss_Gestion_presupuestaria`.
- **`backend`**: pasa de contenedor propio a Vercel Function. `DATABASE_URL` ya es una env var
  (`backend/.env.example`), así que el cambio es de *dónde* apunta, no de cómo Django la lee — aunque hoy
  usa el formato `postgres://` con host `db` fijo del compose; para Vercel se reemplaza por la URL pooled
  que entrega la integración de Neon/Supabase.
- **`frontend`**: Vite/React se despliega como sitio estático (o como "Service" en el mismo proyecto Vercel
  junto al backend, ver [docs/services](https://vercel.com/docs/services)) — el mismo patrón que
  `Bacss_Calculadora_finanzas`.

## Lo que NO está resuelto todavía (fuera de alcance de esta investigación)

- **Credenciales nuevas**: hace falta crear un proyecto Neon o Supabase real y obtener sus variables de
  entorno — no se puede hacer sin que el usuario decida el proveedor y cree la cuenta.
- **Archivos media**: si el proyecto sirve/recibe archivos subidos (no se confirmó en esta investigación),
  el filesystem de una función serverless es efímero — necesitaría un storage externo (S3-compatible,
  Vercel Blob, etc.). Revisar antes de migrar si algún modelo usa `FileField`/`ImageField`.
- **`DJANGO_ALLOWED_HOSTS`/`CORS_ALLOWED_ORIGINS`**: deben incluir el dominio real de Vercel una vez
  asignado.
- **Migraciones**: no corren automáticamente en el build de Vercel — hay que correrlas a mano (`python
  manage.py migrate` apuntando a `DATABASE_URL` de producción) antes del primer deploy con datos reales,
  igual que documenta `Bacss_Gestion_presupuestaria` en su propio checklist de Vercel.

## Conclusión

A diferencia de `Bacss_Calendario_Operaciones_Citas` (bloqueado por Celery beat/worker), este proyecto
**sí es un candidato razonable para Vercel completo** sin reescribir lógica de negocio — el motor de
cálculo (`backend/engine/`) es puro Python sin dependencias de infraestructura, y no hay tareas
asíncronas que reescribir. El trabajo pendiente es de configuración e infraestructura externa (elegir
Neon/Supabase, crear el proyecto, migrar `DATABASE_URL`, retirar nginx del camino de producción en
Vercel manteniendo el `docker-compose.yml` para desarrollo/self-host), no de arquitectura de código.

**No implementado en esta sesión** — requiere que el usuario decida el proveedor de Postgres y cree las
credenciales antes de poder configurar `vercel.json` y las env vars reales.
