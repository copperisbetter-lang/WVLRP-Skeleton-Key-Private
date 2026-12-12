CREATE TABLE IF NOT EXISTS wild_test_outfit_chunks (
 object_key TEXT NOT NULL,
 part INTEGER NOT NULL CHECK(part BETWEEN 0 AND 15),
 bytes BLOB NOT NULL CHECK(length(bytes) BETWEEN 1 AND 524288),
 PRIMARY KEY (object_key, part)
);
