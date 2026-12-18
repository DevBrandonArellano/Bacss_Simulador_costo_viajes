import { FileSpreadsheet, FileText } from "lucide-react";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import * as costsApi from "../../api/costs";
import { getErrorMessage } from "../../api/errors";
import * as tripsApi from "../../api/trips";
import type { Trip, TripAdditionalCost } from "../../api/types";
import { Button } from "../../components/ui/Button";
import { PageHeader } from "../../components/ui/PageHeader";

function TripCosts({ trip, onChanged }: { trip: Trip; onChanged: () => void }) {
  const [category, setCategory] = useState<TripAdditionalCost["category"]>("toll");
  const [name, setName] = useState("");
  const [amount, setAmount] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAdd = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await costsApi.createTripCost(trip.id, { category, name, amount });
      setName("");
      setAmount("");
      onChanged();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo agregar el costo. Verifica el monto ingresado."));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (costId: number) => {
    setError(null);
    try {
      await costsApi.deleteTripCost(trip.id, costId);
      onChanged();
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo eliminar el costo."));
    }
  };

  const categoryLabel: Record<TripAdditionalCost["category"], string> = {
    toll: "Peaje",
    parking: "Parqueadero",
    other: "Otro",
  };

  return (
    <div className="trip-costs">
      <p>
        <strong>Costo directo (combustible + peajes + parqueadero):</strong> ${trip.direct_cost}
      </p>
      {trip.additional_costs.length > 0 && (
        <ul>
          {trip.additional_costs.map((cost) => (
            <li key={cost.id}>
              {categoryLabel[cost.category]} — {cost.name || "(sin nombre)"}: ${cost.amount}{" "}
              <button type="button" onClick={() => void handleDelete(cost.id)}>
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={handleAdd} aria-busy={submitting}>
        <label>
          Categoría
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value as TripAdditionalCost["category"])}
          >
            <option value="toll">Peaje</option>
            <option value="parking">Parqueadero</option>
            <option value="other">Otro</option>
          </select>
        </label>
        <label>
          Nombre (opcional)
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label>
          Monto
          <input
            type="number"
            step="0.01"
            min="0"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Agregando..." : "Agregar costo"}
        </button>
      </form>
    </div>
  );
}

export function TripsListPage() {
  const [trips, setTrips] = useState<Trip[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editingName, setEditingName] = useState("");
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      setTrips(await tripsApi.listTrips());
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudo cargar el historial de viajes."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleDelete = async (id: number) => {
    setActionError(null);
    try {
      await tripsApi.deleteTrip(id);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo eliminar el viaje."));
    }
  };

  const handleDuplicate = async (id: number) => {
    setActionError(null);
    try {
      await tripsApi.duplicateTrip(id);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo duplicar el viaje."));
    }
  };

  const handleExport = async (format: tripsApi.TripExportFormat) => {
    setExportError(null);
    setExporting(true);
    try {
      const blob = await tripsApi.exportTrips(format);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `viajes.${format}`;
      // Requerido en Firefox: un <a> nunca insertado en el DOM no dispara
      // click() de forma confiable en todos los navegadores.
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setExportError(getErrorMessage(err, "No se pudo exportar el historial de viajes."));
    } finally {
      setExporting(false);
    }
  };

  const startEditing = (trip: Trip) => {
    setEditingId(trip.id);
    setEditingName(trip.name);
  };

  const cancelEditing = () => {
    setEditingId(null);
    setEditingName("");
  };

  const saveEditing = async (id: number) => {
    setActionError(null);
    try {
      await tripsApi.updateTripMetadata(id, { name: editingName });
      setEditingId(null);
      await load();
    } catch (err) {
      setActionError(getErrorMessage(err, "No se pudo guardar el nombre del viaje."));
    }
  };

  return (
    <div>
      <PageHeader
        title="Historial de viajes"
        description="Todos los viajes que calculaste, con su costo por vehículo."
        actions={
          <>
            <Button onClick={() => void handleExport("csv")} disabled={exporting || trips.length === 0}>
              <FileText className="size-4" aria-hidden="true" />
              {exporting ? "Exportando..." : "Exportar a CSV"}
            </Button>
            <Button onClick={() => void handleExport("xlsx")} disabled={exporting || trips.length === 0}>
              <FileSpreadsheet className="size-4" aria-hidden="true" />
              {exporting ? "Exportando..." : "Exportar a Excel"}
            </Button>
          </>
        }
      />
      {exportError && <p role="alert">{exportError}</p>}

      {actionError && <p role="alert">{actionError}</p>}

      {loading ? (
        <p aria-live="polite">Cargando...</p>
      ) : loadError ? (
        <p role="alert">
          {loadError}{" "}
          <button type="button" onClick={() => void load()}>
            Reintentar
          </button>
        </p>
      ) : trips.length === 0 ? (
        <p>Todavía no has guardado ningún viaje.</p>
      ) : (
        <ul>
          {trips.map((trip) => {
            const cheapest = trip.vehicle_results.find(
              (r) => r.vehicle.id === trip.cheapest_vehicle_id
            );
            const isEditing = editingId === trip.id;
            const isExpanded = expandedId === trip.id;
            return (
              <li key={trip.id}>
                {isEditing ? (
                  <>
                    <label>
                      Nombre del viaje
                      <input
                        value={editingName}
                        onChange={(e) => setEditingName(e.target.value)}
                      />
                    </label>
                    <button type="button" onClick={() => void saveEditing(trip.id)}>
                      Guardar
                    </button>
                    <button type="button" onClick={cancelEditing}>
                      Cancelar
                    </button>
                  </>
                ) : (
                  <>
                    <strong>{trip.name || `${trip.origin} → ${trip.destination}`}</strong> —{" "}
                    {trip.date} ({trip.total_distance_km} km
                    {trip.city_share_percent !== null &&
                      ` · Perfil: ${trip.city_share_percent} % ciudad`}
                    )
                    {cheapest && (
                      <>
                        {" "}
                        · más económico: {cheapest.vehicle.name} (${cheapest.fuel_cost})
                      </>
                    )}
                    <button type="button" onClick={() => startEditing(trip)}>
                      Editar
                    </button>
                    <button type="button" onClick={() => void handleDuplicate(trip.id)}>
                      Duplicar / comparar de nuevo
                    </button>
                    <button type="button" onClick={() => void handleDelete(trip.id)}>
                      Eliminar
                    </button>
                    <button
                      type="button"
                      onClick={() => setExpandedId(isExpanded ? null : trip.id)}
                      aria-expanded={isExpanded}
                    >
                      {isExpanded ? "Ocultar costos" : "Peajes / parqueadero"}
                    </button>
                    {isExpanded && <TripCosts trip={trip} onChanged={load} />}
                  </>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
