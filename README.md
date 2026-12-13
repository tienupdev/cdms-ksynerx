# CDMS System

This repository comprises two `FastAPI` applications: the main app in `src`, which is the main **Change Data Management System**, and a `vietful_emulator` for the emulation of **Vietful Inventory Service**.

This CDMS is meant to keeps track of the inventory changes submitted via three means:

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
- `httpx`: Typically `async`/`await` is asynchronously executed on one event loop. `httpx` provides `AsyncClient` as the network IO so that `async`/`await` in outgoing requests can run independently from the loop and without blocking each other.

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

### Implemented features

### Missing features

## Database

The system is tested on a Supabase database. Supabase ships with PostgreSQL in its core:

```bash
DB_HOST=aws-0-ap-northeast-1.pooler.supabase.com
DB_PORT=6543
DB_USER=postgres.emetpowrkcuprwjryktu
```

The database schema is included in `migrations/001_init_up.sql`. The current implementation makes use of three tables: `product` (for product data), `inventory_current_state`, `inventory_change`. The system keeps track of the

`polling_progress` is meant for the unimplemented loop querying feature (**(3)** on the checklist)

## Starting app

```bash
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
