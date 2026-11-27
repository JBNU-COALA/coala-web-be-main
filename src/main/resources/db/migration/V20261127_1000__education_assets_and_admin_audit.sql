CREATE TABLE education_assets (
    id VARCHAR(36) PRIMARY KEY,
    challenge_id VARCHAR(80) NOT NULL REFERENCES education_challenges(id),
    name VARCHAR(250) NOT NULL,
    contents BYTEA NOT NULL,
    CONSTRAINT uk_education_asset UNIQUE(challenge_id, name)
);
ALTER TABLE admin_action_logs DROP CONSTRAINT IF EXISTS admin_action_logs_action_check;
ALTER TABLE admin_action_logs DROP CONSTRAINT IF EXISTS admin_action_logs_target_type_check;
ALTER TABLE admin_action_logs ADD CONSTRAINT admin_action_logs_target_type_check
    CHECK (target_type IN ('POST','COMMENT','USER','EDUCATION','EMPLOYMENT','ARCHIVE','OPERATIONS'));
ALTER TABLE admin_action_logs ADD CONSTRAINT admin_action_logs_action_check CHECK (action IN (
    'HIDE_POST','RESTORE_POST','DELETE_POST','LOCK_POST','UNLOCK_POST','HIDE_COMMENT','RESTORE_COMMENT','DELETE_COMMENT',
    'SANCTION_USER','HANDLE_REPORT','UPDATE_USER_ROLE','UPDATE_USER_PROFILE',
    'UPDATE_EDUCATION','IMPORT_EDUCATION','UPLOAD_EDUCATION_FILE','STOP_EDUCATION_INSTANCE',
    'UPDATE_EMPLOYMENT','DELETE_EMPLOYMENT','UPDATE_EMPLOYMENT_OPTION'));
