import { PanelLeftClose, PanelLeftOpen } from "lucide-react";
import { Suspense, useState, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../features/auth/AuthContext";
import { useSidebarCollapsed } from "../hooks/useSidebarCollapsed";
import { cn } from "../lib/cn";
import { Brand } from "./Brand";
import { NAV_SECTIONS } from "./navigation";
import { SidebarNav } from "./SidebarNav";
import { TopBar } from "./TopBar";
import { Button } from "./ui/Button";

const SIDEBAR_ID = "app-sidebar";

/**
 * Estructura base (igual que Bacss Citas): barra lateral fija de 256 px (72 px colapsada)
 * + columna con barra superior de 64 px y contenido.
 */
export function AppLayout({ children }: { children: ReactNode }) {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const [collapsed, toggleCollapsed] = useSidebarCollapsed();

  async function handleLogout() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div
      className={cn(
        "min-h-dvh bg-page text-ink lg:grid",
        collapsed ? "lg:grid-cols-[4.5rem_minmax(0,1fr)]" : "lg:grid-cols-[16rem_minmax(0,1fr)]"
      )}
    >
      {menuOpen && (
        <div
          className="fixed inset-0 z-30 bg-(--color-overlay) lg:hidden"
          aria-hidden="true"
          onClick={() => setMenuOpen(false)}
        />
      )}

      <aside
        id={SIDEBAR_ID}
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex w-64 -translate-x-full flex-col gap-5 overflow-y-auto border-r border-line bg-chrome p-4 transition-transform duration-200",
          "lg:sticky lg:top-0 lg:z-30 lg:h-dvh lg:w-auto lg:translate-x-0",
          collapsed ? "lg:overflow-visible lg:px-3" : "lg:overflow-y-auto",
          menuOpen && "translate-x-0"
        )}
      >
        <div className={cn("flex h-8 items-center px-2", collapsed && "lg:justify-center lg:px-0")}>
          {collapsed ? (
            <span className="max-lg:hidden">
              <Brand compact />
            </span>
          ) : null}
          <span className={cn(collapsed && "lg:hidden")}>
            <Brand />
          </span>
        </div>

        <SidebarNav sections={NAV_SECTIONS} collapsed={collapsed} onNavigate={() => setMenuOpen(false)} />

        <div className="hidden border-t border-line pt-3 lg:block">
          <Button
            variant="ghost"
            size="sm"
            className="w-full"
            aria-pressed={collapsed}
            aria-label={collapsed ? "Expandir barra lateral" : "Contraer barra lateral"}
            onClick={toggleCollapsed}
          >
            {collapsed ? (
              <PanelLeftOpen className="size-4" aria-hidden="true" />
            ) : (
              <>
                <PanelLeftClose className="size-4" aria-hidden="true" />
                Contraer
              </>
            )}
          </Button>
        </div>
      </aside>

      <div className="flex min-w-0 flex-col">
        <TopBar
          menuOpen={menuOpen}
          menuControlsId={SIDEBAR_ID}
          onToggleMenu={() => setMenuOpen((open) => !open)}
          onLogout={handleLogout}
        />
        <main className="mx-auto w-full max-w-7xl px-4 py-6 sm:px-6 sm:py-8 lg:px-8">
          {/* Las páginas se cargan en diferido: el fallback queda dentro del layout para
              que la barra lateral no parpadee al navegar. */}
          <Suspense fallback={<p aria-live="polite" className="text-muted">Cargando...</p>}>{children}</Suspense>
        </main>
      </div>
    </div>
  );
}
