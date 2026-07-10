import { ThresholdChart } from "@/components/charts/ThresholdChart";
import { MetricTile } from "@/components/metrics/MetricTile";

export default function ResearchPage() {
  return (
    <div className="page">
      <section className="hero slimHero" aria-labelledby="research-title">
        <div className="heroCopy">
          <p className="eyebrow">Research Workbench</p>
          <h1 id="research-title">Private aggregate results, reproducibility notes, and limitations.</h1>
          <p className="heroLead">
            This surface reports public-safe summaries only. It does not publish private EEG,
            notebook outputs, or model artefacts.
          </p>
        </div>
      </section>

      <section className="metricStrip" aria-label="Research result summary">
        <MetricTile label="Promoted replay-compatible baseline" value="0.67" detail="macro F1, private grouped-CV aggregate" tone="green" />
        <MetricTile label="Exploratory non-promoted run" value="0.73" detail="macro F1, labelled exploratory" tone="amber" />
        <MetricTile label="Public raw EEG rows" value="0" detail="not exposed by this interface" tone="blue" />
      </section>

      <section className="sectionGrid twoColumns" aria-label="Research status">
        <article className="panel">
          <p className="eyebrow">Promoted baseline</p>
          <h2>Macro F1 around 0.67 is the current promoted private aggregate baseline.</h2>
          <p>
            The promoted result is framed as replay-compatible private registry evidence, not as
            public live model readiness or operational reliability.
          </p>
        </article>
        <article className="panel warningPanel">
          <p className="eyebrow">Exploratory result</p>
          <h2>Macro F1 around 0.73 remains non-promoted.</h2>
          <p>
            The exploratory result is useful research signal, but it is not the locked promoted
            baseline because reproduction path, fold locking, and promotion controls differ.
          </p>
        </article>
      </section>

      <section className="sectionGrid twoColumns" aria-label="Confidence tradeoff">
        <article className="panel">
          <p className="eyebrow">Threshold behavior</p>
          <h2>Higher confidence thresholds can reduce coverage.</h2>
          <p>
            The chart uses private aggregate replay findings for teaching. It is not a public live
            prediction claim and should be read as a policy tradeoff demonstration.
          </p>
        </article>
        <ThresholdChart />
      </section>

      <section className="section" aria-labelledby="repro-title">
        <div className="sectionHeading">
          <p className="eyebrow">Reproducibility note</p>
          <h2 id="repro-title">Promotion requires locked evidence.</h2>
          <p>
            Future research work should keep grouped-CV folds, seeds, feature order, preprocessing
            parity, model metadata, checksums, and aggregate reporting under review before making
            stronger claims.
          </p>
        </div>
      </section>
    </div>
  );
}
