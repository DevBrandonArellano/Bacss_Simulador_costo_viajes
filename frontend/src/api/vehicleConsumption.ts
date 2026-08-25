import { apiClient } from "./client";
import type { Paginated, VehicleConsumption, VehicleConsumptionPayload } from "./types";

export async function listVehicleConsumptions(vehicleId: number): Promise<VehicleConsumption[]> {
  const { data } = await apiClient.get<Paginated<VehicleConsumption>>(
    `/vehicles/${vehicleId}/consumptions/`
  );
  return data.results;
}

export async function createVehicleConsumption(
  vehicleId: number,
  payload: VehicleConsumptionPayload
): Promise<VehicleConsumption> {
  const { data } = await apiClient.post<VehicleConsumption>(
    `/vehicles/${vehicleId}/consumptions/`,
    payload
  );
  return data;
}

export async function deleteVehicleConsumption(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/consumptions/${id}/`);
}
