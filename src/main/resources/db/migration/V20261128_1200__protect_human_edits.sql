ALTER TABLE info_articles ADD COLUMN human_edited BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE posts ADD COLUMN human_edited BOOLEAN NOT NULL DEFAULT FALSE;
-- Earlier research edits already opted out of automated import.
UPDATE info_articles SET human_edited = TRUE WHERE publication_year IS NOT NULL AND NOT publication_managed;
