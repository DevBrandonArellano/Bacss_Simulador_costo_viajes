import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import { AppLayout } from "../../components/AppLayout";
import { useAuth } from "./AuthContext";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <p aria-live="polite" className="grid min-h-dvh place-items-center text-muted">
        Cargando...
      </p>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <AppLayout>{children}</AppLayout>;
}
