import { Activity, Binary, FileInput, ListChecks, RadioTower, SlidersHorizontal } from "lucide-react";

const steps = [
  { title: "CSV stream", body: "Synthetic sample rows replayed in order.", icon: FileInput },
  { title: "Window buffer", body: "Fixed-size windows with configured step.", icon: SlidersHorizontal },
  { title: "Features", body: "Channel statistics feature set.", icon: Binary },
  { title: "Predictor", body: "Demo predictor or dry-run path.", icon: Activity },
  { title: "Policy", body: "Confidence threshold accepts or rejects.", icon: ListChecks },
  { title: "Events", body: "Public-safe session summaries.", icon: RadioTower },
];

export function PipelineMap() {
  return (
    <div className="pipeline" aria-label="Replay pipeline">
      {steps.map((step) => {
        const Icon = step.icon;
        return (
          <article className="pipelineStep" key={step.title}>
            <Icon size={20} aria-hidden="true" />
            <h3>{step.title}</h3>
            <p>{step.body}</p>
          </article>
        );
      })}
    </div>
  );
}
