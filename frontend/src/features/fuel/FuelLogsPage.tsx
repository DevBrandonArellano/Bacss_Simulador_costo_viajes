import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as fuelLogsApi from "../../api/fuelLogs";
import * as vehiclesApi from "../../api/vehicles";
import type { FuelLog, Vehicle } from "../../api/types";

export function FuelLogsPage() {
  const { vehicleId } = useParams<{ vehicleId: string }>();
  const id = Number(vehicleId);

  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [logs, setLogs] = useState<FuelLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [odometerKm, setOdometerKm] = useState("");
  const [liters, setLiters] = useState("");
  const [pricePerLiter, setPricePerLiter] = useState("");
  const [fullTank, setFullTank] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [vehicleData, logsData] = await Promise.all([
        vehiclesApi.getVehicle(id),
        fuelLogsApi.listFuelLogs(id),
      ]);
      setVehicle(vehicleData);
      setLogs(logsData);
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudo cargar la información del vehículo."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const realConsumption = vehicle?.consumptions.find(
    (c) => c.source === "real" && c.is_computed
  );

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await fuelLogsApi.createFuelLog(id, {
        odometer_km: odometerKm,
        liters,
        price_per_liter: pricePerLiter,
        full_tank: fullTank,
      });
      setOdometerKm("");
      setLiters("");
      setPricePerLiter("");
      await load();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo registrar la carga. Verifica los datos ingresados."));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (logId: number) => {
    setError(null);
    try {
      await fuelLogsApi.deleteFuelLog(id, logId);
      await load();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo eliminar la carga."));
    }
  };

  if (loading) {
    return <p aria-live="polite">Cargando...</p>;
  }

  if (loadError) {
    return (
      <p role="alert">
        {loadError}{" "}
        <button type="button" onClick={() => void load()}>
          Reintentar
        </button>
      </p>
    );
  }

  return (
    <div>
      <p>
        <Link to="/vehicles">← Volver a mis vehículos</Link>
      </p>
      <h1>Cargas de combustible — {vehicle?.name}</h1>

      {realConsumption && (
        <p>
          Consumo real calculado: <strong>{realConsumption.value} km/L</strong>
        </p>
      )}

      <form onSubmit={handleSubmit}>
        <h2>Registrar carga</h2>
        <label>
          Kilometraje
          <input
            type="number"
            step="0.1"
            min="0"
            value={odometerKm}
            onChange={(e) => setOdometerKm(e.target.value)}
            required
          />
        </label>
        <label>
          Litros
          <input
            type="number"
            step="0.001"
            min="0.001"
            value={liters}
            onChange={(e) => setLiters(e.target.value)}
            required
          />
        </label>
        <label>
          Precio por litro
          <input
            type="number"
            step="0.0001"
            min="0"
            value={pricePerLiter}
            onChange={(e) => setPricePerLiter(e.target.value)}
            required
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={fullTank}
            onChange={(e) => setFullTank(e.target.checked)}
          />
          Tanque lleno
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Guardando..." : "Registrar carga"}
        </button>
      </form>

      <h2>Historial de cargas</h2>
      {logs.length === 0 ? (
        <p>Todavía no has registrado ninguna carga.</p>
      ) : (
        <ul>
          {logs.map((log) => (
            <li key={log.id}>
              {log.date} — {log.odometer_km} km, {log.liters} L (${log.total_cost}){" "}
              {log.full_tank ? "· tanque lleno" : "· parcial"}
              <button type="button" onClick={() => void handleDelete(log.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
