CREATE TABLE agent_content_reviews (
    id VARCHAR(64) PRIMARY KEY,
    target_type VARCHAR(30) NOT NULL,
    target_id VARCHAR(80) NOT NULL,
    source_hash VARCHAR(64) NOT NULL,
    recommendation VARCHAR(30) NOT NULL,
    status VARCHAR(30) NOT NULL,
    model VARCHAR(100) NOT NULL,
    review_json TEXT NOT NULL,
    receipt_json TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    version BIGINT NOT NULL DEFAULT 0
);
CREATE INDEX idx_agent_content_reviews_status ON agent_content_reviews(status, created_at);
CREATE INDEX idx_agent_content_reviews_target ON agent_content_reviews(target_type, target_id);
