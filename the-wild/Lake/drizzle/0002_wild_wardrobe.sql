CREATE TABLE IF NOT EXISTS wild_wardrobe (id TEXT PRIMARY KEY, username TEXT NOT NULL REFERENCES wild_accounts(username) ON DELETE CASCADE, name TEXT NOT NULL, bytes INTEGER NOT NULL CHECK(bytes>0 AND bytes<=8388608), created_at INTEGER NOT NULL, UNIQUE(username,id));
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS wild_wardrobe_owner ON wild_wardrobe(username,created_at);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS wild_wardrobe_active (username TEXT PRIMARY KEY REFERENCES wild_accounts(username) ON DELETE CASCADE, item_id TEXT NOT NULL, FOREIGN KEY(username,item_id) REFERENCES wild_wardrobe(username,id) ON DELETE CASCADE);
