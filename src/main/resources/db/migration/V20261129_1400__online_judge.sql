CREATE TABLE judge_problems (
    id VARCHAR(80) PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    statement TEXT NOT NULL,
    samples_json TEXT NOT NULL,
    tests_json TEXT NOT NULL,
    published BOOLEAN NOT NULL DEFAULT FALSE,
    version BIGINT NOT NULL DEFAULT 0
);
CREATE TABLE judge_submissions (
    id VARCHAR(36) PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    problem_id VARCHAR(80) NOT NULL REFERENCES judge_problems(id),
    language VARCHAR(20) NOT NULL,
    source TEXT NOT NULL,
    verdict VARCHAR(40) NOT NULL,
    diagnostic TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    finished_at TIMESTAMP
);
CREATE INDEX idx_judge_submissions_owner_time ON judge_submissions(user_id, created_at);
