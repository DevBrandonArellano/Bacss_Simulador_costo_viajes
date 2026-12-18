import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import * as analyticsApi from "../../api/analytics";
import { getErrorMessage } from "../../api/errors";
import * as vehiclesApi from "../../api/vehicles";
import type { BreakEvenResult, ProjectionResult, ScenarioResult, Vehicle } from "../../api/types";
import { PageHeader } from "../../components/ui/PageHeader";

function ProjectionForm({ vehicles }: { vehicles: Vehicle[] }) {
  const [vehicleId, setVehicleId] = useState("");
  const [oneWayKm, setOneWayKm] = useState("");
  const [roundTrip, setRoundTrip] = useState(true);
  const [occurrencesPerMonth, setOccurrencesPerMonth] = useState("22");
  const [result, setResult] = useState<ProjectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    try {
      setResult(
        await analyticsApi.getProjection({
          vehicle_id: Number(vehicleId),
          one_way_km: oneWayKm,
          round_trip: roundTrip,
          occurrences_per_month: Number(occurrencesPerMonth),
        })
      );
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "No se pudo calcular la proyección. Verifica que el vehículo tenga consumo y precio configurados."
        )
      );
    }
  };

  return (
    <section>
      <h2>Proyección mensual / anual</h2>
      <p>Ej: Casa → Trabajo, 15 km ida, ida y vuelta, 22 veces al mes.</p>
      <form onSubmit={handleSubmit}>
        <label>
          Vehículo
          <select value={vehicleId} onChange={(e) => setVehicleId(e.target.value)} required>
            <option value="" disabled>
              Selecciona...
            </option>
            {vehicles.map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Distancia de ida (km)
          <input
            type="number"
            step="0.01"
            min="0"
            value={oneWayKm}
            onChange={(e) => setOneWayKm(e.target.value)}
            required
          />
        </label>
        <label>
          <input type="checkbox" checked={roundTrip} onChange={(e) => setRoundTrip(e.target.checked)} />
          Ida y vuelta
        </label>
        <label>
          Veces al mes
          <input
            type="number"
            min="1"
            value={occurrencesPerMonth}
            onChange={(e) => setOccurrencesPerMonth(e.target.value)}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit">Calcular proyección</button>
      </form>
      {result && (
        <p>
          <strong>{result.vehicle_name}</strong> — Mensual: {result.monthly.distance_km} km, $
          {result.monthly.cost} · Anual: {result.annual.distance_km} km, ${result.annual.cost}
        </p>
      )}
    </section>
  );
}

