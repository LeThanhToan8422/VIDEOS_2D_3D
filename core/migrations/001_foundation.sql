CREATE TABLE series(series_id TEXT PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'ACTIVE', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE episodes(episode_id TEXT PRIMARY KEY, series_id TEXT NOT NULL REFERENCES series, number INTEGER NOT NULL, title TEXT, status TEXT NOT NULL,
  priority INTEGER NOT NULL DEFAULT 0, target_publish_at TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, UNIQUE(series_id, number));
CREATE TABLE assets(asset_id TEXT PRIMARY KEY, episode_id TEXT NOT NULL REFERENCES episodes, type TEXT NOT NULL, part INTEGER NOT NULL DEFAULT 0,
  version INTEGER NOT NULL DEFAULT 1, storage_uri TEXT NOT NULL, checksum TEXT, size INTEGER, local INTEGER NOT NULL, created_at TEXT NOT NULL,
  UNIQUE(episode_id, type, part, version, storage_uri));
CREATE TABLE tasks(task_id TEXT PRIMARY KEY, type TEXT NOT NULL, lane TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL,
  priority INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0, max_attempts INTEGER NOT NULL, side_effect INTEGER NOT NULL DEFAULT 0,
  idempotency_key TEXT NOT NULL UNIQUE, not_before REAL NOT NULL DEFAULT 0, lease_owner TEXT, lease_until REAL, progress TEXT, error TEXT,
  correlation_id TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE INDEX tasks_ready ON tasks(status, lane, priority, not_before);
CREATE TABLE qa_reports(qa_id TEXT PRIMARY KEY, episode_id TEXT NOT NULL REFERENCES episodes, gates_passed INTEGER NOT NULL, score REAL,
  findings TEXT NOT NULL, reviewer TEXT NOT NULL, model_version TEXT, created_at TEXT NOT NULL);
CREATE TABLE publish_jobs(publish_job_id TEXT PRIMARY KEY, episode_id TEXT NOT NULL REFERENCES episodes, part INTEGER NOT NULL, platform TEXT NOT NULL,
  status TEXT NOT NULL, scheduled_at TEXT, idempotency_key TEXT NOT NULL UNIQUE, platform_post_id TEXT, url TEXT, error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE INDEX publish_status ON publish_jobs(status, scheduled_at);
CREATE TABLE agents(agent_id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, level TEXT NOT NULL, capabilities TEXT NOT NULL,
  prompt_version TEXT NOT NULL DEFAULT '1', enabled INTEGER NOT NULL DEFAULT 1, state TEXT NOT NULL DEFAULT 'IDLE', updated_at TEXT NOT NULL);
CREATE TABLE decisions(decision_id TEXT PRIMARY KEY, actor TEXT NOT NULL, evidence TEXT NOT NULL, options TEXT NOT NULL, decision TEXT NOT NULL,
  reason TEXT NOT NULL, confidence TEXT, expected TEXT, review_at TEXT, outcome TEXT, created_at TEXT NOT NULL);
CREATE TABLE incidents(incident_id TEXT PRIMARY KEY, severity INTEGER NOT NULL, subsystem TEXT NOT NULL, resource TEXT NOT NULL, cause TEXT NOT NULL,
  actions TEXT, resolution TEXT, recurrence INTEGER NOT NULL DEFAULT 0, opened_at TEXT NOT NULL, resolved_at TEXT);
CREATE UNIQUE INDEX incidents_open ON incidents(subsystem, resource) WHERE resolved_at IS NULL;
CREATE TABLE system_config_versions(key TEXT NOT NULL, version INTEGER NOT NULL, value TEXT NOT NULL, changed_by TEXT NOT NULL, reason TEXT NOT NULL,
  created_at TEXT NOT NULL, PRIMARY KEY(key, version));
CREATE TABLE audit_events(id INTEGER PRIMARY KEY AUTOINCREMENT, actor TEXT NOT NULL, action TEXT NOT NULL, resource TEXT NOT NULL,
  before TEXT, after TEXT, reason TEXT, correlation_id TEXT, at TEXT NOT NULL);
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit_events BEGIN SELECT RAISE(ABORT, 'audit log chi duoc ghi them'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit_events BEGIN SELECT RAISE(ABORT, 'audit log chi duoc ghi them'); END;
