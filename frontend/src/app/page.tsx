import Link from "next/link";
import { ArrowRight, Database, FileText, ShieldCheck } from "lucide-react";

import { SurfaceCard } from "@/components/cards/SurfaceCard";
import { ApiStatusPanel } from "@/components/status/ApiStatusPanel";
import { RuntimeSignal } from "@/components/charts/RuntimeSignal";
import { platformSurfaces, safetyBoundaries } from "@/lib/constants";

export default function HomePage() {
  return (
    <div className="page">
      <section className="hero heroDashboard" aria-labelledby="home-title">
        <div className="heroCopy">
          <p className="eyebrow">WissAI Platform</p>
          <h1 id="home-title">EEG command intelligence, presented as a governed ML/BCI system.</h1>
          <p className="heroLead">
            A public-safe interface for classroom learning, replay-mode runtime inspection,
            private aggregate research reporting, and future safety-gated command adapters.
          </p>
          <div className="heroActions" aria-label="Primary navigation">
            <Link className="button primary" href="/replay">
              Open replay layer
              <ArrowRight size={18} aria-hidden="true" />
            </Link>
            <Link className="button secondary" href="/classroom">
              Classroom Studio
            </Link>
          </div>
        </div>
        <div className="heroPanel" aria-label="Platform operating boundary">
          <RuntimeSignal />
          <div className="heroPanelGrid">
            <div>
              <span className="metricValue">4</span>
              <span className="metricLabel">platform surfaces</span>
            </div>
            <div>
              <span className="metricValue">0</span>
              <span className="metricLabel">private artefacts loaded</span>
            </div>
          </div>
        </div>
      </section>

      <section className="sectionGrid twoColumns" aria-label="System status and boundary">
        <ApiStatusPanel />
        <article className="panel">
          <div className="sectionHeading compact">
            <p className="eyebrow">Public data boundary</p>
            <h2>Designed to explain the system without exposing sensitive data.</h2>
          </div>
          <ul className="checkList">
            {safetyBoundaries.map((boundary) => (
              <li key={boundary}>
                <ShieldCheck size={18} aria-hidden="true" />
                <span>{boundary}</span>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="section" aria-labelledby="surfaces-title">
        <div className="sectionHeading">
          <p className="eyebrow">Information architecture</p>
          <h2 id="surfaces-title">Four surfaces, one consistent operating model.</h2>
          <p>
            The frontend separates teaching, research reporting, replay runtime inspection, and
            future command adapter concerns instead of collapsing them into a single demo page.
          </p>
        </div>
        <div className="cardGrid four">
          {platformSurfaces.map((surface) => (
            <SurfaceCard key={surface.title} surface={surface} />
          ))}
        </div>
      </section>

      <section className="ctaBand" aria-label="Primary actions">
        <Link className="ctaCard" href="/api-docs">
          <FileText size={22} aria-hidden="true" />
          <span>
            <strong>Inspect API contract</strong>
            <span>Health, readiness, metadata, validation, windowing, replay, and lessons.</span>
          </span>
        </Link>
        <Link className="ctaCard" href="/governance">
          <Database size={22} aria-hidden="true" />
          <span>
            <strong>Review governance</strong>
            <span>Privacy, artefact controls, security boundaries, and future adapter gates.</span>
          </span>
        </Link>
      </section>
    </div>
  );
}
