import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as tripsApi from "../../api/trips";
import * as vehiclesApi from "../../api/vehicles";
import type { Trip, Vehicle } from "../../api/types";

export function CalculatorPage() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loadingVehicles, setLoadingVehicles] = useState(true);

  const [origin, setOrigin] = useState("");
  const [destination, setDestination] = useState("");
  const [oneWayKm, setOneWayKm] = useState("");
  const [roundTrip, setRoundTrip] = useState(false);
  const [selectedVehicleIds, setSelectedVehicleIds] = useState<number[]>([]);

  const [result, setResult] = useState<Trip | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [calculating, setCalculating] = useState(false);

  useEffect(() => {
    (async () => {
      setLoadingVehicles(true);
      try {
        setVehicles(await vehiclesApi.listVehicles());
      } finally {
        setLoadingVehicles(false);
      }
    })();
  }, []);

  const toggleVehicle = (id: number) => {
    setSelectedVehicleIds((current) =>
      current.includes(id) ? current.filter((v) => v !== id) : [...current, id]
    );
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    setCalculating(true);
    try {
      const trip = await tripsApi.createTrip({
        origin,
        destination,
        one_way_km: oneWayKm,
        round_trip: roundTrip,
        vehicles: selectedVehicleIds.map((vehicle_id) => ({ vehicle_id })),
      });
      setResult(trip);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "No se pudo calcular el viaje. Verifica que cada vehículo tenga consumo y precio de combustible configurados."
        )
      );
    } finally {
      setCalculating(false);
    }
  };

  const cheapest = result?.vehicle_results.find(
    (r) => r.vehicle.id === result.cheapest_vehicle_id
  );

  return (
    <div>
      <p>
        <Link to="/">← Volver</Link>
      </p>
      <h1>¿Cuánto cuesta tu viaje?</h1>

      <form onSubmit={handleSubmit}>
        <label>
          Origen
          <input value={origin} onChange={(e) => setOrigin(e.target.value)} />
        </label>
        <label>
          Destino
          <input value={destination} onChange={(e) => setDestination(e.target.value)} />
        </label>
        <label>
          Distancia (km)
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
          <input
            type="checkbox"
            checked={roundTrip}
            onChange={(e) => setRoundTrip(e.target.checked)}
          />
          Ida y vuelta
        </label>

        <fieldset>
          <legend>Vehículos</legend>
          {loadingVehicles ? (
            <p>Cargando...</p>
          ) : vehicles.length === 0 ? (
            <p>
              No tienes vehículos registrados. <Link to="/vehicles">Agrega uno.</Link>
            </p>
          ) : (
            vehicles.map((vehicle) => (
              <label key={vehicle.id}>
                <input
                  type="checkbox"
                  checked={selectedVehicleIds.includes(vehicle.id)}
                  onChange={() => toggleVehicle(vehicle.id)}
                />
                {vehicle.name}
              </label>
            ))
          )}
        </fieldset>

        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={calculating || selectedVehicleIds.length === 0}>
          {calculating ? "Calculando..." : "CALCULAR"}
        </button>
      </form>

      {result && (
        <section>
          <h2>Resultado</h2>
          <ul>
            {result.vehicle_results.map((r) => (
              <li key={r.id}>
                <strong>{r.vehicle.name}</strong>: ${r.fuel_cost}
                {r.vehicle.id === result.cheapest_vehicle_id && " 🏆"}
              </li>
            ))}
          </ul>
          {cheapest && (
            <p>
              🏆 {cheapest.vehicle.name} es el más económico. Ahorras $
              {result.savings_vs_most_expensive} frente al más caro.
            </p>
          )}
          <p>Distancia total: {result.total_distance_km} km</p>
        </section>
      )}
    </div>
  );
}
