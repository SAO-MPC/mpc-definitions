"""What the Minor Planet Center means by tracklet, track, linkage and night. See the README."""

from mpc_definitions.nights import MAX_NIGHT_SPAN_DAYS, count_nights
from mpc_definitions.tracklets import (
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
    "split_into_tracklets",
]
