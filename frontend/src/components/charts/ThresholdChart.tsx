import { thresholdTradeoffs } from "@/lib/constants";

export function ThresholdChart() {
  return (
    <article className="panel chartPanel" aria-label="Threshold tradeoff chart">
      <div className="chartLegend">
        <span>
          <i className="legendCoverage" /> Coverage
        </span>
        <span>
          <i className="legendAccuracy" /> Accepted accuracy
        </span>
      </div>
      <div className="chartRows">
        {thresholdTradeoffs.map((row) => (
          <div className="chartRow" key={row.threshold}>
            <span className="chartLabel">{row.threshold.toFixed(1)}</span>
            <div className="barTrack" aria-label={`Coverage ${(row.coverage * 100).toFixed(1)} percent`}>
              <span className="coverageBar" style={{ width: `${row.coverage * 100}%` }} />
            </div>
            <div
              className="barTrack"
              aria-label={`Accepted accuracy ${(row.acceptedAccuracy * 100).toFixed(1)} percent`}
            >
              <span className="accuracyBar" style={{ width: `${row.acceptedAccuracy * 100}%` }} />
            </div>
          </div>
        ))}
      </div>
      <p className="chartNote">
        Private aggregate replay findings for teaching only; not public live prediction evidence.
      </p>
    </article>
  );
}
