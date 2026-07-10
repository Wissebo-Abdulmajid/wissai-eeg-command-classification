import { ClassroomLessons } from "@/components/status/ClassroomLessons";
import { classroomPath } from "@/lib/constants";

export default function ClassroomPage() {
  return (
    <div className="page">
      <section className="hero slimHero" aria-labelledby="classroom-title">
        <div className="heroCopy">
          <p className="eyebrow">Classroom Studio</p>
          <h1 id="classroom-title">Teach EEG, ML evaluation, replay simulation, and responsible data handling.</h1>
          <p className="heroLead">
            Classroom mode is intentionally public and bounded: synthetic/demo data, schema
            inspection, windowing, feature extraction, metrics, and replay concepts.
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="path-title">
        <div className="sectionHeading">
          <p className="eyebrow">Learning path</p>
          <h2 id="path-title">From CSV anatomy to replay events.</h2>
        </div>
        <div className="timeline">
          {classroomPath.map((step, index) => {
            const Icon = step.icon;
            return (
              <article className="timelineItem" key={step.title}>
                <div className="timelineIndex">{index + 1}</div>
                <Icon size={22} aria-hidden="true" />
                <div>
                  <h3>{step.title}</h3>
                  <p>{step.body}</p>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      <section className="sectionGrid twoColumns" aria-label="Classroom concepts">
        <article className="panel">
          <p className="eyebrow">EEG CSV anatomy</p>
          <h2>Required public schema</h2>
          <div className="codeList" aria-label="Required columns">
            {["Timestamp", "TP9", "AF7", "AF8", "TP10"].map((column) => (
              <code key={column}>{column}</code>
            ))}
          </div>
          <p>
            The schema explains what the platform expects before any windowing or replay step. It
            does not imply signal quality, subject readiness, or model performance.
          </p>
        </article>
        <article className="panel">
          <p className="eyebrow">Windowing and features</p>
          <h2>Rows become fixed-size examples, then deterministic features.</h2>
          <p>
            WissAI defaults to 40-sample windows over four EEG channels. Replay features use a
            public-safe channel-statistics feature set, currently `channel_stats_28`.
          </p>
        </article>
        <article className="panel">
          <p className="eyebrow">Leakage-aware evaluation</p>
          <h2>Overlapping windows are related evidence.</h2>
          <p>
            Random window-level splits can overstate performance when related windows from the same
            recording appear in both train and test sets. Recording-level evaluation is the safer
            research framing.
          </p>
        </article>
        <article className="panel">
          <p className="eyebrow">Metric explanations</p>
          <h2>Macro F1 keeps weak command labels visible.</h2>
          <p>
            Accuracy is easy to read, but macro F1 gives each command equal weight. Coverage and
            confidence explain threshold behavior in replay mode without claiming correctness.
          </p>
        </article>
      </section>

      <ClassroomLessons />
    </div>
  );
}
