-- chi them bang moi
CREATE TABLE comments(comment_id TEXT PRIMARY KEY, platform TEXT NOT NULL, item TEXT, at TEXT NOT NULL, text TEXT NOT NULL, likes INTEGER NOT NULL DEFAULT 0, kind TEXT NOT NULL);
CREATE TABLE bench_runs(run_id TEXT PRIMARY KEY, name TEXT NOT NULL, label TEXT NOT NULL, score REAL NOT NULL, errors INTEGER NOT NULL, seconds REAL NOT NULL,
  detail TEXT NOT NULL, verdict TEXT NOT NULL, at TEXT NOT NULL);
