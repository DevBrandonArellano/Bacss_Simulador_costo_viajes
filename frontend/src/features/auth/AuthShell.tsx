import { CheckCircle2 } from "lucide-react";
import type { ReactNode } from "react";

import { Brand } from "../../components/Brand";
import { Card } from "../../components/ui/Card";

const HIGHLIGHTS = [
  "Compara el costo real de cada vehículo antes de salir",
  "Perfil de uso ciudad / carretera en cada viaje",
  "Mantenimiento, seguro y costo total de propiedad en un solo lugar",
];

/** Pantallas de acceso: panel de presentación a la izquierda y formulario en tarjeta. */
export function AuthShell({ children, footer }: { children: ReactNode; footer?: ReactNode }) {
  return (
    <div className="grid min-h-dvh bg-page text-ink lg:grid-cols-[1.1fr_1fr]">
      <section
        aria-label="Presentación"
        className="hidden flex-col justify-center gap-8 bg-linear-to-br from-hero-from to-hero-to p-16 text-on-hero-ink lg:flex"
      >
        <Brand tone="onHero" />
        <p className="m-0 max-w-xl text-4xl font-extrabold leading-tight tracking-tight">
          Sabe cuánto te cuesta cada viaje y con qué vehículo conviene hacerlo
        </p>
        <ul className="m-0 grid list-none gap-3 p-0 text-lg">
          {HIGHLIGHTS.map((text) => (
            <li key={text} className="flex items-center gap-3">
              <CheckCircle2 className="size-5 shrink-0" aria-hidden="true" />
              {text}
            </li>
          ))}
        </ul>
      </section>

      <div className="flex flex-col items-center justify-center gap-6 p-6">
        <div className="lg:hidden">
          <Brand />
        </div>
        <Card className="w-full max-w-md p-8 shadow-float">{children}</Card>
        {footer && <p className="m-0 text-sm text-muted">{footer}</p>}
      </div>
    </div>
  );
}
