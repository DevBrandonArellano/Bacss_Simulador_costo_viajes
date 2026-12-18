import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as maintenanceApi from "../../api/maintenance";
import * as ownershipApi from "../../api/ownership";
import * as vehiclesApi from "../../api/vehicles";
import type {
  Insurance,
  MaintenanceCostPerKm,
  MaintenanceRecord,
  MaintenanceType,
  Tax,
  TcoResult,
  Vehicle,
} from "../../api/types";
import { PageHeader } from "../../components/ui/PageHeader";

export function VehicleOwnershipPage() {
  const { vehicleId } = useParams<{ vehicleId: string }>();
  const id = Number(vehicleId);

  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [maintenanceTypes, setMaintenanceTypes] = useState<MaintenanceType[]>([]);
  const [records, setRecords] = useState<MaintenanceRecord[]>([]);
  const [costPerKm, setCostPerKm] = useState<MaintenanceCostPerKm | null>(null);
  const [insurances, setInsurances] = useState<Insurance[]>([]);
  const [taxes, setTaxes] = useState<Tax[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const [maintenanceTypeId, setMaintenanceTypeId] = useState("");
  const [service, setService] = useState("");
  const [date, setDate] = useState("");
  const [odometerKm, setOdometerKm] = useState("");
  const [cost, setCost] = useState("");

  const [company, setCompany] = useState("");
  const [premium, setPremium] = useState("");
  const [startDate, setStartDate] = useState("");

  const [taxName, setTaxName] = useState("");
  const [taxAmount, setTaxAmount] = useState("");
  const [taxDate, setTaxDate] = useState("");

  const [annualKm, setAnnualKm] = useState("12000");
  const [tco, setTco] = useState<TcoResult | null>(null);
  const [tcoError, setTcoError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [vehicleData, typesData, recordsData, costData, insurancesData, taxesData] =
        await Promise.all([
          vehiclesApi.getVehicle(id),
          maintenanceApi.listMaintenanceTypes(),
          maintenanceApi.listMaintenanceRecords(id),
          maintenanceApi.getMaintenanceCostPerKm(id),
          ownershipApi.listInsurances(id),
          ownershipApi.listTaxes(id),
        ]);
      setVehicle(vehicleData);
      setMaintenanceTypes(typesData);
      setRecords(recordsData);
      setCostPerKm(costData);
      setInsurances(insurancesData);
      setTaxes(taxesData);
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

  const handleAddMaintenance = async (event: FormEvent) => {
    event.preventDefault();
    setActionError(null);
    try {
      await maintenanceApi.createMaintenanceRecord(id, {
        maintenance_type: maintenanceTypeId ? Number(maintenanceTypeId) : null,
        service: maintenanceTypeId ? undefined : service,
        date,
        odometer_km: odometerKm,
        cost,
      });
      setService("");
      setDate("");
      setOdometerKm("");
      setCost("");
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo registrar el mantenimiento."));
    }
  };

  const handleDeleteMaintenance = async (recordId: number) => {
    setActionError(null);
    try {
      await maintenanceApi.deleteMaintenanceRecord(id, recordId);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo eliminar el registro de mantenimiento."));
    }
  };

  const handleAddInsurance = async (event: FormEvent) => {
    event.preventDefault();
    setActionError(null);
    try {
      await ownershipApi.createInsurance(id, {
        company,
        premium,
        periodicity: "annual",
        start_date: startDate,
      });
      setCompany("");
      setPremium("");
      setStartDate("");
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo agregar el seguro."));
    }
  };

  const handleDeleteInsurance = async (insuranceId: number) => {
    setActionError(null);
    try {
      await ownershipApi.deleteInsurance(id, insuranceId);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo eliminar el seguro."));
    }
  };

  const handleAddTax = async (event: FormEvent) => {
    event.preventDefault();
    setActionError(null);
    try {
      await ownershipApi.createTax(id, {
        name: taxName,
        amount: taxAmount,
        periodicity: "annual",
        paid_date: taxDate,
      });
      setTaxName("");
      setTaxAmount("");
      setTaxDate("");
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo agregar el impuesto."));
    }
  };

  const handleDeleteTax = async (taxId: number) => {
    setActionError(null);
    try {
      await ownershipApi.deleteTax(id, taxId);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo eliminar el impuesto."));
    }
  };

  const handleCalculateTco = async (event: FormEvent) => {
    event.preventDefault();
    setTcoError(null);
    try {
      setTco(await ownershipApi.getTco(id, annualKm));
    } catch (err) {
      setTcoError(getErrorMessage(err, "No se pudo calcular el TCO. Verifica los km anuales."));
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
      <PageHeader
        title={`Mantenimiento, seguro y TCO — ${vehicle?.name ?? ""}`}
        description="Costos de mantener el vehículo y su costo total de propiedad."
      />

      {actionError && <p role="alert">{actionError}</p>}

      <section>
        <h2>Mantenimiento</h2>
        {costPerKm && (
          <p>
            Costo real: <strong>${costPerKm.total_cost}</strong> en {costPerKm.odometer_span_km} km
            {costPerKm.cost_per_km !== null && (
              <> (${costPerKm.cost_per_km}/km)</>
            )}
          </p>
        )}
        <form onSubmit={handleAddMaintenance}>
          <label>
            Tipo
            <select
              value={maintenanceTypeId}
              onChange={(e) => setMaintenanceTypeId(e.target.value)}
            >
              <option value="">(otro / describir abajo)</option>
              {maintenanceTypes.map((type) => (
                <option key={type.id} value={type.id}>
                  {type.name}
                </option>
              ))}
            </select>
          </label>
          {!maintenanceTypeId && (
            <label>
              Descripción
              <input value={service} onChange={(e) => setService(e.target.value)} />
            </label>
          )}
          <label>
            Fecha
            <input type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
          </label>
          <label>
            Kilometraje
            <input
              type="number"
              step="0.1"
              value={odometerKm}
              onChange={(e) => setOdometerKm(e.target.value)}
              required
            />
          </label>
          <label>
            Costo
            <input
              type="number"
              step="0.01"
              value={cost}
              onChange={(e) => setCost(e.target.value)}
              required
            />
          </label>
          <button type="submit">Registrar mantenimiento</button>
        </form>
        <ul>
          {records.map((record) => (
            <li key={record.id}>
              {record.date} — {record.service || "servicio de catálogo"} — {record.odometer_km} km
              (${record.cost})
              <button type="button" onClick={() => void handleDeleteMaintenance(record.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Seguro</h2>
        <form onSubmit={handleAddInsurance}>
          <input
            placeholder="Compañía"
            value={company}
            onChange={(e) => setCompany(e.target.value)}
            required
          />
          <input
            type="number"
            step="0.01"
            placeholder="Prima anual"
            value={premium}
            onChange={(e) => setPremium(e.target.value)}
            required
          />
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            required
          />
          <button type="submit">Agregar seguro</button>
        </form>
        <ul>
          {insurances.map((insurance) => (
            <li key={insurance.id}>
              {insurance.company} — ${insurance.premium}/{insurance.periodicity} desde{" "}
              {insurance.start_date}
              <button type="button" onClick={() => void handleDeleteInsurance(insurance.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Impuestos / matrícula</h2>
        <form onSubmit={handleAddTax}>
          <input
            placeholder="Nombre (ej. Matrícula)"
            value={taxName}
            onChange={(e) => setTaxName(e.target.value)}
            required
          />
          <input
            type="number"
            step="0.01"
            placeholder="Monto"
            value={taxAmount}
            onChange={(e) => setTaxAmount(e.target.value)}
            required
          />
          <input
            type="date"
            value={taxDate}
            onChange={(e) => setTaxDate(e.target.value)}
            required
          />
          <button type="submit">Agregar impuesto</button>
        </form>
        <ul>
          {taxes.map((tax) => (
            <li key={tax.id}>
              {tax.name} — ${tax.amount}/{tax.periodicity} ({tax.paid_date})
              <button type="button" onClick={() => void handleDeleteTax(tax.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Costo total de propiedad (TCO)</h2>
        <form onSubmit={handleCalculateTco}>
          <label>
            Kilómetros anuales estimados
            <input
              type="number"
              step="1"
              min="1"
              value={annualKm}
              onChange={(e) => setAnnualKm(e.target.value)}
              required
            />
          </label>
          <button type="submit">Calcular TCO</button>
        </form>
        {tcoError && <p role="alert">{tcoError}</p>}
        {tco && (
          <div>
            <p>
              Combustible: ${tco.breakdown.fuel ?? "—"}/km · Mantenimiento: $
              {tco.breakdown.maintenance ?? "—"}/km · Seguro: ${tco.breakdown.insurance ?? "—"}/km
              · Impuestos: ${tco.breakdown.tax ?? "—"}/km · Depreciación: $
              {tco.breakdown.depreciation ?? "—"}/km
            </p>
            <p>
              <strong>Total: ${tco.total_cost_per_km}/km</strong> — estimado $
              {tco.estimated_annual_cost}/año
            </p>
          </div>
        )}
      </section>
    </div>
  );
}
