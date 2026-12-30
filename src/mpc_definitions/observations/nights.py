"""Group the tracklets of a track or a linkage into nights."""

from datetime import datetime, timedelta
from typing import Iterable, List

from mpc_definitions._times import to_utc
from mpc_definitions.observations.tracklets import MAX_GAP_DAYS

MAX_NIGHT_SPAN_DAYS = 1.0
"""A tracklet that starts later than this after the start of a night starts a new night."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_NIGHT_SPAN_DAYS)


def split_into_nights(tracklets: Iterable[Iterable[datetime]]) -> List[List[int]]:
    """Say which tracklets are in each night. The README gives the rule.

    Give the times of the detections of each tracklet. The tracklets can be from different
    stations: they are put in the same nights. A time without a time zone is taken as UTC.

    Returns the nights in the order of time. Each night has the positions of its tracklets in the
    input (0 is the first), in the order of their first detections. A tracklet with one detection
    is a singleton, and it is not in any night.
    """
    spans = []
    for i, tracklet in enumerate(tracklets):
        times = [to_utc(time) for time in tracklet]
        if len(times) > 1:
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


def count_nights(tracklets: Iterable[Iterable[datetime]]) -> int:
    """Count the nights that the tracklets cover. The input is as in `split_into_nights`."""
    return len(split_into_nights(tracklets))
