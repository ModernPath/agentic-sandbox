CREATE TABLE IF NOT EXISTS bag_check_scores (
  id TEXT PRIMARY KEY,
  username TEXT NOT NULL,
  score INTEGER NOT NULL,
  found INTEGER NOT NULL,
  missed INTEGER NOT NULL,
  false_alarms INTEGER NOT NULL,
  bags INTEGER NOT NULL,
  single_energy INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS bag_check_scores_created_idx ON bag_check_scores (created_at);
