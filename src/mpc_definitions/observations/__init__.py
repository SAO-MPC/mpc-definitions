"""Groups of observations: tracklet, track, linkage and night. See the README in this folder."""

from mpc_definitions.observations.nights import MAX_NIGHT_SPAN_DAYS, split_into_nights
from mpc_definitions.observations.objects import Detection, Night, Part, Track
from mpc_definitions.observations.tracklets import (
    MAX_GAP_DAYS,
    MAX_TRACKLET_SPAN_DAYS,
    split_into_tracklets,
)

__all__ = [
    "MAX_GAP_DAYS",
    "MAX_NIGHT_SPAN_DAYS",
    "MAX_TRACKLET_SPAN_DAYS",
    "Detection",
    "Night",
    "Part",
    "Track",
    "split_into_nights",
    "split_into_tracklets",
]
