"""Check the promises of the README on random tracks, and check the input."""

import random
from datetime import datetime, timedelta, timezone

import pytest

from mpc_definitions import observations
from mpc_definitions.observations import count_nights, split_into_nights, split_into_tracklets

START = datetime(2028, 1, 23)


def days(*offsets):
    return [START + timedelta(days=d) for d in offsets]


def random_track(rng):
    t, times, stations = 0.0, [], []
    for _ in range(rng.randint(1, 60)):
        t += rng.choice([0.0, 0.01, 0.01, 0.1, 0.3, 0.55, 0.6001, 1.0])
        times.append(START + timedelta(days=t))
        stations.append(rng.choice(["G96", "F51"]))
    return times, stations


@pytest.mark.parametrize("seed", range(300))
def test_promises(seed):
    rng = random.Random(seed)
    times, stations = random_track(rng)
    tracklets, singletons, parts = split_into_tracklets(times, stations)

    # Each detection is in one tracklet, or is a singleton.
    assert sorted([i for t in tracklets for i in t] + singletons) == list(range(len(times)))
    # One station. The bound of 1.2 days is in the README.
    for tracklet in tracklets:
        assert len(tracklet) >= 2
        assert len({stations[i] for i in tracklet}) == 1
        assert times[tracklet[-1]] - times[tracklet[0]] <= timedelta(days=1.2)
    # A singleton is more than 0.6 days from the other detections of its station.
    for i in singletons:
        for j, time in enumerate(times):
            if j != i and stations[j] == stations[i]:
                assert abs(time - times[i]) > timedelta(days=0.6)

    # The parts are the tracklets and the singletons, in the order of time.
    assert [part for part in parts if len(part) > 1] == tracklets
    assert [part[0] for part in parts if len(part) == 1] == singletons
    assert [times[part[0]] for part in parts] == sorted(times[part[0]] for part in parts)

    # Each part is in exactly one night, and the nights are in the order of time.
    in_time = [[times[i] for i in part] for part in parts]
    nights = split_into_nights(in_time)
    assert sorted(k for night in nights for k in night) == list(range(len(parts)))
    starts = [min(in_time[k][0] for k in night) for night in nights]
    for night, start in zip(nights, starts):
        assert all(in_time[k][0] - start <= timedelta(days=1) for k in night)
    assert starts == sorted(starts)

    # The order of the input does not matter.
    order = list(range(len(times)))
    rng.shuffle(order)
    shuffled = split_into_tracklets([times[i] for i in order], [stations[i] for i in order])

    def as_times(split, times, stations):
        return sorted(
            (stations[t[0]], [times[i] for i in t])
            for t in split.tracklets + [[i] for i in split.singletons]
        )

    assert as_times(shuffled, [times[i] for i in order], [stations[i] for i in order]) == (
        as_times(split_into_tracklets(times, stations), times, stations)
    )


def test_constants():
    """These values are a definition. Change them only if the MPC changes the definition."""
    assert observations.MAX_GAP_DAYS == 0.6
    assert observations.MAX_TRACKLET_SPAN_DAYS == 0.5
    assert observations.MAX_NIGHT_SPAN_DAYS == 1.0


def test_night_limits():
    """Exactly 0.6 days, and exactly 1 day, do not start a new night."""
    assert count_nights([days(0, 0.25), days(0.85, 0.9)]) == 1
    assert count_nights([days(0, 0.25), days(0.86, 0.9)]) == 2
    assert count_nights([days(0, 0.5), days(1.0, 1.1)]) == 1
    assert count_nights([days(0, 0.5), days(1.01, 1.1)]) == 2


def test_nights_give_positions_in_the_input():
    """The input can be in any order. A night can have only a singleton."""
    assert split_into_nights([days(2, 2.1), days(1), days(0, 0.1)]) == [[2], [1], [0]]


def test_a_singleton_can_join_two_nights():
    first, single, last = days(0, 0.01), days(0.35), days(0.7, 0.71)
    assert split_into_nights([first, last]) == [[0], [1]]
    assert split_into_nights([first, single, last]) == [[0, 1, 2]]


def test_nothing():
    assert split_into_tracklets([], []) == ([], [], [])
    assert count_nights([]) == 0


def test_time_zones():
    """Times with and without a time zone can be mixed. Without one means UTC."""
    west = timezone(timedelta(hours=-10))
    times = [START, (START + timedelta(hours=1)).replace(tzinfo=timezone.utc).astimezone(west)]
    assert split_into_tracklets(times, ["T14", "T14"]).tracklets == [[0, 1]]
    assert count_nights([times]) == 1


def test_no_fltr_is_one_value():
    """None and "" both mean that there is no fltr."""
    assert split_into_tracklets(days(0, 0.01), ["F65", "F65"], [None, ""]).tracklets == [[0, 1]]


@pytest.mark.parametrize(
    "args, error",
    [
        ((["2028-01-23"], ["G96"]), TypeError),
        ((days(0, 1), ["G96"]), ValueError),
        ((days(0), ["G96"], []), ValueError),
        ((days(0), [""]), ValueError),
        ((days(0), [None]), ValueError),
    ],
)
def test_bad_input(args, error):
    with pytest.raises(error):
        split_into_tracklets(*args)


def test_nights_need_datetimes():
    with pytest.raises(TypeError):
        count_nights([["2028-01-23", "2028-01-24"]])


def test_a_part_needs_a_detection():
    with pytest.raises(ValueError):
        count_nights([days(0, 0.01), []])
