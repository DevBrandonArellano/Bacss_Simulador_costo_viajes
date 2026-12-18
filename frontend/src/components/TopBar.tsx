import { LogOut, Menu, X } from "lucide-react";
import { useLocation } from "react-router-dom";

import { useAuth } from "../features/auth/AuthContext";
import { ThemeToggle } from "./ThemeToggle";
import { pageTitleFor } from "./navigation";
import { Button } from "./ui/Button";

interface TopBarProps {
  menuOpen: boolean;
  menuControlsId: string;
  onToggleMenu: () => void;
  onLogout: () => void;
}

/** Barra superior de 64 px: título contextual, tema, usuario y cierre de sesión. */
export function TopBar({ menuOpen, menuControlsId, onToggleMenu, onLogout }: TopBarProps) {
  const { pathname } = useLocation();
  const { user } = useAuth();
  const username = user?.username ?? "";
  const prefs = user?.preferences;

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-line bg-chrome px-4 lg:px-8">
      <Button
        variant="ghost"
        size="sm"
        className="lg:hidden"
        aria-label={menuOpen ? "Cerrar menú" : "Abrir menú"}
        aria-expanded={menuOpen}
        aria-controls={menuControlsId}
        onClick={onToggleMenu}
      >
        {menuOpen ? <X className="size-5" aria-hidden="true" /> : <Menu className="size-5" aria-hidden="true" />}
      </Button>

      <div className="min-w-0 flex-1">
        <p className="m-0 truncate text-base font-semibold text-ink">{pageTitleFor(pathname)}</p>
        {prefs && (
          <p className="m-0 hidden truncate text-xs text-muted sm:block">
            {prefs.currency} · {prefs.distance_unit} · {prefs.consumption_unit}
          </p>
        )}
      </div>

      <div className="w-28 shrink-0 max-sm:hidden">
        <ThemeToggle />
      </div>

      <div className="flex items-center gap-2.5" title={user ? `${username} · ${user.email}` : undefined}>
        <span
          aria-hidden="true"
          className="grid size-9 place-items-center rounded-full bg-brand-soft text-sm font-bold text-brand"
        >
          {username.slice(0, 2).toUpperCase() || "?"}
        </span>
        {user && <span className="hidden max-w-40 truncate text-sm font-semibold text-ink xl:block">{username}</span>}
      </div>

      <Button variant="secondary" size="sm" onClick={onLogout}>
        <LogOut className="size-4" aria-hidden="true" />
        <span className="max-sm:sr-only">Cerrar sesión</span>
      </Button>
    </header>
  );
}
