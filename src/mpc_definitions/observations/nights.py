"""Count the nights that a track or a linkage covers."""

from datetime import datetime, timedelta
from typing import Iterable

from mpc_definitions._times import to_utc
from mpc_definitions.observations.tracklets import MAX_GAP_DAYS

MAX_NIGHT_SPAN_DAYS = 1.0
"""A detection later than this after the first detection of a night starts a new night."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_NIGHT_SPAN_DAYS)


def count_nights(tracklets: Iterable[Iterable[datetime]]) -> int:
    """Count the nights that the tracklets cover. The README gives the rule.

    Give the times of the detections of each tracklet. The tracklets can be from different
    stations: they are counted together. A tracklet with one detection is a singleton, and it is
    not counted. A time without a time zone is taken as UTC.
    """
    times = []
    for tracklet in tracklets:
        in_utc = [to_utc(time) for time in tracklet]
        if len(in_utc) > 1:
            times += in_utc
    times.sort()
    if not times:
        return 0
    nights = 1
    night_start = before = times[0]
    for time in times[1:]:
        if time - before > _MAX_GAP or time - night_start > _MAX_SPAN:
            nights += 1
            night_start = time
        before = time
    return nights
