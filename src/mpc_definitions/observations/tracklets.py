"""Divide a track into tracklets and singletons."""

from datetime import datetime, timedelta
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from mpc_definitions._times import to_utc

MAX_GAP_DAYS = 0.6
"""A gap longer than this starts a new tracklet. It also starts a new night. The value comes from
ground-based observing: 14.4 hours is longer than the night at most observatories."""

MAX_TRACKLET_SPAN_DAYS = 0.5
"""A tracklet longer than this is divided, if this is possible without making a singleton."""

_MAX_GAP = timedelta(days=MAX_GAP_DAYS)
_MAX_SPAN = timedelta(days=MAX_TRACKLET_SPAN_DAYS)

# A detection inside this module: its time, and its position in the input.
_Timed = Tuple[datetime, int]


class SplitTrack(NamedTuple):
    """A track, divided into tracklets and singletons.

    The numbers are positions in the input: 0 is the first detection.
    """

    tracklets: List[List[int]]
    """The detections of each tracklet, in the order of time. The tracklets are in the order of
    their first detection. If two start at the same time, they are in the order of their
    stations, and then of their `fltr`."""

    singletons: List[int]
    """The detections that are not in any tracklet, in the same order."""

    parts: List[List[int]]
    """The tracklets and the singletons together, in the same order. A singleton is a list with
    one detection. Use this to give each part a number."""


def split_into_tracklets(
    times: Sequence[datetime],
    stations: Sequence[str],
    fltrs: Optional[Sequence[Optional[str]]] = None,
) -> SplitTrack:
    """Divide the detections of one track into tracklets and singletons.

    The README gives the rules. The three inputs have one value for each detection, in the same
    order. The detections do not have to be in the order of time.

    Args:
        times: The time of each detection. A time without a time zone is taken as UTC.
        stations: The station of each detection: its MPC code, or any other text that names one
            observing place (see "Station" in the README).
        fltrs: The ADES field `fltr` of each detection. Use None or "" for a detection that has
            no `fltr`. Leave this argument out if no detection has one.

    Raises:
        TypeError: a time is not a datetime.
        ValueError: the inputs do not have the same length, or a station is empty.
    """
    if fltrs is None:
        fltrs = [None] * len(times)
    if not len(times) == len(stations) == len(fltrs):
        raise ValueError(
            "times, stations and fltrs must have the same length, "
            f"not {len(times)}, {len(stations)} and {len(fltrs)}"
        )
    groups: Dict[Tuple[str, str], List[_Timed]] = {}
    for i, (time, station, fltr) in enumerate(zip(times, stations, fltrs)):
        if not station:
            raise ValueError(f"detection {i} has no station")
        groups.setdefault((station, fltr or ""), []).append((to_utc(time), i))

    parts: List[List[_Timed]] = []
    # Sorted by station and fltr, so that the result does not depend on the order of the input.
    for _, group in sorted(groups.items()):
        for part in _divide_at_gaps(sorted(group)):
            parts.extend(_divide_long_part(part))
    parts.sort(key=lambda part: part[0][0])
    positions = [[i for _, i in part] for part in parts]
    return SplitTrack(
        tracklets=[part for part in positions if len(part) > 1],
        singletons=[part[0] for part in positions if len(part) == 1],
        parts=positions,
    )


def _divide_at_gaps(group: List[_Timed]) -> List[List[_Timed]]:
    """Start a new part after each gap longer than `MAX_GAP_DAYS`."""
    parts = [[group[0]]]
    for before, after in zip(group, group[1:]):
        if after[0] - before[0] > _MAX_GAP:
            parts.append([])
        parts[-1].append(after)
    return parts


def _divide_long_part(part: List[_Timed]) -> List[List[_Timed]]:
    """Cut the part in two, again and again, until each piece is short or cannot be cut."""
    done = []
    to_do = [part]
    while to_do:
        piece = to_do.pop()
        cut = _find_cut([time for time, _ in piece])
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
