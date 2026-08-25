import type { FuelType, VehicleConsumption } from "../../api/types";

/**
 * Section 27: the engine (`backend/engine/types.py::ConsumptionUnit`)
 * already supports km/kWh and kWh/100km — this module is the single place
 * the frontend maps a fuel type's `energy_type` to the consumption units
 * that make sense for it, so every form that asks for a consumption value
 * (vehicle creation, the consumption manager, fuel logs) offers the same
 * options instead of each page inventing its own list.
 */

export type ConsumptionUnitValue = VehicleConsumption["unit"];

export const CONSUMPTION_UNIT_LABELS: Record<ConsumptionUnitValue, string> = {
  km_per_liter: "km/L",
  liters_per_100km: "L/100km",
  mpg: "mpg",
  km_per_kwh: "km/kWh",
  kwh_per_100km: "kWh/100km",
};

const LIQUID_UNITS: ConsumptionUnitValue[] = ["km_per_liter", "liters_per_100km", "mpg"];
const ELECTRIC_UNITS: ConsumptionUnitValue[] = ["km_per_kwh", "kwh_per_100km"];

export interface ConsumptionUnitGroup {
  label: string;
  units: ConsumptionUnitValue[];
}

/**
 * Which unit groups to offer for a given fuel energy type. Liquid → the
 * traditional 3 units. Electric → only the 2 kWh-based units (no point
 * offering km/L for a vehicle that never buys liters). Hybrid → both
 * groups, since a plug-in hybrid owner may want to record either side of
 * their consumption (section 27 design decision — see ROADMAP.md).
 */
export function consumptionUnitGroups(
  energyType: FuelType["energy_type"] | undefined
): ConsumptionUnitGroup[] {
  if (energyType === "electric") {
    return [{ label: "Eléctrico", units: ELECTRIC_UNITS }];
  }
  if (energyType === "hybrid") {
    return [
      { label: "Combustible líquido", units: LIQUID_UNITS },
      { label: "Eléctrico", units: ELECTRIC_UNITS },
    ];
  }
  // liquid, or unknown/no fuel type selected yet: default to the
  // traditional combustion units.
  return [{ label: "Combustible líquido", units: LIQUID_UNITS }];
}

export function defaultConsumptionUnit(
  energyType: FuelType["energy_type"] | undefined
): ConsumptionUnitValue {
  return consumptionUnitGroups(energyType)[0].units[0];
}

export function isElectric(energyType: FuelType["energy_type"] | undefined): boolean {
  return energyType === "electric";
}

export function findFuelType(
  fuelTypes: FuelType[],
  fuelTypeId: number | undefined
): FuelType | undefined {
  return fuelTypes.find((fuel) => fuel.id === fuelTypeId);
}
