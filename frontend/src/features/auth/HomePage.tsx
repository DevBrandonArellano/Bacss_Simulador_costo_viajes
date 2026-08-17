import { Link } from "react-router-dom";
import { useAuth } from "./AuthContext";

export function HomePage() {
  const { user, logout } = useAuth();

  return (
    <div>
      <h1>Costos de Viaje</h1>
      <p>Hola, {user?.username}.</p>
      <p>
        Moneda: {user?.preferences.currency} · Distancia: {user?.preferences.distance_unit} ·
        Combustible: {user?.preferences.consumption_unit}
      </p>
      <p>
        <Link to="/dashboard">Dashboard</Link> · <Link to="/calculator">Calcular viaje</Link> ·{" "}
        <Link to="/trips">Historial de viajes</Link> · <Link to="/vehicles">Mis vehículos</Link> ·{" "}
        <Link to="/fuel-prices">Precios de combustible</Link> ·{" "}
        <Link to="/analysis">Proyección y punto de equilibrio</Link>
      </p>
      <button type="button" onClick={() => void logout()}>
        Cerrar sesión
      </button>
    </div>
  );
}
