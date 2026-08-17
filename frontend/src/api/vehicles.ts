import { apiClient } from "./client";
import type { Paginated, Vehicle, VehiclePayload, VehicleType } from "./types";

export async function listVehicles(): Promise<Vehicle[]> {
  const { data } = await apiClient.get<Paginated<Vehicle>>("/vehicles/");
  return data.results;
}

export async function getVehicle(id: number): Promise<Vehicle> {
  const { data } = await apiClient.get<Vehicle>(`/vehicles/${id}/`);
  return data;
}

export async function createVehicle(payload: VehiclePayload): Promise<Vehicle> {
  const { data } = await apiClient.post<Vehicle>("/vehicles/", payload);
  return data;
}

export async function deleteVehicle(id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${id}/`);
}

export async function listVehicleTypes(): Promise<VehicleType[]> {
  const { data } = await apiClient.get<Paginated<VehicleType>>("/vehicle-types/");
  return data.results;
}
