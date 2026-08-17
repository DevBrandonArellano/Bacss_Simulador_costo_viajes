import "./chartSetup";
import { useEffect, useState } from "react";
import { Bar, Doughnut, Line } from "react-chartjs-2";
import { Link } from "react-router-dom";
import * as analyticsApi from "../../api/analytics";
import { getErrorMessage } from "../../api/errors";
import type { DashboardSummary, MonthlyHistoryEntry, VehicleCostEntry } from "../../api/types";

const PALETTE = ["#4f46e5", "#0ea5e9", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"];

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [history, setHistory] = useState<MonthlyHistoryEntry[]>([]);
  const [byVehicle, setByVehicle] = useState<VehicleCostEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [summaryData, historyData, byVehicleData] = await Promise.all([
        analyticsApi.getDashboard(),
        analyticsApi.getMonthlyHistory(6),
        analyticsApi.getCostByVehicle(),
      ]);
      setSummary(summaryData);
      setHistory(historyData);
      setByVehicle(byVehicleData);
    } catch (err) {
      setLoadError(getErrorMessage(err, "No se pudo cargar el dashboard."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  if (loading) {
    return <p aria-live="polite">Cargando...</p>;
  }

  if (loadError || !summary) {
    return (
      <p role="alert">
        {loadError ?? "No se pudo cargar el dashboard."}{" "}
        <button type="button" onClick={() => void load()}>
          Reintentar
        </button>
      </p>
    );
  }

  return (
    <div>
      <p>
        <Link to="/">← Volver</Link>
      </p>
      <h1>Dashboard</h1>

      <section>
        <div>
          <strong>Mis vehículos</strong>
          <p>{summary.vehicles_count}</p>
        </div>
        <div>
          <strong>Viajes este mes</strong>
          <p>{summary.trips_count}</p>
        </div>
        <div>
          <strong>Kilómetros</strong>
          <p>{summary.km} km</p>
        </div>
        <div>
          <strong>Combustible</strong>
          <p>{summary.fuel} L</p>
        </div>
        <div>
          <strong>Gasto</strong>
          <p>${summary.spend}</p>
        </div>
        <div>
          <strong>Costo/km</strong>
          <p>${summary.cost_per_km}</p>
        </div>
      </section>

      <section>
        <h2>Gasto mensual</h2>
        <Line
          data={{
            labels: history.map((h) => h.month),
            datasets: [
              {
                label: "Gasto ($)",
                data: history.map((h) => Number(h.spend)),
                borderColor: PALETTE[0],
                backgroundColor: PALETTE[0],
              },
            ],
          }}
        />
      </section>

      <section>
        <h2>Kilómetros mensuales</h2>
        <Bar
          data={{
            labels: history.map((h) => h.month),
            datasets: [
              {
                label: "Km",
                data: history.map((h) => Number(h.km)),
                backgroundColor: PALETTE[1],
              },
            ],
          }}
        />
      </section>

      {byVehicle.length > 0 && (
        <>
          <section>
            <h2>Costo por vehículo</h2>
            <Bar
              data={{
                labels: byVehicle.map((v) => v.vehicle_name),
                datasets: [
                  {
                    label: "Gasto ($)",
                    data: byVehicle.map((v) => Number(v.spend)),
                    backgroundColor: byVehicle.map((_, i) => PALETTE[i % PALETTE.length]),
                  },
                ],
              }}
            />
          </section>

          <section>
            <h2>Distribución del costo</h2>
            <Doughnut
              data={{
                labels: byVehicle.map((v) => v.vehicle_name),
                datasets: [
                  {
                    data: byVehicle.map((v) => Number(v.spend)),
                    backgroundColor: byVehicle.map((_, i) => PALETTE[i % PALETTE.length]),
                  },
                ],
              }}
            />
          </section>
        </>
      )}
    </div>
  );
}
