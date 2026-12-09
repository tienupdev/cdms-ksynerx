import io
from zipfile import BadZipFile

import openpyxl
from fastapi import HTTPException, UploadFile
from openpyxl.utils.exceptions import InvalidFileException

from src.api._exceptions import BadRequestException
from src.services.record_receiver import receive_record

_REQUIRED_COLUMNS = {
    "sku": "SKU",
    "partner_sku": "Partner SKU",
    "warehouse_code": "Warehouse Code",
    "quantity": "Quantity",
    "updated_at": "Updated At",
    "condition_type_code": "Condition Type Code",
}
_FIELD_BY_TITLE = {title: field for field, title in _REQUIRED_COLUMNS.items()}
_TEXT_FIELDS = ("sku", "partner_sku", "warehouse_code", "updated_at")


async def process_excel(file: UploadFile) -> dict:
    """Process the uploaded Excel file."""

    buffer = await file.read()

    try:
        workbook = openpyxl.load_workbook(io.BytesIO(buffer), read_only=True)
    except (KeyError, BadZipFile, InvalidFileException) as e:
        # An XLSX file is internally a ZIP file - hence the BadZipFile error handling
        raise BadRequestException(f"Invalid XLSX file: {str(e)}") from None

    # Two cases of empty xlsx: no sheets or no rows
    sheet = workbook.active
    if not sheet:
        raise BadRequestException("The Excel file is empty or invalid.")

    first_row = next(sheet.iter_rows(max_row=1, values_only=True), None)
    if first_row is None:
        raise BadRequestException("The Excel file is empty or invalid.")
    header_labels = list(first_row)

    # We are expecting all required data to be fulfilled
    missing = [
        key for key, label in _REQUIRED_COLUMNS.items() if label not in header_labels
    ]
    if missing:
        raise BadRequestException(
            f"Please recheck your Excel file. Columns missing: {missing}",
        )

    records: list[dict] = []

    for i, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        try:
            record = process_row(i, header_labels, row)
            records.append(record)
        except (KeyError, ValueError) as e:
            raise BadRequestException(
                f"Please recheck your Excel file. Error processing row {i}: {str(e)}",
            )

    if records:
        await receive_record(records, source="excel_upload")

    return {"status": "processed", "appended_records": records}


def process_row(
    i: int,
    header_labels: list,
    row: tuple,
):
    values = {
        _FIELD_BY_TITLE[t]: v
        for t, v in zip(header_labels, row)
        if t in _FIELD_BY_TITLE
    }

    # We expect every cell of every row to be filled in
    for field in _TEXT_FIELDS:
        if values.get(field) in (None, ""):
            raise BadRequestException(f"Error at row {i}: '{field}' is blank")

    quantity = values.get("quantity")
    if not isinstance(quantity, (int, float, str)):
        raise BadRequestException(f"Error at row {i}: invalid quantity")
    try:
        quantity = int(quantity)
    except ValueError:
        raise BadRequestException(
            f"Error at row {i}: quantity {quantity} is not a number"
        ) from None

    return {
        "sku": values["sku"],
        "partner_sku": values["partner_sku"],
        "warehouse_code": values["warehouse_code"],
        "quantity": quantity,
        "event_timestamp": values["updated_at"],
    }
