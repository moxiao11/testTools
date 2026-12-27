-- CS:APP credentials are independent from CS 61A and CS 61B.
CREATE TABLE csapp_keys (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);

-- Previously granted blog tokens cannot read this course.
CREATE TABLE blog_csapp (
  digest TEXT PRIMARY KEY REFERENCES blog_progress(digest) ON DELETE CASCADE
);
