"""The objects of this topic: detection, part (a tracklet or a singleton), track and night.

They only hold data, and cannot be changed after they are made. The README has the definitions.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Tuple

from mpc_definitions._times import to_utc


@dataclass(frozen=True)
class Detection:
    """One measured position of an object, at one time, from one station."""

    time: datetime
    """Give it with any time zone; without one, it is taken as UTC. It is kept in UTC, without a
    time zone."""

    station: str
    """The MPC code of the observatory. For radar, use both codes together (see the README)."""

    fltr: Optional[str] = None
    """The ADES field `fltr`. None and "" both mean that there is no `fltr`."""

    id: Any = None
    """Anything that helps you to find the detection again, for example its `obsID`. The code does
    not use it."""

    def __post_init__(self) -> None:
        if not self.station:
            raise ValueError("a detection must have a station")
        object.__setattr__(self, "time", to_utc(self.time))
        object.__setattr__(self, "fltr", self.fltr or None)


@dataclass(frozen=True)
class Part:
    """A tracklet, or a singleton: one part of a track.

    `split_into_tracklets` makes these. Make one yourself only for a tracklet that exists already.
    """

    detections: Tuple[Detection, ...]
    """One or more, all from the same station and with the same `fltr`. Kept in the order of
    time."""

    track_id: Any = None
    """The `id` of the track that this part belongs to."""

    def __post_init__(self) -> None:
        detections = tuple(sorted(self.detections, key=lambda detection: detection.time))
        if not detections:
            raise ValueError("a tracklet or a singleton must have at least one detection")
        if len({(detection.station, detection.fltr) for detection in detections}) > 1:
            raise ValueError("the detections must all have the same station and the same fltr")
        object.__setattr__(self, "detections", detections)

    @property
    def is_tracklet(self) -> bool:
        """True for a tracklet (two or more detections), False for a singleton."""
        return len(self.detections) > 1

    @property
    def station(self) -> str:
        """The station of all the detections."""
        return self.detections[0].station

    @property
    def fltr(self) -> Optional[str]:
        """The `fltr` of all the detections."""
        return self.detections[0].fltr

    @property
    def start(self) -> datetime:
        """The time of the first detection."""
        return self.detections[0].time

    @property
    def end(self) -> datetime:
        """The time of the last detection."""
        return self.detections[-1].time


@dataclass(frozen=True)
class _Parts:
    """What a track and a night have in common: they hold tracklets and singletons."""

    parts: Tuple[Part, ...]
    """The tracklets and the singletons together, in the order of their first detections."""

    @property
    def tracklets(self) -> Tuple[Part, ...]:
        """Only the tracklets, in the same order."""
        return tuple(part for part in self.parts if part.is_tracklet)

    @property
    def singletons(self) -> Tuple[Part, ...]:
        """Only the singletons, in the same order."""
        return tuple(part for part in self.parts if not part.is_tracklet)


@dataclass(frozen=True)
class Track(_Parts):
    """All the detections that a submitter reports as one object, divided into parts."""

    id: Any = None
    """The name of the track. Each part has it too, as `track_id`."""


@dataclass(frozen=True)
class Night(_Parts):
    """Tracklets and singletons that are close in time.

    In a linkage, they can be from more than one track.
    """
