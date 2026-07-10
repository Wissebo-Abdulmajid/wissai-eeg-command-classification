import { ReplayWorkbench } from "@/components/status/ReplayWorkbench";

export default function ReplayPage() {
  return (
    <div className="page">
      <section className="hero slimHero" aria-labelledby="replay-title">
        <div className="heroCopy">
          <p className="eyebrow">BCI Runtime Layer</p>
          <h1 id="replay-title">Replay-mode command sessions with explicit confidence policy.</h1>
          <p className="heroLead">
            Configure public API replay against the bundled synthetic sample. Results show session
            summaries and event metadata only; raw EEG rows are not exposed.
          </p>
        </div>
      </section>
      <ReplayWorkbench />
    </div>
  );
}
