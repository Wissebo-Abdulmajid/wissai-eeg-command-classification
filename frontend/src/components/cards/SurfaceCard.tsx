import Link from "next/link";
import { ArrowRight } from "lucide-react";

import type { PlatformSurface } from "@/lib/constants";

const statusLabels: Record<PlatformSurface["status"], string> = {
  available: "Available now",
  guarded: "Governed research",
  planned: "Planned",
  future: "Future boundary",
};

export function SurfaceCard({ surface }: { surface: PlatformSurface }) {
  const Icon = surface.icon;

  return (
    <Link className="card surfaceCard" href={surface.href}>
      <div className="cardTop">
        <Icon size={24} aria-hidden="true" />
        <span className={`badge ${surface.status}`}>{statusLabels[surface.status]}</span>
      </div>
      <h3>{surface.title}</h3>
      <p className="surfaceLabel">{surface.label}</p>
      <p>{surface.summary}</p>
      <span className="inlineLink">
        Open surface
        <ArrowRight size={16} aria-hidden="true" />
      </span>
    </Link>
  );
}
