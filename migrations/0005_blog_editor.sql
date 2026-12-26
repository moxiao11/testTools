-- Editing and read-only progress grants have independent lifetimes and scopes.
CREATE TABLE blog_editors (
  digest TEXT PRIMARY KEY,
  session_digest TEXT NOT NULL REFERENCES sessions(digest) ON DELETE CASCADE,
  expires INTEGER NOT NULL
);
CREATE INDEX blog_editor_session ON blog_editors(session_digest);
CREATE INDEX blog_editor_expiry ON blog_editors(expires);
CREATE TABLE blog_now (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  revision INTEGER NOT NULL DEFAULT 0,
  entries TEXT NOT NULL
);
INSERT INTO blog_now (id, entries) VALUES (1, '[]');
CREATE TABLE blog_notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  published TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M','now','+8 hours')),
  text TEXT NOT NULL,
  mood TEXT NOT NULL DEFAULT '',
  revision INTEGER NOT NULL DEFAULT 1,
  request_id TEXT NOT NULL UNIQUE,
  photo BLOB
);
