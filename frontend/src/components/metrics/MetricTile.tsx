type MetricTone = "green" | "amber" | "blue" | "neutral";

export function MetricTile({
  label,
  value,
  detail,
  tone = "neutral",
}: {
  label: string;
  value: string | number;
  detail: string;
  tone?: MetricTone;
}) {
  return (
    <article className={`metricTile ${tone}`}>
      <span className="metricLabel">{label}</span>
      <strong className="metricValue">{value}</strong>
      <span className="metricDetail">{detail}</span>
    </article>
  );
}
