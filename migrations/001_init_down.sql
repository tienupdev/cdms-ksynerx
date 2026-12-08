BEGIN;

DROP TABLE IF EXISTS inventory_current_state CASCADE;
DROP TABLE IF EXISTS inventory_change CASCADE;
DROP TABLE IF EXISTS polling_progress CASCADE;
DROP TABLE IF EXISTS product CASCADE;

DROP TYPE IF EXISTS inventory_change_source;

COMMIT;