-- Keep deletion tombstones for collected-file deduplication.
ALTER TABLE attachments ADD COLUMN purged_at TIMESTAMP;
-- Unknown legacy deletion dates receive a full retention period from migration.
UPDATE attachments SET deleted_at = CURRENT_TIMESTAMP WHERE status = 'DELETED' AND deleted_at IS NULL;
CREATE INDEX idx_attachments_cleanup_deleted ON attachments (status, deleted_at, purged_at);
CREATE INDEX idx_attachments_storage_status ON attachments (storage_path, status);
