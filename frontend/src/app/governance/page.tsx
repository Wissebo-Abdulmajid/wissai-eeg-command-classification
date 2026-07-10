import { governanceControls } from "@/lib/constants";

export default function GovernancePage() {
  return (
    <div className="page">
      <section className="hero slimHero" aria-labelledby="governance-title">
        <div className="heroCopy">
          <p className="eyebrow">Governance</p>
          <h1 id="governance-title">Privacy, model controls, and safety boundaries are part of the product.</h1>
          <p className="heroLead">
            WissAI separates public classroom mode from future private research, live EEG adapters,
            and device command interfaces.
          </p>
        </div>
      </section>

      <section className="cardGrid three" aria-label="Governance controls">
        {governanceControls.map((control) => {
          const Icon = control.icon;
          return (
            <article className="card tallCard" key={control.title}>
              <Icon size={24} aria-hidden="true" />
              <h2>{control.title}</h2>
              <ul className="plainList">
                {control.points.map((point) => (
                  <li key={point}>{point}</li>
                ))}
              </ul>
            </article>
          );
        })}
      </section>

      <section className="sectionGrid twoColumns" aria-label="Claims boundary">
        <article className="panel dangerPanel">
          <p className="eyebrow">Claims boundary</p>
          <h2>No medical, clinical, assistive, emergency, live-hardware, or reliability claim.</h2>
          <p>
            The current public repository supports offline validation, teaching content, and replay
            simulation. Real hardware streaming and actionable device adapters remain future work.
          </p>
        </article>
        <article className="panel">
          <p className="eyebrow">Future adapter policy</p>
          <h2>Accepted commands are not automatically actions.</h2>
          <p>
            Future Device / IoT adapters need dry-run defaults, allowlists, explicit manual
            controls, event audit logs, and institutional deployment review before any real action
            path is enabled.
          </p>
        </article>
      </section>
    </div>
  );
}
