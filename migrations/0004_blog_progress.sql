-- A short-lived, read-only grant belongs to one active browser session.
CREATE TABLE blog_progress (
  digest TEXT PRIMARY KEY,
  session_digest TEXT NOT NULL REFERENCES sessions(digest) ON DELETE CASCADE,
  expires INTEGER NOT NULL
);
CREATE INDEX blog_session ON blog_progress(session_digest);
CREATE INDEX blog_expiry ON blog_progress(expires);
