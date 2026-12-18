import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as fuelApi from "../../api/fuel";
import * as fuelLogsApi from "../../api/fuelLogs";
import * as vehiclesApi from "../../api/vehicles";
import type { FuelLog, FuelType, Vehicle } from "../../api/types";
import { CONSUMPTION_UNIT_LABELS, findFuelType, isElectric } from "../vehicles/consumptionUnits";

export function FuelLogsPage() {
  const { vehicleId } = useParams<{ vehicleId: string }>();
  const id = Number(vehicleId);

  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [fuelTypes, setFuelTypes] = useState<FuelType[]>([]);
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
      const [vehicleData, fuelTypesData, logsData] = await Promise.all([
        vehiclesApi.getVehicle(id),
        fuelApi.listFuelTypes(),
        fuelLogsApi.listFuelLogs(id),
      ]);
      setVehicle(vehicleData);
      setFuelTypes(fuelTypesData);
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
  const fuelType = findFuelType(fuelTypes, vehicle?.fuel_type);
  const electric = isElectric(fuelType?.energy_type);
  const amountLabel = electric ? "kWh cargados" : "Litros";
  const priceLabel = electric ? "Precio por kWh" : "Precio por litro";
  const amountUnit = electric ? "kWh" : "L";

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
      <Link to="/vehicles" className="back-link">
        ← Mis vehículos
      </Link>
      <h1>
        {electric ? "Cargas de electricidad" : "Cargas de combustible"} — {vehicle?.name}
        {electric && <span className="energy-badge">Eléctrico</span>}
      </h1>
      {fuelType?.energy_type === "hybrid" && (
        <p>
          Vehículo híbrido: este historial registra las cargas de combustible líquido. Para
          registrar consumo eléctrico (si es un híbrido enchufable), usa{" "}
          <Link to={`/vehicles/${id}/consumption`}>Consumo</Link>.
        </p>
      )}

      {realConsumption && (
        <p>
          Consumo real calculado:{" "}
          <strong>
            {realConsumption.value} {CONSUMPTION_UNIT_LABELS[realConsumption.unit]}
          </strong>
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
          {amountLabel}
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
          {priceLabel}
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
          {electric ? "Carga completa (100%)" : "Tanque lleno"}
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
              {log.date} — {log.odometer_km} km, {log.liters} {amountUnit} (${log.total_cost}){" "}
              {log.full_tank
                ? electric
                  ? "· carga completa"
                  : "· tanque lleno"
                : "· parcial"}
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
