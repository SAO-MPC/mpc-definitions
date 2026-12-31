"""Divide a track into tracklets and singletons."""

from datetime import datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple

from mpc_definitions.observations.objects import Detection, Part, Track

MAX_GAP_DAYS = 0.6
"""A gap longer than this starts a new tracklet. It also starts a new night. The value comes from
ground-based observing: 14.4 hours is longer than the night at most observatories."""

MAX_TRACKLET_SPAN_DAYS = 0.5
"""A tracklet longer than this is divided, if this is possible without making a singleton."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_TRACKLET_SPAN_DAYS)


def split_into_tracklets(detections: Iterable[Detection], track_id: Any = None) -> Track:
    """Divide the detections of one track into tracklets and singletons.

    The README gives the rules.

    Args:
        detections: All the detections of one track, in any order.
        track_id: Any name for the track. If you will put parts of different tracks together, give
            each track its own name. A `trkSub` is not enough: two submissions can use the same.

    Returns:
        The track. Its parts are in the order of their first detections. If two parts start at the
        same time, they are in the order of their stations, and then of their `fltr`.
    """
    groups: Dict[Tuple[str, str], List[Detection]] = {}
    for detection in detections:
        key = (detection.station, detection.fltr or "")
        groups.setdefault(key, []).append(detection)

    parts: List[List[Detection]] = []
    # Sorted by station and fltr, so that the result does not depend on the order of the input.
    for key in sorted(groups):
        for part in _divide_at_gaps(sorted(groups[key], key=lambda detection: detection.time)):
            parts.extend(_divide_long_part(part))
    parts.sort(key=lambda part: part[0].time)
    return Track(tuple(Part(tuple(part), track_id) for part in parts), track_id)


def _divide_at_gaps(group: List[Detection]) -> List[List[Detection]]:
    """Start a new part after each gap longer than `MAX_GAP_DAYS`."""
    parts = [[group[0]]]
    for before, after in zip(group, group[1:]):
        if after.time - before.time > _MAX_GAP:
            parts.append([])
        parts[-1].append(after)
    return parts


def _divide_long_part(part: List[Detection]) -> List[List[Detection]]:
    """Cut the part in two, again and again, until each piece is short or cannot be cut."""
    done = []
    to_do = [part]
    while to_do:
        piece = to_do.pop()
        cut = _find_cut([detection.time for detection in piece])
        if cut is None:
            done.append(piece)
        else:
            to_do += [piece[cut:], piece[:cut]]
    return done


def _find_cut(times: List[datetime]) -> Optional[int]:
    """Where to cut a part: the position of the first detection after the cut.

    Returns None if the part is short enough, or if no cut is possible.
    """
    start = times[0]
    span = times[-1] - start
    if span <= _MAX_SPAN:
        return None
    # At least 2 detections on each side, and never between two equal times.
    cuts = [i for i in range(2, len(times) - 1) if times[i] > times[i - 1]]
    if not cuts:
        return None

    def gap(i: int) -> timedelta:
        return times[i] - times[i - 1]

    def twice_middle(i: int) -> timedelta:
        """Two times the middle of the gap, from the start of the part (this avoids rounding)."""
        return (times[i] - start) + (times[i - 1] - start)

    # The middle of the gap is from 25% to 75% of the span.
    central = [i for i in cuts if span <= 2 * twice_middle(i) <= 3 * span]
    # The largest gap; then the one nearest to the middle; then the earliest.
    return min(central or cuts, key=lambda i: (-gap(i), abs(twice_middle(i) - span), i))
