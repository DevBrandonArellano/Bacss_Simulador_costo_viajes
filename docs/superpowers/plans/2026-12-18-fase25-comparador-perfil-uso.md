# Fase 25 — Comparador por perfil de uso: Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que la comparación de un viaje pondere los consumos urbano/carretera de cada vehículo según un `% ciudad` elegido por viaje, con respaldo informado y snapshot del consumo aplicado.

**Architecture:** La ponderación es una función pura nueva del motor (`engine/usage_profile.py`). `apps/vehicles/services.py::resolve_consumption` pasa a ser consciente del escenario y devuelve una nota de respaldo. `Trip` guarda `city_share_percent`, `TripVehicleResult` guarda el consumo efectivo + `consumption_note`. La calculadora agrega el control "Perfil de uso".

**Tech Stack:** Django + DRF, pytest, motor Decimal puro; React + TS + Vite.

**Spec:** `docs/superpowers/specs/2026-12-18-fase25-comparador-perfil-uso-design.md`

## Global Constraints

- Motor puro: `backend/engine/` sin imports de Django; todo en `Decimal`, nunca float.
- Resolución de consumo solo en `apps/vehicles/services.py` (sección 100: no duplicar lógica).
- `city_share_percent`: entero 0–100, nullable; null = "Sin especificar".
- Consumo custom nunca se pondera.
- Migraciones aditivas: viajes existentes quedan con `city_share_percent=None` y `consumption_note=""`; su costo no cambia.
- Tests backend: `cd backend; $env:DATABASE_URL="sqlite:///:memory:"; pytest` (o contra Postgres si está disponible). Frontend: `cd frontend; npx tsc -b; npx oxlint; npx vite build`.
- Mensajes al usuario en español.

## Review Focus

1. `city_share_percent` fuera de rango (-1, 101) → 400 con error en ese campo, no 500. (Task 3)
2. Vehículo con lectura urbana en km/L y de carretera en kWh/100km → 400 legible, no 500. (Tasks 1 y 2)
3. Consumo custom + `city_share_percent` → se usa el custom tal cual, sin nota. (Task 2)
4. `duplicate` de un viaje con perfil conserva `city_share_percent` y vuelve a ponderar. (Task 3)
5. 0 % o 100 % ciudad: solo se exige el escenario usado; un vehículo con solo lectura de carretera y 0 % ciudad funciona sin nota. (Task 2)

---

### Task 1: Ponderación en el motor

**Files:**
- Create: `backend/engine/usage_profile.py`
- Test: `backend/tests/engine/test_usage_profile.py`

**Interfaces:**
- Produces: `blend_consumption(city_share_percent: int, urban: ConsumptionRate, highway: ConsumptionRate) -> ConsumptionRate` — devuelve unidad `KM_PER_LITER` (o `KM_PER_KWH` si ambas lecturas son eléctricas), valor cuantizado a 4 decimales (`Decimal("0.0001")`, ROUND_HALF_UP). Lanza `ValueError` si `city_share_percent` ∉ [0,100] o si una lectura es eléctrica y la otra no.

Fórmula (media armónica ponderada por distancia), con `c = city_share/100`:
`efectivo = 1 / (c / km_u_urbano + (1 - c) / km_u_carretera)`; con c=0 o c=1 devuelve directamente el rendimiento del único escenario (normalizado a km/unidad, cuantizado).

- [ ] **Step 1: Write the failing tests**

```python
def test_blend_30_percent_city():
    r = blend_consumption(30, ConsumptionRate(Decimal("10"), KM_PER_LITER), ConsumptionRate(Decimal("16"), KM_PER_LITER))
    assert r == ConsumptionRate(Decimal("13.5593"), ConsumptionUnit.KM_PER_LITER)

def test_blend_normalizes_mixed_units():  # 6.25 L/100km == 16 km/L
    r = blend_consumption(30, ConsumptionRate(Decimal("10"), KM_PER_LITER), ConsumptionRate(Decimal("6.25"), LITERS_PER_100KM))
    assert r.value == Decimal("13.5593")

def test_blend_zero_and_hundred_percent():
    assert blend_consumption(0, urban10, highway16).value == Decimal("16.0000")
    assert blend_consumption(100, urban10, highway16).value == Decimal("10.0000")

def test_blend_electric_returns_km_per_kwh():
    r = blend_consumption(50, ConsumptionRate(Decimal("8"), KM_PER_KWH), ConsumptionRate(Decimal("20"), KWH_PER_100KM))
    assert r.unit == ConsumptionUnit.KM_PER_KWH and r.value == Decimal("6.1538")

@pytest.mark.parametrize("share", [-1, 101])
def test_blend_rejects_out_of_range(share): ...  # pytest.raises(ValueError)

def test_blend_rejects_mixing_electric_and_liquid(): ...  # km/L + kWh/100km -> ValueError
```

