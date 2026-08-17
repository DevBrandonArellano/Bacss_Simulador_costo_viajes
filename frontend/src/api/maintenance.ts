import { apiClient } from "./client";
import type {
  MaintenanceCostPerKm,
  MaintenanceRecord,
  MaintenanceRecordPayload,
  MaintenanceType,
  Paginated,
} from "./types";

export async function listMaintenanceTypes(): Promise<MaintenanceType[]> {
  const { data } = await apiClient.get<Paginated<MaintenanceType>>("/maintenance-types/");
  return data.results;
}

export async function listMaintenanceRecords(vehicleId: number): Promise<MaintenanceRecord[]> {
  const { data } = await apiClient.get<Paginated<MaintenanceRecord>>(
    `/vehicles/${vehicleId}/maintenance-records/`
  );
  return data.results;
}

export async function createMaintenanceRecord(
  vehicleId: number,
  payload: MaintenanceRecordPayload
): Promise<MaintenanceRecord> {
  const { data } = await apiClient.post<MaintenanceRecord>(
    `/vehicles/${vehicleId}/maintenance-records/`,
    payload
  );
  return data;
}

export async function deleteMaintenanceRecord(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/maintenance-records/${id}/`);
}

export async function getMaintenanceCostPerKm(vehicleId: number): Promise<MaintenanceCostPerKm> {
  const { data } = await apiClient.get<MaintenanceCostPerKm>(
    `/vehicles/${vehicleId}/maintenance-cost-per-km/`
  );
  return data;
}
