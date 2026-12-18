import { Calculator, Trophy } from "lucide-react";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import { getErrorMessage } from "../../api/errors";
import * as tripsApi from "../../api/trips";
import * as vehiclesApi from "../../api/vehicles";
import type { Trip, Vehicle } from "../../api/types";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { EmptyState } from "../../components/ui/EmptyState";
import { PageHeader } from "../../components/ui/PageHeader";

export function CalculatorPage() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loadingVehicles, setLoadingVehicles] = useState(true);

  const [origin, setOrigin] = useState("");
  const [destination, setDestination] = useState("");
  const [oneWayKm, setOneWayKm] = useState("");
  const [roundTrip, setRoundTrip] = useState(false);
  const [useProfile, setUseProfile] = useState(false);
  const [citySharePercent, setCitySharePercent] = useState(50);
  const [selectedVehicleIds, setSelectedVehicleIds] = useState<number[]>([]);

  const [result, setResult] = useState<Trip | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [calculating, setCalculating] = useState(false);

  useEffect(() => {
    (async () => {
      setLoadingVehicles(true);
      try {
        setVehicles(await vehiclesApi.listVehicles());
      } finally {
        setLoadingVehicles(false);
      }
    })();
  }, []);

  const toggleVehicle = (id: number) => {
    setSelectedVehicleIds((current) =>
      current.includes(id) ? current.filter((v) => v !== id) : [...current, id]
    );
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    setCalculating(true);
    try {
      const trip = await tripsApi.createTrip({
        origin,
        destination,
        one_way_km: oneWayKm,
        round_trip: roundTrip,
        ...(useProfile ? { city_share_percent: citySharePercent } : {}),
        vehicles: selectedVehicleIds.map((vehicle_id) => ({ vehicle_id })),
      });
      setResult(trip);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "No se pudo calcular el viaje. Verifica que cada vehículo tenga consumo y precio de combustible configurados."
        )
      );
    } finally {
      setCalculating(false);
    }
  };

  const cheapest = result?.vehicle_results.find(
    (r) => r.vehicle.id === result.cheapest_vehicle_id
  );

  return (
    <div>
      <PageHeader
        title="¿Cuánto cuesta tu viaje?"
        description="Ingresa la distancia, elige tus vehículos y compara el costo de cada uno."
      />

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,36rem)_minmax(0,1fr)]">
      <form onSubmit={handleSubmit} className="m-0">
        <label>
          Origen
          <input value={origin} onChange={(e) => setOrigin(e.target.value)} />
        </label>
        <label>
          Destino
          <input value={destination} onChange={(e) => setDestination(e.target.value)} />
        </label>
        <label>
          Distancia (km)
          <input
            type="number"
            step="0.01"
            min="0"
            value={oneWayKm}
            onChange={(e) => setOneWayKm(e.target.value)}
            required
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={roundTrip}
            onChange={(e) => setRoundTrip(e.target.checked)}
          />
          Ida y vuelta
        </label>

        <fieldset>
          <legend>Perfil de uso</legend>
          <label>
            <input
              type="checkbox"
              checked={useProfile}
              onChange={(e) => setUseProfile(e.target.checked)}
            />
            Especificar perfil de uso (ciudad / carretera)
          </label>
          {useProfile && (
            <label>
              <input
                type="range"
                min={0}
                max={100}
                step={5}
                value={citySharePercent}
                onChange={(e) => setCitySharePercent(Number(e.target.value))}
              />
              {citySharePercent} % ciudad / {100 - citySharePercent} % carretera
            </label>
          )}
        </fieldset>

        <fieldset>
          <legend>Vehículos</legend>
          {loadingVehicles ? (
            <p>Cargando...</p>
          ) : vehicles.length === 0 ? (
            <p>
              No tienes vehículos registrados. <Link to="/vehicles">Agrega uno.</Link>
            </p>
          ) : (
            vehicles.map((vehicle) => (
              <label key={vehicle.id}>
                <input
                  type="checkbox"
                  checked={selectedVehicleIds.includes(vehicle.id)}
                  onChange={() => toggleVehicle(vehicle.id)}
                />
                {vehicle.name}
              </label>
            ))
          )}
        </fieldset>

        {error && <p role="alert">{error}</p>}
        <Button
          type="submit"
          variant="primary"
          size="lg"
          disabled={calculating || selectedVehicleIds.length === 0}
          className="self-stretch"
        >
          <Calculator className="size-5" aria-hidden="true" />
          {calculating ? "Calculando..." : "Calcular"}
        </Button>
      </form>

      {result ? (
        <Card className="flex flex-col gap-4 lg:sticky lg:top-24">
          <h2 className="m-0">Resultado</h2>
          <ul className="m-0">
            {result.vehicle_results.map((r) => {
              const isCheapest = r.vehicle.id === result.cheapest_vehicle_id;
              return (
                <li key={r.id} className={isCheapest ? "border-positive bg-positive-soft" : undefined}>
                  <span className="flex w-full items-center justify-between gap-3">
                    <span className="flex items-center gap-2 font-semibold">
                      {isCheapest && <Trophy className="size-4 text-positive" aria-label="Más económico" />}
                      {r.vehicle.name}
                    </span>
                    <span className="text-lg font-bold tabular-nums">${r.fuel_cost}</span>
                  </span>
                  {r.consumption_note && <small className="text-muted">{r.consumption_note}</small>}
                </li>
              );
            })}
          </ul>
          {cheapest && (
            <p className="m-0 rounded-xl bg-positive-soft px-4 py-3 text-positive">
              <strong>{cheapest.vehicle.name}</strong> es el más económico. Ahorras $
              {result.savings_vs_most_expensive} frente al más caro.
            </p>
          )}
          <dl className="m-0 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
            <dt className="text-muted">Distancia total</dt>
            <dd className="m-0 font-medium">{result.total_distance_km} km</dd>
            {result.city_share_percent !== null && (
              <>
                <dt className="text-muted">Perfil de uso</dt>
                <dd className="m-0 font-medium">
                  {result.city_share_percent} % ciudad / {100 - result.city_share_percent} % carretera
                </dd>
              </>
            )}
          </dl>
        </Card>
      ) : (
        <EmptyState
          icon={Calculator}
          title="Aún no hay resultado"
          description="Completa la distancia, elige al menos un vehículo y presiona Calcular para comparar costos."
        />
      )}
      </div>
    </div>
  );
}
