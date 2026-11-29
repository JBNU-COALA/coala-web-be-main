CREATE TABLE info_interest_preferences (
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    enabled BOOLEAN NOT NULL DEFAULT FALSE,
    keywords_json TEXT NOT NULL,
    categories_json TEXT NOT NULL,
    include_lab BOOLEAN NOT NULL DEFAULT FALSE,
    enabled_at TIMESTAMP NOT NULL
);
CREATE TABLE info_interest_deliveries (
    id VARCHAR(80) PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    article_id BIGINT NOT NULL REFERENCES info_articles(info_article_id) ON DELETE CASCADE,
    matched BOOLEAN NOT NULL,
    UNIQUE(user_id, article_id)
);
CREATE INDEX idx_info_interest_candidates ON info_articles(created_at, info_article_id);
