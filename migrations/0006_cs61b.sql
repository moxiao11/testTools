-- A CS 61B login may not issue, replace or revoke a CS 61A credential.
CREATE TABLE cs61b_keys (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);

-- Existing short-lived blog grants only cover CMU / 61A.
CREATE TABLE blog_cs61b (
  digest TEXT PRIMARY KEY REFERENCES blog_progress(digest) ON DELETE CASCADE
);
