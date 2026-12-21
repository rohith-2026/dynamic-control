CREATE TABLE IF NOT EXISTS task_progress(
  task_id TEXT PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE,
  plan_hash TEXT NOT NULL,
  total INTEGER NOT NULL,
  completed INTEGER NOT NULL,
  uncertain INTEGER NOT NULL,
  outputs TEXT NOT NULL
);
INSERT OR IGNORE INTO schema_migrations(version) VALUES(5);
