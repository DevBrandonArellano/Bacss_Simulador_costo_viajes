import { Calculator, Car, Fuel, History, LayoutDashboard, type LucideIcon, TrendingUp } from "lucide-react";

import { BRAND_NAME } from "./Brand";

export interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
}

export interface NavSection {
  title: string;
  items: NavItem[];
}

export const NAV_SECTIONS: NavSection[] = [
  {
    title: "Viajes",
    items: [
      { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
      { to: "/calculator", label: "Calcular viaje", icon: Calculator },
      { to: "/trips", label: "Historial de viajes", icon: History },
      { to: "/analysis", label: "Proyección y equilibrio", icon: TrendingUp },
    ],
  },
  {
    title: "Configuración",
    items: [
      { to: "/vehicles", label: "Mis vehículos", icon: Car },
      { to: "/fuel-prices", label: "Precios de combustible", icon: Fuel },
    ],
  },
];

const ALL_ITEMS: NavItem[] = NAV_SECTIONS.flatMap((section) => section.items);

/** Subrutas de vehículos que no están en el menú. */
const SUBPAGE_TITLES: { suffix: string; title: string }[] = [
  { suffix: "/fuel-logs", title: "Cargas de combustible" },
  { suffix: "/consumption", title: "Consumo del vehículo" },
  { suffix: "/ownership", title: "Mantenimiento y TCO" },
];

/** Título contextual para la barra superior. */
export function pageTitleFor(pathname: string): string {
  const exact = ALL_ITEMS.find((item) => item.to === pathname);
  if (exact) return exact.label;
  const sub = SUBPAGE_TITLES.find(({ suffix }) => pathname.endsWith(suffix));
  if (sub) return sub.title;
  const parent = [...ALL_ITEMS]
    .sort((a, b) => b.to.length - a.to.length)
    .find((item) => pathname.startsWith(`${item.to}/`));
  return parent?.label ?? BRAND_NAME;
}
