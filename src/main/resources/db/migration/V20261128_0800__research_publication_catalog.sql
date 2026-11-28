ALTER TABLE info_articles ALTER COLUMN title TYPE VARCHAR(500);
ALTER TABLE info_articles ADD COLUMN publication_year INTEGER;
ALTER TABLE info_articles ADD COLUMN publication_key VARCHAR(64);
CREATE UNIQUE INDEX uq_info_articles_publication_key ON info_articles(publication_key);
ALTER TABLE info_articles ADD CONSTRAINT ck_info_publication_year CHECK (publication_year IS NULL OR publication_year BETWEEN 1900 AND 2200);
