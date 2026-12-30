"""Group the tracklets and singletons of a track or a linkage into nights."""

from datetime import datetime, timedelta
from typing import Iterable, List

from mpc_definitions._times import to_utc
from mpc_definitions.observations.tracklets import MAX_GAP_DAYS

MAX_NIGHT_SPAN_DAYS = 1.0
"""A tracklet or singleton later than this after the start of a night starts a new night."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_NIGHT_SPAN_DAYS)


def split_into_nights(parts: Iterable[Iterable[datetime]]) -> List[List[int]]:
    """Say which tracklets and singletons are in each night. The README gives the rule.

    A part is a tracklet or a singleton. Give the times of the detections of each part. The parts
    can be from different stations: they are put in the same nights. A time without a time zone is
    taken as UTC.

    Returns the nights in the order of time. Each night has the positions of its parts in the input
    (0 is the first), in the order of their first detections. Each part is in exactly one night.
    """
    spans = []
    for i, part in enumerate(parts):
        times = [to_utc(time) for time in part]
        if not times:
            raise ValueError("Each part must have at least one detection.")
        spans.append((min(times), max(times), i))

    nights: List[List[int]] = []
    night_start = latest = datetime.min
    for start, end, i in sorted(spans):
        if not nights or start - latest > _MAX_GAP or start - night_start > _MAX_SPAN:
            nights.append([])
            night_start = start
        nights[-1].append(i)
        latest = max(latest, end)
    return nights


def count_nights(parts: Iterable[Iterable[datetime]]) -> int:
    """Count the nights that the parts cover. The input is as in `split_into_nights`."""
    return len(split_into_nights(parts))
