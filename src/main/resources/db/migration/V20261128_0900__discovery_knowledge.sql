CREATE TABLE discovery_knowledge (
    source_key VARCHAR(64) PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    source_url VARCHAR(1000) NOT NULL,
    source_date DATE NOT NULL,
    tag VARCHAR(30) NOT NULL,
    evidence_hash VARCHAR(64) NOT NULL,
    model VARCHAR(100) NOT NULL,
    content TEXT NOT NULL
);
CREATE INDEX idx_discovery_knowledge_source_date ON discovery_knowledge(source_date DESC);
