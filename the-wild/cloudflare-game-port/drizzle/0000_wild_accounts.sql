CREATE TABLE IF NOT EXISTS wild_accounts (username TEXT PRIMARY KEY, display_name TEXT NOT NULL, avatar TEXT NOT NULL CHECK(avatar IN ('male','female')), salt TEXT NOT NULL, password_hash TEXT NOT NULL, created_at INTEGER NOT NULL);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS wild_sessions (token_hash TEXT PRIMARY KEY, username TEXT NOT NULL REFERENCES wild_accounts(username) ON DELETE CASCADE, expires_at INTEGER NOT NULL);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS wild_sessions_expiry ON wild_sessions(expires_at);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS wild_rate (key TEXT PRIMARY KEY, hits INTEGER NOT NULL, expires_at INTEGER NOT NULL);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS wild_rate_expiry ON wild_rate(expires_at);
