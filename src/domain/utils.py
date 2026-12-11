from datetime import datetime, timezone

from ._exceptions import InvalidDateException


def to_utc(value) -> datetime:
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.strip())
        except ValueError:
            raise InvalidDateException(f"Invalid date: {str(value)}") from None
    if not isinstance(value, datetime):
        raise InvalidDateException(f"Invalid date: {str(value)}")
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def get_now_datetime() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)
