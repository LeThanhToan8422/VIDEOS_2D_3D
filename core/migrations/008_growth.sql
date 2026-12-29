CREATE TABLE comment_replies(comment_id TEXT PRIMARY KEY, status TEXT NOT NULL, reason TEXT, text TEXT, created_at TEXT NOT NULL, sent_at TEXT);
CREATE TABLE metric_detail(item TEXT NOT NULL, day TEXT NOT NULL, name TEXT NOT NULL, value REAL, source TEXT NOT NULL, PRIMARY KEY(item, day, name));
