"""Run the shared cases in cases.json. They include all the examples of the README."""

import json
import os
from datetime import datetime

import pytest

from mpc_definitions.observations import split_into_nights, split_into_tracklets

with open(os.path.join(os.path.dirname(__file__), "cases.json")) as f:
    CASES = json.load(f)


def read_time(text):
    """Read a time of cases.json, with or without a fraction of a second."""
    form = "%Y-%m-%dT%H:%M:%S.%fZ" if "." in text else "%Y-%m-%dT%H:%M:%SZ"
    return datetime.strptime(text, form)


@pytest.mark.parametrize("case", CASES, ids=[case["name"] for case in CASES])
def test_case(case):
    times = [read_time(d["time"]) for d in case["detections"]]
    stations = [d["station"] for d in case["detections"]]
    fltrs = [d.get("fltr") for d in case["detections"]]

    result = split_into_tracklets(times, stations, fltrs)

    assert result.tracklets == case["tracklets"]
    assert result.singletons == case["singletons"]
    assert split_into_nights([times[i] for i in t] for t in result.tracklets) == case["nights"]
