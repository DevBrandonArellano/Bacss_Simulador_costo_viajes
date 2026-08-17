import { apiClient } from "./client";
import type { FuelPrice, FuelPricePayload, FuelType, Paginated } from "./types";

export async function listFuelTypes(): Promise<FuelType[]> {
  const { data } = await apiClient.get<Paginated<FuelType>>("/fuel-types/");
  return data.results;
}

export async function listFuelPrices(): Promise<FuelPrice[]> {
  const { data } = await apiClient.get<Paginated<FuelPrice>>("/fuel-prices/");
  return data.results;
}

export async function createFuelPrice(payload: FuelPricePayload): Promise<FuelPrice> {
  const { data } = await apiClient.post<FuelPrice>("/fuel-prices/", payload);
  return data;
}
