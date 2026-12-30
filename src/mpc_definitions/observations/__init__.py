"""Groups of observations: tracklet, track, linkage and night. See the README in this folder."""

from mpc_definitions.observations.nights import (
    MAX_NIGHT_SPAN_DAYS,
    count_nights,
    split_into_nights,
)
from mpc_definitions.observations.tracklets import (
    MAX_GAP_DAYS,
    MAX_TRACKLET_SPAN_DAYS,
    SplitTrack,
    split_into_tracklets,
)

__all__ = [
    "MAX_GAP_DAYS",
    "MAX_NIGHT_SPAN_DAYS",
    "MAX_TRACKLET_SPAN_DAYS",
    "SplitTrack",
    "count_nights",
    "split_into_nights",
    "split_into_tracklets",
]
