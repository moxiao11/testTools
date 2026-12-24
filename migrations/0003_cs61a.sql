-- CLI credentials are independent of Colab tokens and device/source permissions.
CREATE TABLE cs61a_keys (
  owner TEXT PRIMARY KEY,
  digest TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);
