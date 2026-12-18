import "./chartSetup";
import { Car, Fuel, Gauge, Route, TrendingUp, Wallet } from "lucide-react";
import { useEffect, useState } from "react";
import { Bar, Doughnut, Line } from "react-chartjs-2";
import * as analyticsApi from "../../api/analytics";
import { getErrorMessage } from "../../api/errors";
import type { DashboardSummary, MonthlyHistoryEntry, VehicleCostEntry } from "../../api/types";
import { Card } from "../../components/ui/Card";
import { PageHeader } from "../../components/ui/PageHeader";
import { StatCard } from "../../components/ui/StatCard";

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

  const stats = [
    { label: "Mis vehículos", value: summary.vehicles_count, icon: Car },
    { label: "Viajes este mes", value: summary.trips_count, icon: Route },
    { label: "Kilómetros", value: `${summary.km} km`, icon: Gauge },
    { label: "Combustible", value: `${summary.fuel} L`, icon: Fuel },
    { label: "Gasto", value: `$${summary.spend}`, icon: Wallet },
    { label: "Costo por km", value: `$${summary.cost_per_km}`, icon: TrendingUp },
  ];

  return (
    <div>
      <PageHeader title="Dashboard" description="Resumen de este mes y tendencia de tus gastos de viaje." />

      <div className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {stats.map((stat) => (
          <StatCard key={stat.label} label={stat.label} value={stat.value} icon={stat.icon} />
        ))}
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <h2 className="mt-0">Gasto mensual</h2>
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
        </Card>

        <Card>
          <h2 className="mt-0">Kilómetros mensuales</h2>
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
        </Card>

        {byVehicle.length > 0 && (
          <>
            <Card>
              <h2 className="mt-0">Costo por vehículo</h2>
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
            </Card>

            <Card>
              <h2 className="mt-0">Distribución del costo</h2>
              <div className="mx-auto max-w-xs">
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
              </div>
            </Card>
          </>
        )}
      </div>
    </div>
  );
}
