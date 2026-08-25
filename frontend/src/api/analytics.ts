import { apiClient } from "./client";
import type {
  BreakEvenPayload,
  BreakEvenResult,
  DashboardSummary,
  MonthlyHistoryEntry,
  ProjectionInputPayload,
  ProjectionResult,
  ScenarioInputPayload,
  ScenarioResult,
  VehicleCostEntry,
} from "./types";

export async function getDashboard(): Promise<DashboardSummary> {
  const { data } = await apiClient.get<DashboardSummary>("/analytics/dashboard/");
  return data;
}

export async function getMonthlyHistory(months = 6): Promise<MonthlyHistoryEntry[]> {
  const { data } = await apiClient.get<MonthlyHistoryEntry[]>("/analytics/monthly-history/", {
    params: { months },
  });
  return data;
}

export async function getCostByVehicle(): Promise<VehicleCostEntry[]> {
  const { data } = await apiClient.get<VehicleCostEntry[]>("/analytics/by-vehicle/");
  return data;
}

export async function getProjection(payload: ProjectionInputPayload): Promise<ProjectionResult> {
  const { data } = await apiClient.post<ProjectionResult>("/analytics/projection/", payload);
  return data;
}

export async function getBreakEven(payload: BreakEvenPayload): Promise<BreakEvenResult> {
  const { data } = await apiClient.post<BreakEvenResult>("/analytics/breakeven/", payload);
  return data;
}

export async function getScenarios(payload: ScenarioInputPayload): Promise<ScenarioResult> {
  const { data } = await apiClient.post<ScenarioResult>("/analytics/scenarios/", payload);
  return data;
}
