"use client";

import { RefreshCw, Server, ShieldCheck, TriangleAlert } from "lucide-react";
import { useCallback, useEffect, useState } from "react";

import { getHealth, getMetadata, getReadiness } from "@/lib/api";
import type { HealthResponse, MetadataResponse, ReadinessResponse } from "@/lib/types";

type StatusState = {
  loading: boolean;
  error: string | null;
  health: HealthResponse | null;
  readiness: ReadinessResponse | null;
  metadata: MetadataResponse | null;
};

const initialState: StatusState = {
  loading: true,
  error: null,
  health: null,
  readiness: null,
  metadata: null,
};

export function ApiStatusPanel() {
  const [state, setState] = useState<StatusState>(initialState);

  const loadStatus = useCallback(async (markLoading = true) => {
    if (markLoading) {
      setState((current) => ({ ...current, loading: true, error: null }));
    }
    try {
      const [health, readiness, metadata] = await Promise.all([
        getHealth(),
        getReadiness(),
        getMetadata(),
      ]);
      setState({ loading: false, error: null, health, readiness, metadata });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Could not reach the API.";
      setState({ ...initialState, loading: false, error: message });
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void loadStatus(false);
    }, 0);

    return () => window.clearTimeout(timer);
  }, [loadStatus]);

  const ready = state.readiness?.ready === true;

  return (
    <article className="panel statusPanel" aria-live="polite">
      <div className="statusHeader">
        <div>
          <p className="eyebrow">FastAPI status</p>
          <h2>Backend integration</h2>
        </div>
        <button className="iconButton" type="button" onClick={() => void loadStatus()} aria-label="Refresh API status">
          <RefreshCw size={18} aria-hidden="true" />
        </button>
      </div>

      {state.loading ? <p className="muted">Checking API status...</p> : null}

      {state.error ? (
        <div className="notice errorNotice">
          <TriangleAlert size={18} aria-hidden="true" />
          <span>{state.error}</span>
        </div>
      ) : null}

      {!state.loading && !state.error ? (
        <>
          <div className="statusRows">
            <div>
              <Server size={18} aria-hidden="true" />
              <span>Service</span>
              <strong>{state.health?.service ?? "unknown"}</strong>
            </div>
            <div>
              <ShieldCheck size={18} aria-hidden="true" />
              <span>Mode</span>
              <strong>{state.health?.mode ?? "unknown"}</strong>
            </div>
            <div>
              <span className={`statusDot ${ready ? "ok" : "bad"}`} aria-hidden="true" />
              <span>Ready</span>
              <strong>{ready ? "yes" : "no"}</strong>
            </div>
          </div>
          <div className="chipWrap" aria-label="Supported public feature sets">
            {state.metadata?.supported_feature_sets.map((featureSet) => (
              <span className="chip" key={featureSet}>
                {featureSet}
              </span>
            ))}
          </div>
          <p className="muted">
            Public labels and limitations are read from `/api/v1/metadata`; no private artefact
            status is inferred by the frontend.
          </p>
        </>
      ) : null}
    </article>
  );
}
