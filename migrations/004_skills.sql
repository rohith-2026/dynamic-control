CREATE TABLE IF NOT EXISTS skill_settings(
    name TEXT PRIMARY KEY, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)), updated_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS events_by_type ON events(type,created_at);
INSERT OR IGNORE INTO schema_migrations(version) VALUES(4);
