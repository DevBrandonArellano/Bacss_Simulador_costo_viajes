import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as fuelApi from "../../api/fuel";
import * as vehiclesApi from "../../api/vehicles";
import type { FuelType, Vehicle, VehicleType } from "../../api/types";

export function VehiclesPage() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [fuelTypes, setFuelTypes] = useState<FuelType[]>([]);
  const [vehicleTypes, setVehicleTypes] = useState<VehicleType[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [name, setName] = useState("");
  const [make, setMake] = useState("");
  const [model, setModel] = useState("");
  const [fuelTypeId, setFuelTypeId] = useState("");
  const [vehicleTypeId, setVehicleTypeId] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [vehicleList, fuelList, typeList] = await Promise.all([
        vehiclesApi.listVehicles(),
        fuelApi.listFuelTypes(),
        vehiclesApi.listVehicleTypes(),
      ]);
      setVehicles(vehicleList);
      setFuelTypes(fuelList);
      setVehicleTypes(typeList);
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudieron cargar tus vehículos."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await vehiclesApi.createVehicle({
        name,
        make,
        model,
        fuel_type: Number(fuelTypeId),
        vehicle_type: vehicleTypeId ? Number(vehicleTypeId) : null,
      });
      setName("");
      setMake("");
      setModel("");
      setFuelTypeId("");
      setVehicleTypeId("");
      await loadAll();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo crear el vehículo. Verifica los datos ingresados."));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: number) => {
    setError(null);
    try {
      await vehiclesApi.deleteVehicle(id);
      await loadAll();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo eliminar el vehículo."));
    }
  };

  return (
    <div>
      <p>
        <Link to="/">← Volver</Link>
      </p>
      <h1>Mis vehículos</h1>

      <form onSubmit={handleSubmit}>
        <h2>Agregar vehículo</h2>
        <label>
          Nombre
          <input value={name} onChange={(e) => setName(e.target.value)} required />
        </label>
        <label>
          Marca
          <input value={make} onChange={(e) => setMake(e.target.value)} />
        </label>
        <label>
          Modelo
          <input value={model} onChange={(e) => setModel(e.target.value)} />
        </label>
        <label>
          Combustible
          <select value={fuelTypeId} onChange={(e) => setFuelTypeId(e.target.value)} required>
            <option value="" disabled>
              Selecciona...
            </option>
            {fuelTypes.map((fuel) => (
              <option key={fuel.id} value={fuel.id}>
                {fuel.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Tipo de vehículo
          <select value={vehicleTypeId} onChange={(e) => setVehicleTypeId(e.target.value)}>
            <option value="">(sin especificar)</option>
            {vehicleTypes.map((type) => (
              <option key={type.id} value={type.id}>
                {type.name}
              </option>
            ))}
          </select>
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Guardando..." : "Agregar vehículo"}
        </button>
      </form>

      <h2>Vehículos registrados</h2>
      {loading ? (
        <p aria-live="polite">Cargando...</p>
      ) : loadError ? (
        <p role="alert">
          {loadError}{" "}
          <button type="button" onClick={() => void loadAll()}>
            Reintentar
          </button>
        </p>
      ) : vehicles.length === 0 ? (
        <p>Todavía no has registrado ningún vehículo.</p>
      ) : (
        <ul>
          {vehicles.map((vehicle) => (
            <li key={vehicle.id}>
              {vehicle.name} — {vehicle.make} {vehicle.model}{" "}
              <Link to={`/vehicles/${vehicle.id}/fuel-logs`}>Cargas de combustible</Link>{" "}
              <Link to={`/vehicles/${vehicle.id}/ownership`}>
                Mantenimiento / seguro / TCO
              </Link>
              <button type="button" onClick={() => void handleDelete(vehicle.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