function BreakEvenForm({ vehicles }: { vehicles: Vehicle[] }) {
  const [vehicleAId, setVehicleAId] = useState("");
  const [vehicleBId, setVehicleBId] = useState("");
  const [priceDifference, setPriceDifference] = useState("");
  const [result, setResult] = useState<BreakEvenResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    try {
      setResult(
        await analyticsApi.getBreakEven({
          vehicle_a: { vehicle_id: Number(vehicleAId) },
          vehicle_b: { vehicle_id: Number(vehicleBId) },
          price_difference: priceDifference || null,
        })
      );
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "No se pudo calcular el punto de equilibrio. El vehículo B debe ser el más caro de comprar (o envía la diferencia de precio manualmente), y ambos deben tener consumo y precio configurados."
        )
      );
    }
  };

  return (
    <section>
      <h2>Punto de equilibrio de compra</h2>
      <p>
        ¿Cuántos km necesito recorrer para que el vehículo B (más caro, más eficiente) compense su
        precio extra frente al A?
      </p>
      <form onSubmit={handleSubmit}>
        <label>
          Vehículo A (más barato de comprar)
          <select value={vehicleAId} onChange={(e) => setVehicleAId(e.target.value)} required>
            <option value="" disabled>
              Selecciona...
            </option>
            {vehicles.map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Vehículo B (más caro de comprar)
          <select value={vehicleBId} onChange={(e) => setVehicleBId(e.target.value)} required>
            <option value="" disabled>
              Selecciona...
            </option>
            {vehicles.map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Diferencia de precio (opcional — si se omite, se usa purchase_price de cada vehículo)
          <input
            type="number"
            step="0.01"
            min="0"
            value={priceDifference}
            onChange={(e) => setPriceDifference(e.target.value)}
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit">Calcular punto de equilibrio</button>
      </form>
      {result && (
        <p>
          {result.vehicle_a.name}: ${result.vehicle_a.cost_per_km}/km · {result.vehicle_b.name}: $
          {result.vehicle_b.cost_per_km}/km · Diferencia de precio: ${result.price_difference} ·{" "}
          {result.breakeven_km !== null ? (
            <strong>Punto de equilibrio: {result.breakeven_km} km</strong>
          ) : (
            <strong>El vehículo B no ahorra combustible frente al A; no hay punto de equilibrio.</strong>
          )}
        </p>
      )}
    </section>
  );
}

function ScenarioForm({ vehicles }: { vehicles: Vehicle[] }) {
  const [vehicleId, setVehicleId] = useState("");
  const [oneWayKm, setOneWayKm] = useState("");
  const [roundTrip, setRoundTrip] = useState(true);
  const [occurrencesPerMonth, setOccurrencesPerMonth] = useState("22");
  const [maintenanceCostPerKm, setMaintenanceCostPerKm] = useState("");
  const [result, setResult] = useState<ScenarioResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    try {
      setResult(
        await analyticsApi.getScenarios({
          vehicle_id: Number(vehicleId),
          one_way_km: oneWayKm,
          round_trip: roundTrip,
          occurrences_per_month: Number(occurrencesPerMonth),
          maintenance_cost_per_km: maintenanceCostPerKm || null,
        })
      );
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "No se pudo calcular el rango de escenarios. Verifica que el vehículo tenga consumo y precio configurados."
        )
      );
    }
  };

  return (
    <section>
      <h2>Rango de escenarios (optimista / normal / pesimista)</h2>
      <p>
        El mismo viaje recurrente, proyectado con variaciones de consumo, precio de combustible y
        mantenimiento, para ver un rango de gasto mensual en vez de un único número.
      </p>
      <form onSubmit={handleSubmit}>
        <label>
          Vehículo
          <select value={vehicleId} onChange={(e) => setVehicleId(e.target.value)} required>
            <option value="" disabled>
              Selecciona...
            </option>
            {vehicles.map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Distancia de ida (km)
          <input
            type="number"
            step="0.01"
            min="0"
            value={oneWayKm}
            onChange={(e) => setOneWayKm(e.target.value)}
            required
          />
        </label>
        <label>
          <input type="checkbox" checked={roundTrip} onChange={(e) => setRoundTrip(e.target.checked)} />
          Ida y vuelta
        </label>
        <label>
          Veces al mes
          <input
            type="number"
            min="1"
            value={occurrencesPerMonth}
            onChange={(e) => setOccurrencesPerMonth(e.target.value)}
            required
          />
        </label>
        <label>
          Costo de mantenimiento por km (opcional — si se omite, se usa el costo/km real del vehículo)
          <input
            type="number"
            step="0.0001"
            min="0"
            value={maintenanceCostPerKm}
            onChange={(e) => setMaintenanceCostPerKm(e.target.value)}
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit">Calcular escenarios</button>
      </form>
      {result && (
        <table>
          <caption>
            {result.vehicle_name} — {result.distance_km_per_month} km/mes, mantenimiento $
            {result.maintenance_cost_per_km}/km
          </caption>
          <thead>
            <tr>
              <th scope="col"></th>
              <th scope="col">Optimista</th>
              <th scope="col">Normal</th>
              <th scope="col">Pesimista</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">Combustible</th>
              <td>${result.optimistic.fuel_cost}</td>
              <td>${result.normal.fuel_cost}</td>
              <td>${result.pessimistic.fuel_cost}</td>
            </tr>
            <tr>
              <th scope="row">Mantenimiento</th>
              <td>${result.optimistic.maintenance_cost}</td>
              <td>${result.normal.maintenance_cost}</td>
              <td>${result.pessimistic.maintenance_cost}</td>
            </tr>
            <tr>
              <th scope="row">Total</th>
              <td>
                <strong>${result.optimistic.total_cost}</strong>
              </td>
              <td>
                <strong>${result.normal.total_cost}</strong>
              </td>
              <td>
                <strong>${result.pessimistic.total_cost}</strong>
              </td>
            </tr>
          </tbody>
        </table>
      )}
    </section>
  );
}

export function AnalysisPage() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      setVehicles(await vehiclesApi.listVehicles());
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudieron cargar tus vehículos."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  return (
    <div>
      <PageHeader
        title="Proyección y punto de equilibrio"
        description="Proyecta tus gastos, compara vehículos a largo plazo y simula escenarios."
      />

      {loading ? (
        <p aria-live="polite">Cargando...</p>
      ) : loadError ? (
        <p role="alert">
          {loadError}{" "}
          <button type="button" onClick={() => void load()}>
            Reintentar
          </button>
        </p>
      ) : vehicles.length === 0 ? (
        <p>
          No tienes vehículos registrados. <Link to="/vehicles">Agrega uno.</Link>
        </p>
      ) : (
        <>
          <ProjectionForm vehicles={vehicles} />
          <BreakEvenForm vehicles={vehicles} />
          <ScenarioForm vehicles={vehicles} />
        </>
      )}
    </div>
  );
}
