import {
  Activity,
  BookOpen,
  BrainCircuit,
  DatabaseZap,
  FileCheck2,
  Gauge,
  GraduationCap,
  LockKeyhole,
  Network,
  RadioTower,
  ShieldCheck,
  SlidersHorizontal,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

export type PlatformSurface = {
  title: string;
  href: string;
  label: string;
  summary: string;
  status: "available" | "planned" | "future" | "guarded";
  icon: LucideIcon;
};

export const platformSurfaces: PlatformSurface[] = [
  {
    title: "Classroom Studio",
    href: "/classroom",
    label: "Public synthetic/demo data",
    summary:
      "Guided EEG CSV anatomy, windowing, feature extraction, leakage-aware evaluation, metrics, and replay teaching.",
    status: "available",
    icon: GraduationCap,
  },
  {
    title: "Research Workbench",
    href: "/research",
    label: "Aggregate public-safe reporting",
    summary:
      "Private experiment summaries, grouped-CV framing, model registry direction, reproducibility notes, and limitations.",
    status: "guarded",
    icon: BrainCircuit,
  },
  {
    title: "BCI Runtime Layer",
    href: "/replay",
    label: "Replay mode only",
    summary:
      "CSV replay through buffer, feature extraction, demo predictor or dry-run path, threshold policy, and event logs.",
    status: "available",
    icon: Activity,
  },
  {
    title: "Device / IoT Command Interface",
    href: "/governance",
    label: "Future safety-gated adapters",
    summary:
      "Adapter plugin boundary for accepted commands, allowlists, audit trails, dry-run defaults, and manual controls.",
    status: "future",
    icon: Network,
  },
];

export const navItems = [
  { href: "/", label: "Home" },
  { href: "/classroom", label: "Classroom" },
  { href: "/replay", label: "Replay" },
  { href: "/research", label: "Research" },
  { href: "/governance", label: "Governance" },
  { href: "/api-docs", label: "API Docs" },
];

export const safetyBoundaries = [
  "Public mode uses bundled synthetic sample data and demo prediction only.",
  "Replay and windowing responses expose counts, metadata, and events, not raw EEG rows.",
  "Private EEG recordings and model artefacts remain outside this public interface.",
  "No medical, clinical, assistive, emergency, live-hardware, or reliability claim is made.",
];

export const classroomPath = [
  {
    title: "Inspect CSV schema",
    body: "Identify Timestamp, TP9, AF7, AF8, and TP10 before any preprocessing.",
    icon: FileCheck2,
  },
  {
    title: "Create windows",
    body: "Convert rows into fixed-size 40 x 4 examples and discuss overlap dependence.",
    icon: SlidersHorizontal,
  },
  {
    title: "Extract features",
    body: "Use deterministic channel statistics with training and replay feature-order parity.",
    icon: DatabaseZap,
  },
  {
    title: "Evaluate carefully",
    body: "Prefer recording-level thinking and macro F1 when command balance is uneven.",
    icon: Gauge,
  },
  {
    title: "Run replay",
    body: "Trace stream, buffer, features, predictor, threshold, and public-safe session events.",
    icon: RadioTower,
  },
];

export const thresholdTradeoffs = [
  { threshold: 0.3, coverage: 0.715, acceptedAccuracy: 0.788 },
  { threshold: 0.4, coverage: 0.437, acceptedAccuracy: 0.884 },
  { threshold: 0.5, coverage: 0.323, acceptedAccuracy: 0.863 },
  { threshold: 0.7, coverage: 0.177, acceptedAccuracy: 0.857 },
];

export const endpointGroups = [
  {
    title: "Service status",
    endpoints: [
      { method: "GET", path: "/health", description: "Lightweight service health." },
      { method: "GET", path: "/ready", description: "Public dependency readiness checks." },
    ],
  },
  {
    title: "Classroom API",
    endpoints: [
      {
        method: "GET",
        path: "/api/v1/metadata",
        description: "Supported columns, labels, feature sets, modes, and limitations.",
      },
      {
        method: "POST",
        path: "/api/v1/validate-csv",
        description: "Validate CSV text against the public EEG schema.",
      },
      {
        method: "POST",
        path: "/api/v1/window",
        description: "Return validation state and window counts without raw rows.",
      },
      {
        method: "GET",
        path: "/api/v1/teaching/lessons",
        description: "Structured teaching lessons for classroom mode.",
      },
    ],
  },
  {
    title: "Replay API",
    endpoints: [
      {
        method: "POST",
        path: "/api/v1/replay",
        description: "Run demo predictor or dry-run replay and return session events.",
      },
    ],
  },
];

export const governanceControls = [
  {
    title: "Data privacy",
    icon: LockKeyhole,
    points: [
      "Public frontend never bundles raw private EEG recordings.",
      "CSV examples are described structurally; raw rows are not surfaced in replay tables.",
      "Future private research access requires authentication, authorisation, and audit logging.",
    ],
  },
  {
    title: "Model governance",
    icon: BookOpen,
    points: [
      "Promoted baselines require locked splits, feature specifications, seeds, and checksums.",
      "Exploratory results remain labelled until reproduction paths are complete.",
      "Private model artefacts are not loaded by this public frontend.",
    ],
  },
  {
    title: "Security boundaries",
    icon: ShieldCheck,
    points: [
      "Public classroom mode requires no secrets.",
      "Device and IoT command adapters remain future safety-gated plugins.",
      "Dry-run defaults, allowlists, manual override, and audit logs are required before real adapters.",
    ],
  },
];
