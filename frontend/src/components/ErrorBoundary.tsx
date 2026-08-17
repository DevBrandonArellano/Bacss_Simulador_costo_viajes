import { Component } from "react";
import type { ErrorInfo, ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  error: Error | null;
}

/**
 * Catches render-time errors anywhere below it so one broken page can't
 * take down the whole app with a blank white screen (ISO 25010
 * reliability — fault tolerance / recoverability). React error boundaries
 * only work as class components; there is no hook equivalent.
 */
export class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Unhandled UI error:", error, info.componentStack);
  }

  private handleReload = () => {
    this.setState({ error: null });
    window.location.assign("/");
  };

  render() {
    if (this.state.error) {
      return (
        <div role="alert" style={{ padding: "2rem", textAlign: "center" }}>
          <h1>Algo salió mal</h1>
          <p>
            Ocurrió un error inesperado en la aplicación. Puedes intentar volver al inicio.
          </p>
          <button type="button" onClick={this.handleReload}>
            Volver al inicio
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
