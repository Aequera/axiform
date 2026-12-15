CREATE TABLE projects (
  id TEXT PRIMARY KEY NOT NULL,
  name TEXT NOT NULL,
  canonical_path TEXT NOT NULL UNIQUE,
  imported_at TEXT NOT NULL,
  last_scanned_at TEXT
);

CREATE TABLE scans (
  id TEXT PRIMARY KEY NOT NULL,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  scanner_version TEXT NOT NULL,
  started_at TEXT NOT NULL,
  completed_at TEXT,
  status TEXT NOT NULL CHECK (status IN ('running', 'completed', 'failed', 'cancelled'))
);

CREATE TABLE findings (
  id TEXT PRIMARY KEY NOT NULL,
  scan_id TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
  rule_id TEXT NOT NULL,
  severity TEXT NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low', 'info')),
  title TEXT NOT NULL,
  evidence_redacted TEXT NOT NULL,
  file_path TEXT,
  line_number INTEGER,
  remediation TEXT NOT NULL,
  fingerprint TEXT NOT NULL
);

CREATE TABLE suppressions (
  id TEXT PRIMARY KEY NOT NULL,
  finding_fingerprint TEXT NOT NULL UNIQUE,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT
);

CREATE TABLE audit_events (
  id TEXT PRIMARY KEY NOT NULL,
  category TEXT NOT NULL,
  action TEXT NOT NULL,
  subject_id TEXT,
  occurred_at TEXT NOT NULL,
  details_redacted TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE evaluation_datasets (
  id TEXT PRIMARY KEY NOT NULL,
  name TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE evaluation_cases (
  id TEXT PRIMARY KEY NOT NULL,
  dataset_id TEXT NOT NULL REFERENCES evaluation_datasets(id) ON DELETE CASCADE,
  input TEXT NOT NULL,
  expected_schema TEXT,
  assertions_json TEXT NOT NULL DEFAULT '[]'
);
