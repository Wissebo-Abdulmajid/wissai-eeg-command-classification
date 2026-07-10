"use client";

import { Loader2, Play, RotateCcw, ShieldCheck, TriangleAlert } from "lucide-react";
import { useMemo, useState } from "react";

import { runReplay } from "@/lib/api";
import type { ReplayResponse } from "@/lib/types";
import { MetricTile } from "@/components/metrics/MetricTile";
import { PipelineMap } from "@/components/pipeline/PipelineMap";

function formatPercent(value: unknown): string {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return "n/a";
  }
  return `${Math.round(value * 100)}%`;
}

function formatConfidence(value: unknown): string {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return "n/a";
  }
  return value.toFixed(3);
}

export function ReplayWorkbench() {
  const [confidenceThreshold, setConfidenceThreshold] = useState(0.5);
  const [windowSize, setWindowSize] = useState(40);
  const [stepSize, setStepSize] = useState(20);
  const [maxWindows, setMaxWindows] = useState(5);
  const [dryRun, setDryRun] = useState(false);
  const [result, setResult] = useState<ReplayResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const accepted = useMemo(() => {
    if (!result) {
      return "n/a";
    }
    const value = result.summary.accepted_predictions;
    return typeof value === "number" ? value : "n/a";
  }, [result]);

  async function submitReplay() {
    setLoading(true);
    setError(null);
    try {
      const payload = await runReplay({
        confidence_threshold: confidenceThreshold,
        window_size: windowSize,
        step_size: stepSize,
        max_windows: maxWindows,
        dry_run: dryRun,
        feature_set: "channel_stats_28",
      });
      setResult(payload);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Replay request failed.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setConfidenceThreshold(0.5);
    setWindowSize(40);
    setStepSize(20);
    setMaxWindows(5);
    setDryRun(false);
    setResult(null);
    setError(null);
  }

  return (
    <section className="replayGrid" aria-label="Replay session workbench">
      <article className="panel controlsPanel">
        <div className="sectionHeading compact">
          <p className="eyebrow">Replay configuration</p>
          <h2>Public synthetic sample through `/api/v1/replay`.</h2>
        </div>

        <label className="field">
          <span>Confidence threshold</span>
          <input
            type="range"
            min="0"
            max="1"
            step="0.05"
            value={confidenceThreshold}
            onChange={(event) => setConfidenceThreshold(Number(event.target.value))}
          />
          <strong>{confidenceThreshold.toFixed(2)}</strong>
        </label>

        <div className="formGrid">
          <label className="field">
            <span>Window size</span>
            <input
              type="number"
              min="1"
              max="1000"
              value={windowSize}
              onChange={(event) => setWindowSize(Number(event.target.value))}
            />
          </label>
          <label className="field">
            <span>Step size</span>
            <input
              type="number"
              min="1"
              max="1000"
              value={stepSize}
              onChange={(event) => setStepSize(Number(event.target.value))}
            />
          </label>
          <label className="field">
            <span>Max windows</span>
            <input
              type="number"
              min="1"
              max="25"
              value={maxWindows}
              onChange={(event) => setMaxWindows(Number(event.target.value))}
            />
          </label>
        </div>

        <label className="toggle">
          <input type="checkbox" checked={dryRun} onChange={(event) => setDryRun(event.target.checked)} />
          <span>Dry-run without demo predictor</span>
        </label>

        <div className="buttonRow">
          <button className="button primary" type="button" onClick={() => void submitReplay()} disabled={loading}>
            {loading ? <Loader2 size={18} aria-hidden="true" /> : <Play size={18} aria-hidden="true" />}
            Run replay
          </button>
          <button className="button secondary" type="button" onClick={reset}>
            <RotateCcw size={18} aria-hidden="true" />
            Reset
          </button>
        </div>

        <div className="notice">
          <ShieldCheck size={18} aria-hidden="true" />
          <span>No CSV text is sent from this UI; the backend uses its bundled public sample.</span>
        </div>
        {error ? (
          <div className="notice errorNotice">
            <TriangleAlert size={18} aria-hidden="true" />
            <span>{error}</span>
          </div>
        ) : null}
      </article>

      <div className="replayMain">
        <PipelineMap />

        <section className="metricStrip" aria-label="Replay summary">
          <MetricTile label="Predictions" value={result?.summary.total_predictions ?? "n/a"} detail="windows processed by replay" tone="blue" />
          <MetricTile label="Accepted" value={accepted} detail="above confidence threshold" tone="green" />
          <MetricTile label="Acceptance rate" value={formatPercent(result?.summary.acceptance_rate)} detail="accepted predictions / predictions" tone="amber" />
          <MetricTile label="Mean confidence" value={formatConfidence(result?.summary.mean_confidence)} detail="reported by predictor" tone="neutral" />
        </section>

        <article className="panel">
          <div className="sectionHeading compact">
            <p className="eyebrow">Session events</p>
            <h2>Prediction metadata without raw EEG rows.</h2>
          </div>
          {result?.warnings.length ? (
            <div className="warningList">
              {result.warnings.map((warning) => (
                <span key={warning}>{warning}</span>
              ))}
            </div>
          ) : null}
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>Window</th>
                  <th>Type</th>
                  <th>Label</th>
                  <th>Confidence</th>
                  <th>Accepted</th>
                  <th>Reason</th>
                </tr>
              </thead>
              <tbody>
                {result?.events.length ? (
                  result.events.map((event) => (
                    <tr key={`${event.window_index}-${event.event_type}`}>
                      <td>{event.window_index}</td>
                      <td>{event.event_type}</td>
                      <td>{event.predicted_label ?? "n/a"}</td>
                      <td>{event.confidence === null ? "n/a" : event.confidence.toFixed(3)}</td>
                      <td>{event.accepted === null ? "n/a" : event.accepted ? "yes" : "no"}</td>
                      <td>{event.reason ?? "n/a"}</td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6}>Run a replay session to inspect public-safe events.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </article>
      </div>
    </section>
  );
}
