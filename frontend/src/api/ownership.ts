import { apiClient } from "./client";
import type {
  DepreciationRecord,
  DepreciationRecordPayload,
  Insurance,
  InsurancePayload,
  Paginated,
  Tax,
  TaxPayload,
  TcoResult,
} from "./types";

export async function listInsurances(vehicleId: number): Promise<Insurance[]> {
  const { data } = await apiClient.get<Paginated<Insurance>>(
    `/vehicles/${vehicleId}/insurances/`
  );
  return data.results;
}

export async function createInsurance(
  vehicleId: number,
  payload: InsurancePayload
): Promise<Insurance> {
  const { data } = await apiClient.post<Insurance>(
    `/vehicles/${vehicleId}/insurances/`,
    payload
  );
  return data;
}

export async function deleteInsurance(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/insurances/${id}/`);
}

export async function listTaxes(vehicleId: number): Promise<Tax[]> {
  const { data } = await apiClient.get<Paginated<Tax>>(`/vehicles/${vehicleId}/taxes/`);
  return data.results;
}

export async function createTax(vehicleId: number, payload: TaxPayload): Promise<Tax> {
  const { data } = await apiClient.post<Tax>(`/vehicles/${vehicleId}/taxes/`, payload);
  return data;
}

export async function deleteTax(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/taxes/${id}/`);
}

export async function listDepreciationRecords(vehicleId: number): Promise<DepreciationRecord[]> {
  const { data } = await apiClient.get<Paginated<DepreciationRecord>>(
    `/vehicles/${vehicleId}/depreciation-records/`
  );
  return data.results;
}

export async function createDepreciationRecord(
  vehicleId: number,
  payload: DepreciationRecordPayload
): Promise<DepreciationRecord> {
  const { data } = await apiClient.post<DepreciationRecord>(
    `/vehicles/${vehicleId}/depreciation-records/`,
    payload
  );
  return data;
}

export async function deleteDepreciationRecord(vehicleId: number, id: number): Promise<void> {
  await apiClient.delete(`/vehicles/${vehicleId}/depreciation-records/${id}/`);
}

export async function getTco(vehicleId: number, annualKm: string): Promise<TcoResult> {
  const { data } = await apiClient.get<TcoResult>(`/vehicles/${vehicleId}/tco/`, {
    params: { annual_km: annualKm },
  });
  return data;
}
