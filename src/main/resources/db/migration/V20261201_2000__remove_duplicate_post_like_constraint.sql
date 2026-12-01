-- An older Hibernate-created constraint duplicates the explicitly named constraint.
-- Keep the canonical unique constraint and all rows. Never cascade dependencies.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM pg_constraint legacy
        JOIN pg_constraint canonical ON canonical.conrelid = legacy.conrelid
        JOIN pg_index legacy_index ON legacy_index.indexrelid = legacy.conindid
        JOIN pg_index canonical_index ON canonical_index.indexrelid = canonical.conindid
        WHERE legacy.conrelid = 'public.post_likes'::regclass
          AND legacy.conname = 'uk5l2rj28vw5oj6f7ox746grokg'
          AND canonical.conname = 'uk_post_like_user_post'
          AND legacy.contype = 'u' AND canonical.contype = 'u'
          AND legacy.conkey = canonical.conkey
          AND legacy.condeferrable = canonical.condeferrable
          AND legacy.condeferred = canonical.condeferred
          AND legacy.convalidated AND canonical.convalidated
          AND legacy_index.indisvalid AND canonical_index.indisvalid
          AND legacy_index.indisready AND canonical_index.indisready
          AND legacy_index.indnullsnotdistinct = canonical_index.indnullsnotdistinct
          AND NOT EXISTS (SELECT 1 FROM pg_constraint dependency
                          WHERE dependency.contype = 'f' AND dependency.conindid = legacy.conindid)
    ) THEN
        ALTER TABLE public.post_likes DROP CONSTRAINT uk5l2rj28vw5oj6f7ox746grokg RESTRICT;
    END IF;
END $$;
