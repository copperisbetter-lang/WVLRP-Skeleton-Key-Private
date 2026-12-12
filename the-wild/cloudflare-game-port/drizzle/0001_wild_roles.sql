CREATE TABLE IF NOT EXISTS wild_roles (username TEXT PRIMARY KEY REFERENCES wild_accounts(username) ON DELETE CASCADE, role TEXT NOT NULL CHECK(role IN ('master','editor')), site_subject TEXT, CHECK((role='master' AND site_subject IS NOT NULL) OR (role='editor' AND site_subject IS NULL)));
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS wild_character_outfits (username TEXT PRIMARY KEY REFERENCES wild_accounts(username) ON DELETE CASCADE, outfit TEXT NOT NULL CHECK(outfit IN ('original','forest','evening')), updated_at INTEGER NOT NULL);
