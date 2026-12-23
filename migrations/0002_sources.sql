-- Existing grading keys keep their original permissions.
CREATE TABLE source_readers (owner TEXT PRIMARY KEY, digest TEXT NOT NULL UNIQUE);

CREATE TABLE sync_devices (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);

CREATE TABLE source_versions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  owner TEXT NOT NULL,
  hw TEXT NOT NULL,
  revision TEXT NOT NULL,
  size INTEGER NOT NULL,
  created INTEGER NOT NULL DEFAULT (unixepoch()),
  payload BLOB,
  object_key TEXT,
  CHECK ((payload IS NULL) <> (object_key IS NULL))
);
CREATE INDEX source_history ON source_versions(owner, hw, id DESC);
CREATE TABLE source_pins (
  owner TEXT NOT NULL,
  hw TEXT NOT NULL,
  version_id INTEGER NOT NULL,
  PRIMARY KEY(owner, hw)
);
