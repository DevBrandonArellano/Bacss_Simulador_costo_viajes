import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as fuelApi from "../../api/fuel";
import * as vehicleConsumptionApi from "../../api/vehicleConsumption";
import * as vehiclesApi from "../../api/vehicles";
import type { FuelType, Vehicle, VehicleConsumption } from "../../api/types";
import {
  CONSUMPTION_UNIT_LABELS,
  consumptionUnitGroups,
  defaultConsumptionUnit,
  findFuelType,
  isElectric,
  type ConsumptionUnitValue,
} from "./consumptionUnits";

const SOURCE_LABELS: Record<VehicleConsumption["source"], string> = {
  official: "Oficial (fabricante)",
  real: "Real (calculado)",
  custom: "Personalizado",
};

const SCENARIO_LABELS: Record<VehicleConsumption["scenario"], string> = {
  urban: "Urbano",
  highway: "Carretera",
  mixed: "Mixto",
  "": "(sin especificar)",
};

export function VehicleConsumptionPage() {
  const { vehicleId } = useParams<{ vehicleId: string }>();
  const id = Number(vehicleId);

  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [fuelTypes, setFuelTypes] = useState<FuelType[]>([]);
  const [consumptions, setConsumptions] = useState<VehicleConsumption[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [source, setSource] = useState<VehicleConsumption["source"]>("official");
  const [scenario, setScenario] = useState<VehicleConsumption["scenario"]>("");
  const [unit, setUnit] = useState<ConsumptionUnitValue | "">("");
  const [value, setValue] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const fuelType = findFuelType(fuelTypes, vehicle?.fuel_type);
  const unitGroups = useMemo(() => consumptionUnitGroups(fuelType?.energy_type), [fuelType]);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [vehicleData, fuelTypesData, consumptionsData] = await Promise.all([
        vehiclesApi.getVehicle(id),
        fuelApi.listFuelTypes(),
        vehicleConsumptionApi.listVehicleConsumptions(id),
      ]);
      setVehicle(vehicleData);
      setFuelTypes(fuelTypesData);
      setConsumptions(consumptionsData);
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

  // Once we know the vehicle's fuel type, default the unit selector to
  // the natural first option for its energy type (Fase 27: electric →
  // km/kWh, not a leftover km/L default meant for combustion vehicles).
  useEffect(() => {
    if (fuelType) {
      setUnit((current) => current || defaultConsumptionUnit(fuelType.energy_type));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fuelType?.energy_type]);

  const handleAdd = async (event: FormEvent) => {
    event.preventDefault();
    if (!unit) {
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      await vehicleConsumptionApi.createVehicleConsumption(id, {
        source,
        scenario,
        unit,
        value,
      });
      setValue("");
      await load();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo registrar el consumo. Verifica el valor ingresado."));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (consumptionId: number) => {
    setError(null);
    try {
      await vehicleConsumptionApi.deleteVehicleConsumption(id, consumptionId);
      await load();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo eliminar el registro de consumo."));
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
        Consumo — {vehicle?.name}
        {fuelType && isElectric(fuelType.energy_type) && (
          <span className="energy-badge">Eléctrico</span>
        )}
        {fuelType?.energy_type === "hybrid" && <span className="energy-badge">Híbrido</span>}
      </h1>

      {fuelType && isElectric(fuelType.energy_type) ? (
        <p>
          Este vehículo funciona con electricidad: registra su consumo en km/kWh o kWh/100km en
          vez de las unidades de combustible tradicionales.
        </p>
      ) : fuelType?.energy_type === "hybrid" ? (
        <p>
          Este vehículo es híbrido: puedes registrar entradas de consumo de combustible
          (km/L, L/100km, mpg) y de electricidad (km/kWh, kWh/100km) por separado.
        </p>
      ) : null}

      <form onSubmit={handleAdd} aria-busy={submitting}>
        <h2>Registrar consumo</h2>
        <label>
          Fuente
          <select
            value={source}
            onChange={(e) => setSource(e.target.value as VehicleConsumption["source"])}
          >
            {(Object.keys(SOURCE_LABELS) as VehicleConsumption["source"][]).map((s) => (
              <option key={s} value={s}>
                {SOURCE_LABELS[s]}
              </option>
            ))}
          </select>
        </label>
        <label>
          Escenario
          <select
            value={scenario}
            onChange={(e) => setScenario(e.target.value as VehicleConsumption["scenario"])}
          >
            {(Object.keys(SCENARIO_LABELS) as VehicleConsumption["scenario"][]).map((s) => (
              <option key={s || "none"} value={s}>
                {SCENARIO_LABELS[s]}
              </option>
            ))}
          </select>
        </label>
        <label>
          Unidad de consumo
          <select value={unit} onChange={(e) => setUnit(e.target.value as ConsumptionUnitValue)}>
            {unitGroups.map((group) => (
              <optgroup key={group.label} label={group.label}>
                {group.units.map((u) => (
                  <option key={u} value={u}>
                    {CONSUMPTION_UNIT_LABELS[u]}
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
            value={value}
            onChange={(e) => setValue(e.target.value)}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Guardando..." : "Registrar consumo"}
        </button>
      </form>

      <h2>Consumos registrados</h2>
      {consumptions.length === 0 ? (
        <p>Todavía no has registrado ningún consumo para este vehículo.</p>
      ) : (
        <ul>
          {consumptions.map((c) => (
            <li key={c.id}>
              {SOURCE_LABELS[c.source]} — {c.value} {CONSUMPTION_UNIT_LABELS[c.unit]}
              {c.scenario && ` (${SCENARIO_LABELS[c.scenario]})`}
              {c.is_computed && " · auto-calculado desde cargas de combustible"}
              <button type="button" onClick={() => void handleDelete(c.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
