-- A private working copy can change without replacing the last public revision.
CREATE TABLE blog_articles (
  id TEXT PRIMARY KEY,
  revision INTEGER NOT NULL CHECK (revision > 0),
  modified INTEGER NOT NULL,
  draft TEXT NOT NULL CHECK (json_valid(draft)),
  live TEXT CHECK (live IS NULL OR json_valid(live)),
  published INTEGER,
  public_revision INTEGER,
  write_id TEXT NOT NULL,
  CHECK ((live IS NULL) = (public_revision IS NULL)),
  CHECK ((live IS NULL) = (published IS NULL))
);
CREATE INDEX blog_article_index ON blog_articles(published DESC, id DESC) WHERE live IS NOT NULL;
CREATE INDEX blog_article_modified ON blog_articles(modified DESC, id DESC);
CREATE TABLE blog_article_images (
  article TEXT NOT NULL REFERENCES blog_articles(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  photo TEXT NOT NULL CHECK (length(photo) <= 480000),
  PRIMARY KEY (article, name)
);
