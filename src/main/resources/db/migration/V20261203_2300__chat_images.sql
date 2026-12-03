ALTER TABLE attachments ADD COLUMN chat_room_id VARCHAR(36) REFERENCES chat_rooms(id);
ALTER TABLE attachments DROP CONSTRAINT IF EXISTS attachments_target_type_check;
ALTER TABLE attachments ADD CONSTRAINT attachments_target_type_check CHECK (
    target_type IS NULL OR target_type IN ('POST','COMMENT','USER','INFO_ARTICLE','ARCHIVE','STUDY_RECORD','SITE_FEEDBACK','CHAT_IMAGE')
);
ALTER TABLE chat_rooms ADD COLUMN image_attachment_id BIGINT REFERENCES attachments(attachment_id);
CREATE TABLE chat_message_attachments (
    message_id BIGINT NOT NULL REFERENCES chat_messages(id),
    attachment_id BIGINT NOT NULL UNIQUE REFERENCES attachments(attachment_id),
    display_order INTEGER NOT NULL CHECK (display_order >= 0 AND display_order < 5),
    PRIMARY KEY (message_id, display_order)
);
CREATE INDEX idx_attachments_chat_room ON attachments(chat_room_id);
