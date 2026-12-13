# CDMS System

This repository comprises two `FastAPI` applications: the main app in `src`, which is the main **Change Data Management System**, and a `vietful_emulator` for the emulation of **Vietful Inventory Service**.

This CDMS is meant to keep track of the inventory changes submitted via three means:

- with an Excel file uploaded via the CDMS's dedicated _REST API_,
- via CDMS's _webhook callbacks_, and
- queried through scheduled intervals.

## Dependencies

- `fastapi`: A modern web framework, a faster and simpler alternative to `Django`.
- `uvicorn`: Runs `FastAPI` apps and serves them via HTTP/HTTPS protocols with different port settings.
- `psycopg[binary]` (Psycopg): The adapter for PostgreSQL database.
- `python-dotenv`: Fetch variables from `.env` for use throughout the app.
- `Faker`: Required in the specs document - a fake data generator.
- `python-multipart`: Add multipart support (which allows file uploading) to the request body.
- `openpyxl`: Excel processing and creating library. It can process a multi-sheet Excel workbook and create one programmatically (which is helpful when performing spike tests).
- `httpx`: Typically `async`/`await` is asynchronously executed on the event loop. `httpx` provides `AsyncClient` as the network IO so that `async`/`await` in outgoing requests can run on the same event loop without stalling it.

## Checklist

- [x] Emulation of Vietful Inventory Service
- [x] CDMS: Process change data from Excel **(1)**
- [x] CDMS: Process change data via webhook callbacks **(2)**
- [ ] CDMS: Process change data from a pre-scheduled querying loop **(3)**
- [x] Test cases for **(1)**
- [x] Test cases for **(2)**
- [ ] Test cases for **(3)**
- [ ] OAuth & Rate limiting
- [x] Containerized deployment (Docker)

### Missing features

Under the condition of prohibited AI usage, the submission has several features that were left out:

- The scheduler is missing (**3** in the checklist).
- Only `INV_CHANGED` is processed in the webhooks.
- Authentication features such as OAuth and `x-vf-hmacsha256` verification is not implemented.
- The emulator serves only `GET /Products/inventories`, with no auth or audit endpoint. It takes PartnerSKU, while the API doc says PartnerSKUs.
- Some tests are still not covered (e.g. failure handling)..

## Database

The database schema is included in `migrations/001_init_up.sql`. The current implementation makes use of three tables: `product` (for product data), `inventory_current_state`, `inventory_change`.

`polling_progress` is meant for the unimplemented loop querying feature (**(3)** on the checklist).

The specs explicitly required PostgreSQL for the database. Docker uses local PostgreSQL 16; however, the system is also tested on a remote Supabase database. Supabase ships with PostgreSQL in its core:

```bash
DB_HOST=aws-0-ap-northeast-1.pooler.supabase.com
DB_PORT=6543
DB_USER=postgres.emetpowrkcuprwjryktu
```

## Starting app

### Quick start

```bash
docker compose up --build
```

Or just run the apps locally:

```bash
# Add env variables into `.env` first, based on `.env.example`
docker compose up -d db             # Run migrations
pip install -r requirements.txt     # Check which venv is currently active
# CDMS
uvicorn src.main:app --reload --host 0.0.0.0 --port 8080
# Vietful Emulator
uvicorn vietful_emulator.main:app --reload --host 0.0.0.0 --port 8081
```

## Tests

All 2 apps must be started first.

```bash
pytest tests/ -v
```

## Lessons learned

- This is my first CDMS (Change Database Management System) project. I have learned about the concept and expected workflow of such system, which not only resolves the problem of update history but also ensures de-duplication (avoid creation of the same rows caused by replay attacks and retrying failed attempts).
- The working workflow with `FastAPI`, further Python project’s management and conventions.
- Working with `ON CONFLICT` upon database schema designing in PostgreSQL:
  - `ON CONFLICT` in INSERT: if a record with given keys has existed, the later calls executes this block.
