CREATE TABLE sessions (
  digest TEXT PRIMARY KEY,
  owner TEXT NOT NULL,
  label TEXT NOT NULL,
  expires INTEGER NOT NULL
);
CREATE INDEX session_expiry ON sessions(expires);
CREATE TABLE tokens (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);
CREATE TABLE attempts (
  id INTEGER PRIMARY KEY,
  owner TEXT NOT NULL,
  version TEXT NOT NULL,
  problem TEXT NOT NULL,
  checks TEXT NOT NULL,
  passed INTEGER NOT NULL,
  total INTEGER NOT NULL,
  created INTEGER NOT NULL DEFAULT (unixepoch())
);
CREATE INDEX recent ON attempts(owner, version, id DESC);
CREATE INDEX best ON attempts(owner, version, problem, passed);