- [ ] **Step 2: Run** `pytest tests/engine/test_usage_profile.py -v` → FAIL (módulo no existe).
- [ ] **Step 3: Implement** `blend_consumption` usando `engine.conversions.to_km_per_unit`.
- [ ] **Step 4: Run** `pytest tests/engine -v` → PASS todo.
- [ ] **Step 5: Commit** `feat(engine): ponderación de consumo por perfil ciudad/carretera (Fase 25)`

---

### Task 2: Resolución de consumo consciente del escenario

**Files:**
- Modify: `backend/apps/vehicles/services.py`
- Modify: `backend/apps/trips/services.py` (solo desempaquetado del nuevo retorno), `backend/apps/analytics/services.py` y `backend/apps/ownership/services.py` ya usan `profile, *_ =` → no cambian.
- Test: `backend/tests/apps/vehicles/test_consumption_resolution.py`

**Interfaces:**
- Consumes: `blend_consumption` (Task 1).
- Produces:
  - `resolve_consumption(vehicle, spec: dict, city_share_percent: int | None = None) -> tuple[str, Decimal, str, str]` → `(source, value, unit, note)`.
  - `resolve_fuel_profile(owner, vehicle, spec, city_share_percent: int | None = None) -> tuple[VehicleFuelProfile, FuelPrice, str, Decimal, str, str]` → `(profile, fuel_price, source, value, unit, note)`.

Reglas:
- custom → igual que hoy, `note=""`, ignora `city_share_percent`.
- `city_share_percent is None` → de la fuente elegida, primera que exista en orden: `mixed` → `""` → cualquier escenario (todos por `-created_at`). Error actual si no hay ninguna.
- con perfil → escenarios necesarios: `urban` si share>0, `highway` si share<100. Cada uno: su escenario → `mixed` → `""`. Si ninguno → `ValidationError` existente. Con un solo escenario necesario se devuelve esa lectura (sin ponderar, unidad original); con dos → `blend_consumption`. `ValueError` del motor → `ValidationError({"vehicles": "El vehículo '<nombre>' tiene consumos urbano y de carretera con unidades de energía incompatibles."})`.
- Texto exacto de nota por respaldo: `"Usó consumo {mixto|general} en lugar de {urbano|carretera}"`; varias notas unidas con `"; "`.

- [ ] **Step 1: Write the failing tests** (fixture: vehículo gasolina con lecturas oficiales; FuelPrice 2.80)

```python
def test_no_profile_prefers_mixed_over_newer_scenario_reading():
    # crea mixed=12, luego highway=16 (más reciente)
    assert resolve_consumption(v, {})[1:3] == (Decimal("12"), "km_per_liter")

def test_no_profile_falls_back_to_unlabeled_then_any(): ...  # sin mixed -> "" ; sin "" -> el más reciente

def test_profile_blends_urban_and_highway():
    # urban=10, highway=16
    assert resolve_consumption(v, {}, 30) == ("official", Decimal("13.5593"), "km_per_liter", "")

def test_profile_falls_back_to_mixed_with_note():
    # urban=10, mixed=12, sin highway
    src, value, unit, note = resolve_consumption(v, {}, 30)
    assert value == Decimal("11.3208") and note == "Usó consumo mixto en lugar de carretera"

def test_zero_percent_city_only_needs_highway():
    # solo highway=16
    assert resolve_consumption(v, {}, 0) == ("official", Decimal("16"), "km_per_liter", "")

def test_custom_ignores_profile():
    spec = {"custom_consumption_value": Decimal("9"), "custom_consumption_unit": "km_per_liter"}
    assert resolve_consumption(v, spec, 30) == ("custom", Decimal("9"), "km_per_liter", "")

def test_incompatible_energy_units_raise_validation_error(): ...  # urban km_per_liter + highway kwh_per_100km -> ValidationError
```

- [ ] **Step 2: Run** `pytest tests/apps/vehicles/test_consumption_resolution.py -v` → FAIL.
- [ ] **Step 3: Implement** las firmas de Interfaces; actualizar `create_trip_with_results` para desempaquetar 6 valores (aún sin pasar perfil).
- [ ] **Step 4: Run** suite completa `pytest` → PASS (analytics/ownership/trips sin regresiones).
- [ ] **Step 5: Commit** `feat(vehicles): resolución de consumo por escenario con respaldo informado`

---

### Task 3: Perfil de uso en viajes (modelo, API, duplicar, export)

**Files:**
- Modify: `backend/apps/trips/models.py`, `serializers.py`, `services.py`, `views.py`
- Create: `backend/apps/trips/migrations/0003_trip_city_share_percent_consumption_note.py` (vía `makemigrations trips`)
- Modify: `backend/apps/reports/services.py` (columna `pct_ciudad` / "% ciudad"; vacío si null)
- Test: `backend/tests/apps/trips/test_usage_profile.py`, ampliar `backend/tests/apps/reports/test_services.py`

