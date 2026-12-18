import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { getErrorMessage } from "../../api/errors";
import * as fuelApi from "../../api/fuel";
import type { FuelPrice, FuelType } from "../../api/types";
import { PageHeader } from "../../components/ui/PageHeader";

function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

export function FuelPricesPage() {
  const [prices, setPrices] = useState<FuelPrice[]>([]);
  const [fuelTypes, setFuelTypes] = useState<FuelType[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [fuelTypeId, setFuelTypeId] = useState("");
  const [pricePerUnit, setPricePerUnit] = useState("");
  const [validFrom, setValidFrom] = useState(todayIso());
  const [submitting, setSubmitting] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [priceList, fuelList] = await Promise.all([
        fuelApi.listFuelPrices(),
        fuelApi.listFuelTypes(),
      ]);
      setPrices(priceList);
      setFuelTypes(fuelList);
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudieron cargar los precios de combustible."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const fuelTypeName = (id: number) => fuelTypes.find((f) => f.id === id)?.name ?? id;

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await fuelApi.createFuelPrice({
        fuel_type: Number(fuelTypeId),
        price_per_unit: pricePerUnit,
        valid_from: validFrom,
      });
      setPricePerUnit("");
      await loadAll();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo guardar el precio. Verifica los datos ingresados."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <PageHeader
        title="Precios de combustible"
        description="El precio vigente de cada combustible se usa para calcular tus viajes."
      />

      <form onSubmit={handleSubmit}>
        <h2>Registrar precio</h2>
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
          Precio por litro/kWh
          <input
            type="number"
            step="0.0001"
            min="0"
            value={pricePerUnit}
            onChange={(e) => setPricePerUnit(e.target.value)}
            required
          />
        </label>
        <label>
          Válido desde
          <input
            type="date"
            value={validFrom}
            onChange={(e) => setValidFrom(e.target.value)}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Guardando..." : "Guardar precio"}
        </button>
      </form>

      <h2>Historial de precios</h2>
      {loading ? (
        <p aria-live="polite">Cargando...</p>
      ) : loadError ? (
        <p role="alert">
          {loadError}{" "}
          <button type="button" onClick={() => void loadAll()}>
            Reintentar
          </button>
        </p>
      ) : prices.length === 0 ? (
        <p>Todavía no has registrado ningún precio.</p>
      ) : (
        <ul>
          {prices.map((price) => (
            <li key={price.id}>
              {fuelTypeName(price.fuel_type)}: ${price.price_per_unit} (desde {price.valid_from})
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
