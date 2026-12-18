import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import * as vehicleConsumptionApi from "../../api/vehicleConsumption";
import { getErrorMessage } from "../../api/errors";
import * as fuelApi from "../../api/fuel";
import * as vehiclesApi from "../../api/vehicles";
import type { FuelType, Vehicle, VehicleType } from "../../api/types";
import {
  CONSUMPTION_UNIT_LABELS,
  consumptionUnitGroups,
  defaultConsumptionUnit,
  findFuelType,
  isElectric,
  type ConsumptionUnitValue,
} from "./consumptionUnits";
import { PageHeader } from "../../components/ui/PageHeader";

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
  const [consumptionUnit, setConsumptionUnit] = useState<ConsumptionUnitValue | "">("");
  const [consumptionValue, setConsumptionValue] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const selectedFuelType = findFuelType(fuelTypes, fuelTypeId ? Number(fuelTypeId) : undefined);
  const unitGroups = useMemo(
    () => consumptionUnitGroups(selectedFuelType?.energy_type),
    [selectedFuelType]
  );

  // When the chosen fuel type changes, reset the consumption unit to a
  // sensible default for that energy type instead of leaving a stale
  // selection from a different fuel (e.g. km/L left over after switching
  // to an electric fuel type) — this is the "eligiendo eléctrico/híbrido
  // determina qué unidad se pide" behavior for Fase 27.
  useEffect(() => {
    setConsumptionUnit(defaultConsumptionUnit(selectedFuelType?.energy_type));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedFuelType?.energy_type]);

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
      const vehicle = await vehiclesApi.createVehicle({
        name,
        make,
        model,
        fuel_type: Number(fuelTypeId),
        vehicle_type: vehicleTypeId ? Number(vehicleTypeId) : null,
      });
      if (consumptionValue && consumptionUnit) {
        try {
          await vehicleConsumptionApi.createVehicleConsumption(vehicle.id, {
            source: "official",
            unit: consumptionUnit,
            value: consumptionValue,
          });
        } catch (err) {
          // The vehicle was created successfully; only the consumption
          // step failed. Report it distinctly instead of implying the
          // whole vehicle creation failed, and let the user add it later
          // from "Consumo".
          setError(
            getErrorMessage(
              err,
              "El vehículo se creó, pero no se pudo guardar su consumo. Puedes agregarlo desde \"Consumo\"."
            )
          );
        }
      }
      setName("");
      setMake("");
      setModel("");
      setFuelTypeId("");
      setVehicleTypeId("");
      setConsumptionValue("");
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
      <PageHeader title="Mis vehículos" description="Registra tus vehículos y su consumo para poder compararlos." />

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

        <fieldset>
          <legend>Consumo oficial (opcional)</legend>
          <p>
            {selectedFuelType && isElectric(selectedFuelType.energy_type)
              ? "Este vehículo es eléctrico: registra su consumo en km/kWh o kWh/100km."
              : selectedFuelType?.energy_type === "hybrid"
                ? "Este vehículo es híbrido: puedes registrar su consumo de combustible, de electricidad, o ambos con entradas separadas más adelante."
                : "El consumo oficial del fabricante (o el que tú conozcas) — puedes agregarlo o ajustarlo más tarde desde \"Consumo\"."}
          </p>
          <label>
            Unidad de consumo
            <select
              value={consumptionUnit}
              onChange={(e) => setConsumptionUnit(e.target.value as ConsumptionUnitValue)}
            >
              {unitGroups.map((group) => (
                <optgroup key={group.label} label={group.label}>
                  {group.units.map((unit) => (
                    <option key={unit} value={unit}>
                      {CONSUMPTION_UNIT_LABELS[unit]}
                    </option>
                  ))}
                </optgroup>
              ))}
            </select>
          </label>
          <label>
            Valor
            <input
              type="number"
              step="0.0001"
              min="0.0001"
              value={consumptionValue}
              onChange={(e) => setConsumptionValue(e.target.value)}
              placeholder={
                consumptionUnit ? `p. ej. en ${CONSUMPTION_UNIT_LABELS[consumptionUnit]}` : undefined
              }
            />
          </label>
        </fieldset>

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
          {vehicles.map((vehicle) => {
            const fuelType = findFuelType(fuelTypes, vehicle.fuel_type);
            return (
              <li key={vehicle.id}>
                {vehicle.name} — {vehicle.make} {vehicle.model}
                {fuelType && fuelType.energy_type !== "liquid" && (
                  <span className="energy-badge">
                    {fuelType.energy_type === "electric" ? "Eléctrico" : "Híbrido"}
                  </span>
                )}{" "}
                <Link to={`/vehicles/${vehicle.id}/consumption`}>Consumo</Link>{" "}
                <Link to={`/vehicles/${vehicle.id}/fuel-logs`}>Cargas de combustible</Link>{" "}
                <Link to={`/vehicles/${vehicle.id}/ownership`}>
                  Mantenimiento / seguro / TCO
                </Link>
                <button type="button" onClick={() => void handleDelete(vehicle.id)}>
                  Eliminar
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
