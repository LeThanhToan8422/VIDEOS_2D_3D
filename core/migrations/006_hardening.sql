-- chi them bang moi: tien trinh dang chay ban cu khong bi anh huong
CREATE TABLE actions(action_id TEXT PRIMARY KEY, key TEXT NOT NULL, title TEXT NOT NULL, owner TEXT NOT NULL, due TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'OPEN', note TEXT, created_at TEXT NOT NULL, closed_at TEXT);
CREATE UNIQUE INDEX actions_open ON actions(key) WHERE status='OPEN';
CREATE TABLE memory_notes(note_id TEXT PRIMARY KEY, grp TEXT NOT NULL, kind TEXT NOT NULL, content TEXT NOT NULL, source TEXT NOT NULL,
  confidence TEXT NOT NULL, review_after TEXT NOT NULL, version INTEGER NOT NULL, superseded_by TEXT, created_at TEXT NOT NULL);
CREATE TABLE breakers(provider TEXT PRIMARY KEY, failures INTEGER NOT NULL DEFAULT 0, open_until REAL NOT NULL DEFAULT 0, updated_at TEXT NOT NULL);
