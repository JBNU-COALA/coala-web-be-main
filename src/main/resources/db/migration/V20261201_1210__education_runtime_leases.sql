CREATE TABLE education_runtime_leases (
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id),
    token VARCHAR(36) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);