**Interfaces:**
- Consumes: `resolve_fuel_profile(..., city_share_percent)` (Task 2).
- Produces (API):
  - `Trip.city_share_percent = PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(100)])`
  - `TripVehicleResult.consumption_note = CharField(max_length=200, blank=True)`
  - `POST /api/trips/` acepta `city_share_percent` (opcional, null); `TripSerializer` expone `city_share_percent` y en cada resultado `consumption_note`.
  - `create_trip_with_results` lee `trip_data.get("city_share_percent")` y lo pasa a `resolve_fuel_profile`; guarda nota y consumo efectivo.
  - `duplicate` copia `original.city_share_percent` a `trip_data`.

- [ ] **Step 1: Write the failing tests** (vehículo "Corolla" con urban=10, highway=16; precio 2.80)

```python
def test_create_trip_with_profile_weights_consumption(authed_client, ...):
    resp = post(one_way_km="100", city_share_percent=30, vehicles=[{"vehicle_id": corolla.id}])
    assert resp.status_code == 201
    r = resp.data["vehicle_results"][0]
    assert resp.data["city_share_percent"] == 30
    assert r["consumption_value"] == "13.5593" and r["consumption_unit"] == "km_per_liter"
    assert r["fuel_cost"] == "20.65" and r["consumption_note"] == ""

def test_profile_changes_ranking():
    # A: urban=8, highway=18 ; B: urban=12, highway=13 -> 100% ciudad gana B, 0% gana A
    ...

@pytest.mark.parametrize("share", [-1, 101])
def test_city_share_out_of_range_is_400(share): ...  # 400, "city_share_percent" in resp.data

def test_trip_without_profile_keeps_null(): ...  # city_share_percent is None

def test_duplicate_keeps_profile(): ...  # nuevo viaje city_share_percent == 30 y mismo consumption_value

def test_export_includes_city_share():  # reports/test_services.py
    assert rows[0]["pct_ciudad"] == "30"   # y "" para viajes sin perfil
```

- [ ] **Step 2: Run** `pytest tests/apps/trips tests/apps/reports -v` → FAIL.
- [ ] **Step 3: Implement** modelos + `python manage.py makemigrations trips`, serializers, service, `duplicate`, export (agregar `pct_ciudad` a `CSV_FIELDNAMES` y `"% ciudad"` a `XLSX_HEADERS` tras "Distancia (km)").
- [ ] **Step 4: Run** `pytest` completo → PASS.
- [ ] **Step 5: Commit** `feat(trips): perfil de uso ciudad/carretera por viaje (Fase 25)`

---

### Task 4: Frontend — control "Perfil de uso" y notas

**Files:**
- Modify: `frontend/src/api/types.ts` (`Trip.city_share_percent: number | null`, `TripCreatePayload.city_share_percent?: number | null`, `TripVehicleResult.consumption_note: string`)
- Modify: `frontend/src/features/trips/CalculatorPage.tsx`
- Modify: `frontend/src/features/trips/TripsListPage.tsx`

**Interfaces:**
- Consumes: API de Task 3.

Comportamiento:
- CalculatorPage: casilla "Especificar perfil de uso" (desmarcada por defecto → no se envía `city_share_percent`). Marcada: `<input type="range" min=0 max=100 step=5>` inicial 50, con etiqueta `"{c} % ciudad / {100-c} % carretera"`.
- Resultados: si `consumption_note` no está vacía, mostrarla debajo de la fila del vehículo (texto pequeño).
- TripsListPage: si `city_share_percent !== null`, mostrar `"Perfil: {c} % ciudad"` junto a la distancia.

- [ ] **Step 1: Implement** tipos y UI.
- [ ] **Step 2: Verify** `cd frontend; npx tsc -b; npx oxlint; npx vite build` → sin errores.
- [ ] **Step 3: Verify manual** con backend corriendo: crear viaje 100 km, 30 % ciudad, Corolla (urban 10 / highway 16, 2.80) → costo 20.65; quitar el consumo de carretera → aparece la nota.
- [ ] **Step 4: Commit** `feat(frontend): perfil de uso en la calculadora (Fase 25)`

---

### Task 5: Documentación

**Files:**
- Modify: `docs/ROADMAP.md` (fila 25 → ✅ con resumen; sección de sesión 2026-12-18; quitar 25 de "Próximas fases"; anotar Google Maps como proveedor elegido para Fase 24)
- Modify: `CHANGELOG.md` (entrada Fase 25)

- [ ] **Step 1:** Actualizar ambos archivos.
- [ ] **Step 2: Commit** `docs: Fase 25 completada en roadmap y changelog`
