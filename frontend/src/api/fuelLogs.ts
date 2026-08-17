import { apiClient } from "./client";
import type { FuelLog, FuelLogPayload, Paginated } from "./types";

export async function listFuelLogs(vehicleId: number): Promise<FuelLog[]> {
  const { data } = await apiClient.get<Paginated<FuelLog>>(
    `/vehicles/${vehicleId}/fuel-logs/`
  );
  return data.results;
}

export async function createFuelLog(
  vehicleId: number,
  payload: FuelLogPayload
): Promise<FuelLog> {
  const { data } = await apiClient.post<FuelLog>(
    `/vehicles/${vehicleId}/fuel-logs/`,
    payload
  );
  return data;
}

export async function deleteFuelLog(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/fuel-logs/${id}/`);
}
