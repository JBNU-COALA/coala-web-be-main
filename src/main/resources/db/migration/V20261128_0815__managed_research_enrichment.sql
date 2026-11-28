ALTER TABLE info_articles ADD COLUMN publication_managed BOOLEAN NOT NULL DEFAULT FALSE;
-- Only untouched records from the initial research import can be enriched automatically.
-- Conservatively retain any record changed since creation, including manual edits.
UPDATE info_articles SET publication_managed = TRUE
WHERE publication_key IS NOT NULL AND created_at = updated_at;
