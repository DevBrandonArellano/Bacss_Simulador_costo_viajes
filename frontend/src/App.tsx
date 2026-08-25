import { Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./features/auth/AuthContext";
import { HomePage } from "./features/auth/HomePage";
import { LoginPage } from "./features/auth/LoginPage";
import { ProtectedRoute } from "./features/auth/ProtectedRoute";
import { RegisterPage } from "./features/auth/RegisterPage";

// Route-level code splitting: these pages (and their dependencies, e.g.
// chart.js on the dashboard) are only fetched when the user actually
// navigates there, instead of bloating the initial bundle every visitor
// downloads just to see the login/home screen (ISO 25010 performance
// efficiency — time behavior).
const DashboardPage = lazy(() =>
  import("./features/dashboard/DashboardPage").then((m) => ({ default: m.DashboardPage }))
);
const FuelLogsPage = lazy(() =>
  import("./features/fuel/FuelLogsPage").then((m) => ({ default: m.FuelLogsPage }))
);
const FuelPricesPage = lazy(() =>
  import("./features/fuel/FuelPricesPage").then((m) => ({ default: m.FuelPricesPage }))
);
const AnalysisPage = lazy(() =>
  import("./features/trips/AnalysisPage").then((m) => ({ default: m.AnalysisPage }))
);
const CalculatorPage = lazy(() =>
  import("./features/trips/CalculatorPage").then((m) => ({ default: m.CalculatorPage }))
);
const TripsListPage = lazy(() =>
  import("./features/trips/TripsListPage").then((m) => ({ default: m.TripsListPage }))
);
const VehicleOwnershipPage = lazy(() =>
  import("./features/vehicles/VehicleOwnershipPage").then((m) => ({
    default: m.VehicleOwnershipPage,
  }))
);
const VehicleConsumptionPage = lazy(() =>
  import("./features/vehicles/VehicleConsumptionPage").then((m) => ({
    default: m.VehicleConsumptionPage,
  }))
);
const VehiclesPage = lazy(() =>
  import("./features/vehicles/VehiclesPage").then((m) => ({ default: m.VehiclesPage }))
);

function RouteFallback() {
  return <p aria-live="polite">Cargando...</p>;
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <HomePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles"
              element={
                <ProtectedRoute>
                  <VehiclesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/fuel-prices"
              element={
                <ProtectedRoute>
                  <FuelPricesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/calculator"
              element={
                <ProtectedRoute>
                  <CalculatorPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/trips"
              element={
                <ProtectedRoute>
                  <TripsListPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <DashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles/:vehicleId/fuel-logs"
              element={
                <ProtectedRoute>
                  <FuelLogsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/analysis"
              element={
                <ProtectedRoute>
                  <AnalysisPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles/:vehicleId/ownership"
              element={
                <ProtectedRoute>
                  <VehicleOwnershipPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles/:vehicleId/consumption"
              element={
                <ProtectedRoute>
                  <VehicleConsumptionPage />
                </ProtectedRoute>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
