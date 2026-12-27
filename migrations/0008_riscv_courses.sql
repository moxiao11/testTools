-- Independent credentials and explicit per-course consent for the read-only blog.
CREATE TABLE cs61c_keys (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);
CREATE TABLE mit6s081_keys (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);
CREATE TABLE blog_riscv (
  digest TEXT NOT NULL REFERENCES blog_progress(digest) ON DELETE CASCADE,
  course TEXT NOT NULL CHECK (course IN ('cs61c','6s081')),
  PRIMARY KEY (digest,course)
);
