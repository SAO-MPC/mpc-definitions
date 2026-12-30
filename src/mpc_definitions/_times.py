"""Put all times in one form, so that they can be compared."""

from datetime import datetime, timezone


def to_utc(time: datetime) -> datetime:
    """Return the time in UTC, without a time zone. A time without a time zone is taken as UTC."""
    if not isinstance(time, datetime):
        raise TypeError(f"a time must be a datetime, not {type(time).__name__}: {time!r}")
    if time.utcoffset() is None:
        return time.replace(tzinfo=None)
    return time.astimezone(timezone.utc).replace(tzinfo=None)
