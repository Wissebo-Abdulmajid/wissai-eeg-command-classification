export type HealthResponse = {
  status: string;
  service: string;
  version: string;
  mode: string;
};

export type ReadinessCheck = {
  ok: boolean;
  detail: string;
};

export type ReadinessResponse = {
  ready: boolean;
  service: string;
  mode: string;
  checks: Record<string, ReadinessCheck>;
};

export type MetadataResponse = {
  supported_eeg_columns: string[];
  supported_feature_sets: string[];
  public_labels: string[];
  modes_available: string[];
  limitations: string[];
};

export type ReplayRequest = {
  csv_text?: string;
  confidence_threshold: number;
  window_size: number;
  step_size: number;
  max_windows: number | null;
  dry_run: boolean;
  feature_set?: string;
};

export type ReplayEventSummary = {
  event_type: string;
  window_index: number;
  timestamp_start: string | number | null;
  timestamp_end: string | number | null;
  predicted_label: string | null;
  confidence: number | null;
  accepted: boolean | null;
  reason: string | null;
  metadata: Record<string, unknown>;
};

export type ReplaySummary = {
  total_windows?: number;
  total_predictions?: number;
  accepted_predictions?: number;
  rejected_predictions?: number;
  acceptance_rate?: number;
  mean_confidence?: number | null;
  predictor_name?: string;
  feature_set?: string;
  [key: string]: unknown;
};

export type ReplayResponse = {
  summary: ReplaySummary;
  events: ReplayEventSummary[];
  is_demo_predictor: boolean;
  warnings: string[];
};

export type TeachingLesson = {
  lesson_id: string;
  title: string;
  objective: string;
  key_points: string[];
  student_prompt: string;
  lecturer_note: string;
  related_docs: string[];
};

export type TeachingLessonsResponse = {
  lessons: TeachingLesson[];
};
