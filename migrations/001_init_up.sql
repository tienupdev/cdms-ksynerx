-- Change Database Schema - PostgreSQL

BEGIN;

-- For PostgreSQL version earlier than 13, 
-- uncomment this line to add `pgcrypto`, which is required for `gen_random_uuid()`.
-- CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Simple emulation of the system's product table. 
CREATE TABLE product (
    product_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku                 TEXT NOT NULL UNIQUE,    -- Internal SKU for the product
    partner_sku         TEXT NOT NULL UNIQUE,    -- Partner's own SKU with that product
    product_name        TEXT NOT NULL,
    unit                TEXT,                    -- Unit of measure - as mentioned in `POST /Products`
    categories          JSONB,                   -- Categories - as mentioned in `POST /Products`
    source_updated_at   TIMESTAMPTZ,             -- For rejecting stale updates
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Keep track of the latest state of inventory only. All changes will be saved in `inventory_change`.
CREATE TABLE inventory_current_state (
    product_id          UUID REFERENCES product(product_id) ON DELETE CASCADE,
    warehouse_code      TEXT NOT NULL,           -- The warehouse where the inventory is located
    condition_type_code TEXT NOT NULL,           -- Product's condition
    quantity            BIGINT NOT NULL,         -- Its current quantity in the warehouse
    source_updated_at   TIMESTAMPTZ NOT NULL,    -- Timestamp from the upstream event/row
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (product_id, warehouse_code, condition_type_code)
);

-- Source of inventory changes - 3 source types as specified
CREATE TYPE inventory_change_source AS ENUM ('polling', 'webhook', 'excel_upload');

-- Inventory changes - append only
CREATE TABLE inventory_change (
    change_id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id          UUID NOT NULL REFERENCES product(product_id) ON DELETE RESTRICT, -- Append only - we will not want to delete a product that has recorded changes of any kind
    warehouse_code      TEXT NOT NULL,
    condition_type_code TEXT NOT NULL,
    source              inventory_change_source NOT NULL,
    change_reason       TEXT,                   
    old_quantity        BIGINT,
    new_quantity        BIGINT NOT NULL,
    change_qty          BIGINT,                 -- new_quantity - old_quantity
    source_event_id     TEXT NOT NULL,
    source_updated_at   TIMESTAMPTZ NOT NULL,
    received_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Deduplication constraint / same events from any path, system only allows 1 record
    CONSTRAINT uq_inventory_changes_event 
        UNIQUE (product_id, warehouse_code, condition_type_code, source_event_id)
);

-- Some necessary indices for the most frequent conditions when querying change records
CREATE INDEX idx_inventory_changes_product_warehouse ON inventory_change (product_id, warehouse_code);
CREATE INDEX idx_inventory_changes_received_at ON inventory_change (received_at);

-- Keep track of the most current successful polling progress for every job
CREATE TABLE polling_progress (
    job_name             TEXT PRIMARY KEY,       -- e.g. 'inventories', 'audit'
    last_successful_from TIMESTAMPTZ,            -- watermark used as FromDate on next run
    last_run_at          TIMESTAMPTZ,
    last_status          TEXT CHECK (last_status IN ('ok', 'failed')),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;