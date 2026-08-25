import { apiClient } from "./client";
import type { Paginated, Trip, TripCreatePayload } from "./types";

export async function listTrips(): Promise<Trip[]> {
  const { data } = await apiClient.get<Paginated<Trip>>("/trips/");
  return data.results;
}

export async function createTrip(payload: TripCreatePayload): Promise<Trip> {
  const { data } = await apiClient.post<Trip>("/trips/", payload);
  return data;
}

export async function updateTripMetadata(
  id: number,
  payload: { name?: string; date?: string; origin?: string; destination?: string; notes?: string }
): Promise<Trip> {
  const { data } = await apiClient.patch<Trip>(`/trips/${id}/`, payload);
  return data;
}

export async function duplicateTrip(id: number): Promise<Trip> {
  const { data } = await apiClient.post<Trip>(`/trips/${id}/duplicate/`);
  return data;
}

export async function deleteTrip(id: number): Promise<void> {
  await apiClient.delete(`/trips/${id}/`);
}

export type TripExportFormat = "csv" | "xlsx";

export async function exportTrips(format: TripExportFormat): Promise<Blob> {
  const { data } = await apiClient.get("/reports/trips/export/", {
    params: { export_format: format },
    responseType: "blob",
  });
  return data;
}
