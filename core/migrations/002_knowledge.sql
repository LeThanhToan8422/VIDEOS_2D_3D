CREATE TABLE knowledge_entries(knowledge_id TEXT PRIMARY KEY, series_id TEXT NOT NULL, category TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'OPEN',
  note TEXT, resolved_at TEXT, version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, UNIQUE(series_id, category));
CREATE TABLE knowledge_evidence(knowledge_id TEXT NOT NULL REFERENCES knowledge_entries, episode_id TEXT NOT NULL, detail TEXT NOT NULL,
  severity TEXT NOT NULL, qa_id TEXT NOT NULL, seen_at TEXT NOT NULL, UNIQUE(knowledge_id, episode_id, detail));
