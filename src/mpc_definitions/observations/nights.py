"""Group the tracklets and singletons of a track or a linkage into nights."""

from datetime import datetime, timedelta
from typing import Iterable, List

from mpc_definitions.observations.objects import Night, Part
from mpc_definitions.observations.tracklets import MAX_GAP_DAYS

MAX_NIGHT_SPAN_DAYS = 1.0
"""A tracklet or singleton later than this after the start of a night starts a new night."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_NIGHT_SPAN_DAYS)


def split_into_nights(parts: Iterable[Part]) -> List[Night]:
    """Group tracklets and singletons into nights. The README gives the rule.

    For a track, give `track.parts`. For a linkage, put the parts of its tracks together. The parts
    can be in any order, and from different stations.

    Returns the nights in the order of time. Each part is in exactly one night.
    """
    nights: List[List[Part]] = []
    night_start = latest = datetime.min
    for part in sorted(parts, key=lambda part: (part.start, part.end)):
        long_gap = part.start - latest > _MAX_GAP
        if not nights or long_gap or part.start - night_start > _MAX_SPAN:
            nights.append([])
            night_start = part.start
        nights[-1].append(part)
        latest = max(latest, part.end)
    return [Night(tuple(night)) for night in nights]
