"""Run the shared cases in cases.json. They include all the examples of the README."""

import json
import os
from datetime import datetime

import pytest

from mpc_definitions.observations import Detection, split_into_nights, split_into_tracklets

with open(os.path.join(os.path.dirname(__file__), "cases.json")) as f:
    CASES = json.load(f)


def read_time(text):
    """Read a time of cases.json, with or without a fraction of a second."""
    form = "%Y-%m-%dT%H:%M:%S.%fZ" if "." in text else "%Y-%m-%dT%H:%M:%SZ"
    return datetime.strptime(text, form)


@pytest.mark.parametrize("case", CASES, ids=[case["name"] for case in CASES])
def test_case(case):
    # The numbers in the file are positions: of the detections, and for the nights, of the parts.
    track = split_into_tracklets(
        Detection(read_time(d["time"]), d["station"], d.get("fltr"), id=i)
        for i, d in enumerate(case["detections"])
    )

    assert [[d.id for d in part.detections] for part in track.tracklets] == case["tracklets"]
    assert [part.detections[0].id for part in track.singletons] == case["singletons"]
    nights = [[track.parts.index(p) for p in n.parts] for n in split_into_nights(track.parts)]
    assert nights == case["nights"]
