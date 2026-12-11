# CDMS System

This repository comprises two `FastAPI` applications: the main app in `src`, which is the main **Change Data Management System**, and a `vietful_emulator` for the emulation of **Vietful Inventory Service**.

This CDMS keeps track of the inventory changes submitted via three means:

- with an Excel file uploaded via the CDMS's dedicated _REST API_,
- via CDMS's _webhook callbacks_, and
- queried through scheduled intervals.

## Dependencies

`attrs`
`fastapi`
`uvicorn`
`pydantic`
`psycopg[binary]`
`python-dotenv`
`Faker`
`python-multipart`
`openpyxl`

## Database Schema

## Checklist

[*] Emulation of Vietful Inventory Service
[ ] 2
[ ] 3

## Starting app

```bash
# CDMS
uvicorn src.main:app --reload --host 0.0.0.0 --port 8080
# Vietful Emulator
uvicorn vietful_emulator.main:app --reload --host 0.0.0.0 --port 8081
```

## Running tests

All 2 apps must be started first.

```bash
pytest tests/ -v
```
