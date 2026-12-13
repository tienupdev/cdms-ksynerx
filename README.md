# CDMS System

This repository comprises two `FastAPI` applications: the main app in `src`, which is the main **Change Data Management System**, and a `vietful_emulator` for the emulation of **Vietful Inventory Service**.

This CDMS is meant to keeps track of the inventory changes submitted via three means:

- with an Excel file uploaded via the CDMS's dedicated _REST API_,
- via CDMS's _webhook callbacks_, and
- queried through scheduled intervals.

## Dependencies

- `fastapi`: A modern web framework, a faster and simpler alternative to `Django`.
- `uvicorn`
- `pydantic`
- `psycopg[binary]`
- `python-dotenv`
- `Faker`
- `python-multipart`
- `openpyxl`
- `httpx`

## Checklist

- [x] Emulation of Vietful Inventory Service
- [x] CDMS: Process change data from Excel **(1)**
- [x] CDMS: Process change data via webhook callbacks **(2)**
- [ ] CDMS: Process change data from a pre-scheduled querying loop **(3)**
- [x] Test cases for **(1)**
- [ ] Test cases for **(2)**
- [ ] Test cases for **(3)**
- [ ] Containerized deployment

## Database

### Tested configuration

The system is tested on a Supabase database. Supabase ships with PostgreSQL in its core:

```bash
DB_HOST=aws-0-ap-northeast-1.pooler.supabase.com
DB_PORT=6543
DB_USER=postgres.emetpowrkcuprwjryktu
```

### Database schema

## Starting app

```bash
# CDMS
uvicorn src.main:app --reload --host 0.0.0.0 --port 8080
# Vietful Emulator
uvicorn vietful_emulator.main:app --reload --host 0.0.0.0 --port 8081
```

### Tests

All 2 apps must be started first.

```bash
pytest tests/ -v
```
