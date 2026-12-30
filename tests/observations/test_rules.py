"""Check the promises of the README on random tracks, and check the objects."""

import dataclasses
import random
from datetime import datetime, timedelta, timezone

import pytest

from mpc_definitions import observations
from mpc_definitions.observations import (
    Detection,
    Part,
    split_into_nights,
    split_into_tracklets,
)

START = datetime(2028, 1, 23)


def detections(*days, station="G96"):
    return [Detection(START + timedelta(days=d), station) for d in days]


def part(*days, **kwargs):
    return Part(detections(*days), **kwargs)


def random_track(rng):
    t, track = 0.0, []
    for i in range(rng.randint(1, 60)):
        t += rng.choice([0.0, 0.01, 0.01, 0.1, 0.3, 0.55, 0.6001, 1.0])
        track.append(Detection(START + timedelta(days=t), rng.choice(["G96", "F51"]), id=i))
    return track


@pytest.mark.parametrize("seed", range(300))
def test_promises(seed):
    rng = random.Random(seed)
    given = random_track(rng)
    track = split_into_tracklets(given, "abc01")

    # Each detection is in one part.
    assert sorted(d.id for p in track.parts for d in p.detections) == list(range(len(given)))
    # The bound of 1.2 days is in the README.
    for tracklet in track.tracklets:
        assert len(tracklet.detections) >= 2
        assert tracklet.end - tracklet.start <= timedelta(days=1.2)
    # A singleton is more than 0.6 days from the other detections of its station.
    for singleton in track.singletons:
        (single,) = singleton.detections
        for other in given:
            if other.id != single.id and other.station == single.station:
                assert abs(other.time - single.time) > timedelta(days=0.6)

    # The parts are the tracklets and the singletons, in the order of time.
    assert len(track.parts) == len(track.tracklets) + len(track.singletons)
    assert [p.start for p in track.parts] == sorted(p.start for p in track.parts)
    assert track.id == "abc01"
    assert {p.track_id for p in track.parts} == {"abc01"}

    # Each part is in exactly one night, and the nights are in the order of time.
    nights = split_into_nights(track.parts)
    in_nights = [p for night in nights for p in night.parts]
    assert len(in_nights) == len(track.parts)
    assert all(p in in_nights for p in track.parts)
    for night in nights:
        assert night.parts[-1].start - night.parts[0].start <= timedelta(days=1)
    starts = [night.parts[0].start for night in nights]
    assert starts == sorted(starts)

    # The order of the input does not matter. (Without the id, equal detections are the same.)
    given = [dataclasses.replace(d, id=None) for d in given]
    shuffled = rng.sample(given, len(given))
    assert split_into_tracklets(shuffled) == split_into_tracklets(given)


def test_constants():
    """These values are a definition. Change them only if the MPC changes the definition."""
    assert observations.MAX_GAP_DAYS == 0.6
    assert observations.MAX_TRACKLET_SPAN_DAYS == 0.5
    assert observations.MAX_NIGHT_SPAN_DAYS == 1.0


def test_night_limits():
    """Exactly 0.6 days, and exactly 1 day, do not start a new night."""
    assert len(split_into_nights([part(0, 0.25), part(0.85, 0.9)])) == 1
    assert len(split_into_nights([part(0, 0.25), part(0.86, 0.9)])) == 2
    assert len(split_into_nights([part(0, 0.5), part(1.0, 1.1)])) == 1
    assert len(split_into_nights([part(0, 0.5), part(1.01, 1.1)])) == 2


def test_a_tracklet_from_an_earlier_night_can_cover_the_gap():
    """The gap is measured from the latest detection of all the parts before."""
    nights = split_into_nights([part(0), part(0.5, 1.7), part(1.1), part(1.8)])
    assert [len(night.parts) for night in nights] == [2, 2]


def test_nights_of_parts_in_any_order():
    """A night can have only a singleton."""
    late, single, early = part(2, 2.1), part(1), part(0, 0.1)
    nights = split_into_nights([late, single, early])
    assert [night.parts for night in nights] == [(early,), (single,), (late,)]
    assert [len(night.tracklets) for night in nights] == [1, 0, 1]
    assert [len(night.singletons) for night in nights] == [0, 1, 0]


def test_a_singleton_can_join_two_nights():
    first, single, last = part(0, 0.01), part(0.35), part(0.7, 0.71)
    assert len(split_into_nights([first, last])) == 2
    assert len(split_into_nights([first, single, last])) == 1


def test_linkage():
    """The parts of two tracks can be in one night, and they keep the names of their tracks."""
    a = split_into_tracklets(detections(0, 0.01), "a")
    b = split_into_tracklets(detections(0.1, 0.11, station="F51"), "b")
    (night,) = split_into_nights(a.parts + b.parts)
    assert [p.track_id for p in night.tracklets] == ["a", "b"]


def test_nothing():
    assert split_into_tracklets([]).parts == ()
    assert split_into_nights([]) == []


def test_time_zones():
    """Times are kept in UTC, without a time zone. Without a time zone means UTC."""
    west = timezone(timedelta(hours=-10))
    later = START + timedelta(hours=1)
    aware = Detection(later.replace(tzinfo=timezone.utc).astimezone(west), "T14")
    assert aware.time == later
    assert Part([aware, Detection(START, "T14")]).start == START


def test_no_fltr_is_one_value():
    """None and "" both mean that there is no fltr."""
    pair = [Detection(START, "F65", None), Detection(START + timedelta(hours=1), "F65", "")]
    assert len(split_into_tracklets(pair).tracklets) == 1


def test_a_part_has_the_values_of_its_detections():
    tracklet = Part([Detection(START + timedelta(hours=h), "F65", "g") for h in (1, 0)])
    assert (tracklet.station, tracklet.fltr, tracklet.is_tracklet) == ("F65", "g", True)
    assert (tracklet.start, tracklet.end) == (START, START + timedelta(hours=1))


def test_objects_cannot_be_changed():
    with pytest.raises(dataclasses.FrozenInstanceError):
        Detection(START, "G96").station = "F51"


@pytest.mark.parametrize(
    "make, error",
    [
        (lambda: Detection("2028-01-23", "G96"), TypeError),
        (lambda: Detection(START, ""), ValueError),
        (lambda: Detection(START, None), ValueError),
        (lambda: Part([]), ValueError),
        (lambda: Part([Detection(START, "G96"), Detection(START, "F51")]), ValueError),
        (lambda: Part([Detection(START, "F65", "g"), Detection(START, "F65", "r")]), ValueError),
    ],
)
def test_bad_input(make, error):
    with pytest.raises(error):
        make()
