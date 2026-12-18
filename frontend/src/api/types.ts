export interface UserPreferences {
  currency: string;
  distance_unit: string;
  consumption_unit: string;
  date_format: string;
  timezone: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  date_joined: string;
  preferences: UserPreferences;
}

export interface RegisterPayload {
  username: string;
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface FuelType {
  id: number;
  code: string;
  name: string;
  energy_type: "liquid" | "electric" | "hybrid";
  is_active: boolean;
}

export interface VehicleType {
  id: number;
  code: string;
  name: string;
  is_active: boolean;
}

export interface VehicleConsumption {
  id: number;
  source: "official" | "real" | "custom";
  scenario: "urban" | "highway" | "mixed" | "";
  unit: "km_per_liter" | "liters_per_100km" | "mpg" | "km_per_kwh" | "kwh_per_100km";
  value: string;
  is_computed: boolean;
  created_at: string;
}

export interface VehicleConsumptionPayload {
  source?: "official" | "real" | "custom";
  scenario?: "urban" | "highway" | "mixed" | "";
  unit: VehicleConsumption["unit"];
  value: string;
}

export interface FuelLog {
  id: number;
  date: string;
  odometer_km: string;
  liters: string;
  price_per_liter: string;
  total_cost: string;
  station: string;
  full_tank: boolean;
  notes: string;
  created_at: string;
}

export interface FuelLogPayload {
  date?: string;
  odometer_km: string;
  liters: string;
  price_per_liter: string;
  station?: string;
  full_tank: boolean;
  notes?: string;
}

export interface Vehicle {
  id: number;
  name: string;
  make: string;
  model: string;
  year: number | null;
  version: string;
  vehicle_type: number | null;
  plate: string;
  vin: string;
  engine_displacement_l: string | null;
  cylinders: number | null;
  transmission: string;
  drivetrain: string;
  fuel_type: number;
  tank_capacity_l: string | null;
  current_odometer_km: string;
  acquisition_date: string | null;
  purchase_price: string | null;
  estimated_current_value: string | null;
  notes: string;
  consumptions: VehicleConsumption[];
  created_at: string;
  updated_at: string;
}

export interface VehiclePayload {
  name: string;
  make?: string;
  model?: string;
  fuel_type: number;
  vehicle_type?: number | null;
}

export interface FuelPrice {
  id: number;
  fuel_type: number;
  price_per_unit: string;
  valid_from: string;
  notes: string;
  created_at: string;
}

export interface FuelPricePayload {
  fuel_type: number;
  price_per_unit: string;
  valid_from: string;
  notes?: string;
}

export interface TripVehicleResult {
  id: number;
  vehicle: { id: number; name: string };
  consumption_source: "official" | "real" | "custom";
  consumption_value: string;
  consumption_unit: string;
  price_per_unit_used: string;
  fuel_required: string;
  fuel_cost: string;
  cost_per_km: string;
  consumption_note: string;
}

export interface Trip {
  id: number;
  name: string;
  date: string;
  origin: string;
  destination: string;
  one_way_km: string;
  round_trip: boolean;
  occurrences: number;
  total_distance_km: string;
  city_share_percent: number | null;
  notes: string;
  vehicle_results: TripVehicleResult[];
  additional_costs: TripAdditionalCost[];
  selected_vehicle_id: number | null;
  cheapest_vehicle_id: number | null;
  savings_vs_most_expensive: string;
  direct_cost: string;
  created_at: string;
}

export interface TripVehicleInputPayload {
  vehicle_id: number;
}

export interface TripCreatePayload {
  name?: string;
  origin?: string;
  destination?: string;
  one_way_km: string;
  round_trip: boolean;
  occurrences?: number;
  city_share_percent?: number | null;
  notes?: string;
  selected_vehicle_id?: number;
  vehicles: TripVehicleInputPayload[];
}

export interface DashboardSummary {
  year: number;
  month: number;
  vehicles_count: number;
  trips_count: number;
  km: string;
  fuel: string;
  spend: string;
  cost_per_km: string;
}

export interface MonthlyHistoryEntry {
  month: string;
  km: string;
  fuel: string;
  spend: string;
  trips_count: number;
}

export interface VehicleCostEntry {
  vehicle_id: number;
  vehicle_name: string;
  trips_count: number;
  km: string;
  spend: string;
}

export interface TripAdditionalCost {
  id: number;
  trip: number;
  category: "toll" | "parking" | "other";
  name: string;
  amount: string;
  notes: string;
  created_at: string;
}

export interface TripAdditionalCostPayload {
  category: "toll" | "parking" | "other";
  name?: string;
  amount: string;
  notes?: string;
}

export interface MaintenanceType {
  id: number;
  code: string;
  name: string;
  default_interval_km: number | null;
}

export interface MaintenanceRecord {
  id: number;
  vehicle: number;
  maintenance_type: number | null;
  service: string;
  date: string;
  odometer_km: string;
  workshop: string;
  cost: string;
  parts_cost: string | null;
  labor_cost: string | null;
  notes: string;
  created_at: string;
}

export interface MaintenanceRecordPayload {
  maintenance_type?: number | null;
  service?: string;
  date: string;
  odometer_km: string;
  workshop?: string;
  cost: string;
  parts_cost?: string;
  labor_cost?: string;
  notes?: string;
}

export interface MaintenanceCostPerKm {
  total_cost: string;
  odometer_span_km: string;
  cost_per_km: string | null;
}

export interface Insurance {
  id: number;
  vehicle: number;
  company: string;
  premium: string;
  periodicity: "monthly" | "annual" | "one_time";
  start_date: string;
  end_date: string | null;
  notes: string;
  created_at: string;
}

export interface InsurancePayload {
  company: string;
  premium: string;
  periodicity: "monthly" | "annual" | "one_time";
  start_date: string;
  end_date?: string | null;
  notes?: string;
}

export interface Tax {
  id: number;
  vehicle: number;
  name: string;
  amount: string;
  periodicity: "monthly" | "annual" | "one_time";
  paid_date: string;
  notes: string;
  created_at: string;
}

export interface TaxPayload {
  name: string;
  amount: string;
  periodicity: "monthly" | "annual" | "one_time";
  paid_date: string;
  notes?: string;
}

export interface DepreciationRecord {
  id: number;
  vehicle: number;
  date: string;
  estimated_value: string;
  notes: string;
  created_at: string;
}

export interface DepreciationRecordPayload {
  date: string;
  estimated_value: string;
  notes?: string;
}

export interface TcoResult {
  vehicle_id: number;
  vehicle_name: string;
  annual_km: string;
  breakdown: {
    fuel: string | null;
    maintenance: string | null;
    insurance: string | null;
    tax: string | null;
    depreciation: string | null;
  };
  total_cost_per_km: string;
  estimated_annual_cost: string;
}

export interface ProjectionInputPayload {
  vehicle_id: number;
  consumption_source?: "official" | "real" | "custom";
  custom_consumption_value?: string | null;
  custom_consumption_unit?: string | null;
  distance_km_per_month?: string;
  one_way_km?: string;
  round_trip?: boolean;
  occurrences_per_month?: number;
}

export interface ProjectionBreakdown {
  distance_km: string;
  fuel_required: string;
  cost: string;
}

export interface ProjectionResult {
  vehicle_id: number;
  vehicle_name: string;
  monthly: ProjectionBreakdown;
  annual: ProjectionBreakdown;
}

export interface BreakEvenVehicleInput {
  vehicle_id: number;
  consumption_source?: "official" | "real" | "custom";
}

export interface BreakEvenPayload {
  vehicle_a: BreakEvenVehicleInput;
  vehicle_b: BreakEvenVehicleInput;
  price_difference?: string | null;
}

export interface BreakEvenResult {
  vehicle_a: { id: number; name: string; cost_per_km: string };
  vehicle_b: { id: number; name: string; cost_per_km: string };
  price_difference: string;
  savings_per_km: string;
  breakeven_km: string | null;
}

export interface ScenarioInputPayload extends ProjectionInputPayload {
  maintenance_cost_per_km?: string | null;
}

export interface ScenarioVariant {
  distance_km: string;
  fuel_required: string;
  fuel_cost: string;
  maintenance_cost: string;
  total_cost: string;
}

export interface ScenarioResult {
  vehicle_id: number;
  vehicle_name: string;
  distance_km_per_month: string;
  maintenance_cost_per_km: string;
  optimistic: ScenarioVariant;
  normal: ScenarioVariant;
  pessimistic: ScenarioVariant;
}
