import { apiClient } from "./client";
import type { Paginated, TripAdditionalCost, TripAdditionalCostPayload } from "./types";

export async function listTripCosts(tripId: number): Promise<TripAdditionalCost[]> {
  const { data } = await apiClient.get<Paginated<TripAdditionalCost>>(
    `/trips/${tripId}/costs/`
  );
  return data.results;
}

export async function createTripCost(
  tripId: number,
  payload: TripAdditionalCostPayload
): Promise<TripAdditionalCost> {
  const { data } = await apiClient.post<TripAdditionalCost>(
    `/trips/${tripId}/costs/`,
    payload
  );
  return data;
}

export async function deleteTripCost(tripId: number, id: number): Promise<void> {
  await apiClient.delete(`/trips/${tripId}/costs/${id}/`);
}
