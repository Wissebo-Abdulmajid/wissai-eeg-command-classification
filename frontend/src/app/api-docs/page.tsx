import { ApiStatusPanel } from "@/components/status/ApiStatusPanel";
import { endpointGroups } from "@/lib/constants";

export default function ApiDocsPage() {
  return (
    <div className="page">
      <section className="hero slimHero" aria-labelledby="api-title">
        <div className="heroCopy">
          <p className="eyebrow">API Docs</p>
          <h1 id="api-title">FastAPI endpoints for public classroom and replay workflows.</h1>
          <p className="heroLead">
            The frontend consumes the public FastAPI contract through a Next.js proxy. No secrets or
            private data are required for classroom mode.
          </p>
        </div>
      </section>

      <section className="sectionGrid twoColumns" aria-label="API runtime status">
        <ApiStatusPanel />
        <article className="panel">
          <p className="eyebrow">Public classroom mode</p>
          <h2>Request and response contracts expose workflow metadata, not raw replay rows.</h2>
          <p>
            `/api/v1/replay` runs demo predictor or dry-run sessions and returns summary metrics,
            event metadata, demo status, and warnings. `/api/v1/window` returns counts only.
          </p>
        </article>
      </section>

      <section className="section" aria-labelledby="endpoint-title">
        <div className="sectionHeading">
          <p className="eyebrow">Endpoint inventory</p>
          <h2 id="endpoint-title">FastAPI surface used by the frontend.</h2>
        </div>
        <div className="endpointGroups">
          {endpointGroups.map((group) => (
            <article className="panel" key={group.title}>
              <h3>{group.title}</h3>
              <div className="endpointList">
                {group.endpoints.map((endpoint) => (
                  <div className="endpointRow" key={`${endpoint.method}-${endpoint.path}`}>
                    <span className={`method method${endpoint.method}`}>{endpoint.method}</span>
                    <code>{endpoint.path}</code>
                    <span>{endpoint.description}</span>
                  </div>
                ))}
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
