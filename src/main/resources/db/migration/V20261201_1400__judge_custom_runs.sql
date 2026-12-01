ALTER TABLE judge_submissions ADD COLUMN execution_mode varchar(10) NOT NULL DEFAULT 'SUBMIT';
-- Base64 preserves custom input/output containing NUL, which PostgreSQL text cannot store directly.
ALTER TABLE judge_submissions ADD COLUMN stdin_base64 text NOT NULL DEFAULT '';
ALTER TABLE judge_submissions ADD COLUMN stdout_base64 text NOT NULL DEFAULT '';
ALTER TABLE judge_submissions ADD CONSTRAINT judge_execution_mode_check CHECK (execution_mode IN ('SUBMIT', 'RUN'));
CREATE INDEX idx_judge_submission_history ON judge_submissions(user_id, execution_mode, created_at DESC);
