-- chi them bang moi: tien trinh dang chay ban cu khong bi anh huong
CREATE TABLE claude_calls(id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, day TEXT NOT NULL, role TEXT NOT NULL);
CREATE INDEX claude_calls_day ON claude_calls(day);
CREATE TABLE metrics(platform TEXT NOT NULL, item TEXT NOT NULL, day TEXT NOT NULL, views INTEGER, likes INTEGER, comments INTEGER, reach INTEGER,
  source TEXT NOT NULL, PRIMARY KEY(platform, item, day));
CREATE TABLE experiments(experiment_id TEXT PRIMARY KEY, hypothesis TEXT NOT NULL, platform TEXT NOT NULL, baseline TEXT NOT NULL, variant TEXT NOT NULL,
  min_sample INTEGER NOT NULL, age_days INTEGER NOT NULL, status TEXT NOT NULL, result TEXT, decision TEXT, created_at TEXT NOT NULL, closed_at TEXT);
CREATE TABLE decision_keys(key TEXT NOT NULL, decision_id TEXT NOT NULL REFERENCES decisions, open INTEGER NOT NULL, PRIMARY KEY(decision_id));
CREATE UNIQUE INDEX decision_open ON decision_keys(key) WHERE open=1;
