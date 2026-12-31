# Groups of observations

What the MPC means by *tracklet*, *singleton*, *track*, *linkage* and *night*, and the code that
applies these definitions.

| Module | What it has |
|---|---|
| `objects` | `Detection`, `Part`, `Track`, `Night` |
| `tracklets` | `split_into_tracklets`, `MAX_GAP_DAYS`, `MAX_TRACKLET_SPAN_DAYS` |
| `nights` | `split_into_nights`, `MAX_NIGHT_SPAN_DAYS` |

You can import all of these names from `mpc_definitions.observations`.

## Background

The words *tracklet* and *night* come from ground-based observing patterns, where one telescope
observes an object a few times in one night, and perhaps again on another night. They do not fit so
well when an object is observed almost without a break, by telescopes in space or by many stations
around the world.

The MPC has also changed how it assigns a `trkID` over time, and so, in practice, what it treats as
one tracklet. Older data in the MPC's archive may not follow the definitions below.

This package gives one working definition of each term. The MPC intends to use the same definitions
in its internal processing pipeline and in its public code, such as `association-validation`. Other
choices are possible: some of the values, such as `MAX_GAP_DAYS = 0.6`, are partly arbitrary, and
follow what the MPC has used in the past.

**We welcome feedback and suggestions.** Please open an
[issue](https://github.com/SAO-MPC/mpc-definitions/issues).

## Definitions

**Detection.** One measured position of an object, at one time, from one station.

**Station.** One observatory. The MPC assigns a 3-character code to each observatory, in the range
000 to Z99, also known as its "MPC code" or "IAU code". The code is a unique identifier. A radar
detection has two codes, one for the transmitter and one for the receiver. Here, the two together
count as one station, for example `253/257`.

**Tracklet.** Two or more detections, from one station over a short time, that are reported as one
object. A tracklet normally lasts no more than 0.5 days. Detections made at the same time in
different filters (different values of the ADES field `fltr`) belong to separate tracklets.

**Singleton.** One detection that is not part of any tracklet.

**Track.** All the detections that a submitter reports as one object, with one `trkSub` in one
submission. If they give a designation (`permID`, `provID` or `artSat`), it is used in place of the
`trkSub`. A track can cover many nights and many stations. It is divided into tracklets and
singletons.

**Linkage.** A proposal, by anyone, that some tracklets or singletons are the same object. They can
be new, or already at the MPC (for example in the Isolated Tracklet File, ITF), or both. A track is
the submitter's own linkage. A linkage can use only a part of a track.

**Night.** A group of tracklets and singletons that are close in time, from any stations. Nights say
when the detections of a track or a linkage were made. A night is not another word for a tracklet:
one night can have many tracklets, or only singletons. But each tracklet and each singleton is in
exactly one night.

## Principles

1. **One `trkSub` in one submission means one object.** This is what the field is for. The same
   `trkSub` in two submissions gives two tracks. A linkage can join them later.
2. **Where at all possible, a tracklet is accepted, replaced or deleted as a whole.** The MPC tries
   not to use only a part of it.
3. **A track can be accepted in part.** Some of its tracklets can be accepted, and others rejected.
4. **The rules are the same for all stations,** on the ground and in space.

The reason for 2 and 3 is trust. Submitters are usually right that the detections of a tracklet are
one object, because the time between them is short. Links from one night to the next are more often
wrong. Some modern surveys make very good links over many nights, but how much the MPC trusts a
station is a policy. It is not part of these definitions.

## The constants

| Name | Value | Meaning |
|---|---|---|
| `MAX_GAP_DAYS` | 0.6 | A longer gap starts a new tracklet. It also starts a new night |
| `MAX_TRACKLET_SPAN_DAYS` | 0.5 | We divide a tracklet that is longer than this, if we can |
| `MAX_NIGHT_SPAN_DAYS` | 1.0 | A tracklet or singleton later than this after the start of a night starts a new night |

"Longer" and "later" mean strictly more than the value.

**Where the 0.6 days comes from.** This value comes from ground-based observing. 0.6 days is 14.4
hours, which is longer than the night at most observatories. So if one station has two detections
that are more than 0.6 days apart, they are almost always from different nights. A space telescope
has no day and night, and it can observe an object for many days without a long gap. The gap rule
alone does not divide such a track. This is why we also need the two limits on the span.

**The exact values are partly arbitrary.** For example, 0.6 days is the value that the MPC has used
in the past, but a slightly different value would also be reasonable. What matters most is that all
the code uses the same one.

## How a track is divided into tracklets

1. **Separate** the detections by station, and by `fltr`. No value of `fltr` counts as one value.
2. **Sort** each group by time.
3. **Divide at the gaps.** A gap of more than 0.6 days starts a new group. This value comes from
   ground-based observing (see [The constants](#the-constants)), but we use it for all stations.
4. **Divide the long groups.** If a group is longer than 0.5 days, cut it in two:
   - Keep at least 2 detections on each side of the cut.
   - Never cut between two detections that have the same time.
   - Cut at the largest gap that has its middle in the central half of the group (from 25% to 75%
     of its length in time). If there is no possible cut there, use the largest gap where a cut is
     possible.
   - If two gaps are equally large, use the one nearer to the middle. If they are also equally near,
     use the earlier one.
5. **Repeat** step 4 for each new group, until it is 0.5 days or shorter, or no cut is possible.

A group with one detection is a singleton. Each other group is a tracklet.

**What this gives:**

- Each detection is in exactly one tracklet, or is a singleton.
- The same detections always give the same result. Their order in the input does not matter.
- Step 4 never makes a singleton. Singletons come only from steps 1 and 3.
- 0.5 days is a target, not a strict limit. For example, 3 detections over 0.8 days, with no long
  gap, stay together. No tracklet is ever longer than 1.2 days.

**Be careful with new versions of the same data.** If a track is submitted again with more or fewer
detections, the cuts of step 4 can move.

## How tracklets and singletons are grouped into nights

1. Take all the tracklets and singletons, from all stations together.
2. Put them in the order of their first detections. The first one starts the first night.
3. A tracklet or singleton starts a new night if its first detection is:
   - more than 0.6 days after the latest detection of all the tracklets and singletons before it, or
   - more than 1 day after the start of the current night.
4. If not, it is in the current night.

A tracklet is never divided between two nights. The last tracklet of a night can end more than 1 day
after the start of the night.

**More detections can give fewer nights.** For example, two tracklets that are 17 hours apart are in
two nights. If another station has a singleton between them, there is no gap of more than 0.6 days,
and all three are in one night.

**A night says only when the detections were made.** It does not say if they are enough for some
purpose. A package that needs, for example, 3 nights that each have a tracklet can use
`split_into_nights` and count only those nights.

Midnight has no special meaning. The second condition is for objects that are observed without a
long gap for several days, by a space telescope or by many stations around the world.

## Examples

Here, "3 detections" on the ground means 3 detections in less than one hour.

| Track | Tracklets | Singletons | Nights |
|---|---|---|---|
| One station, one night, 3 detections | 1 | 0 | 1 |
| One station, four nights in a row, 3 + 1 + 3 + 3 detections | 3 | 1 | 4 |
| One station, four nights in a row, 1 detection each | 0 | 4 | 4 |
| Two stations, the same night, 2 detections each | 2 | 0 | 1 |
| Discovery by one station, then another station on the next night, 3 detections each | 2 | 0 | 2 |
| A space telescope for 3 days: 3 detections every 0.2 days | 8 | 0 | 3 |
| Three stations around the world for 3 days: 2 detections every 8 hours | 10 | 0 | 3 |
| One station, 4 exposures, each in 3 filters at the same time (`fltr`) | 3 | 0 | 1 |
| One station, 1 exposure in 3 filters at the same time (`fltr`) | 0 | 3 | 1 |
| One station, 2 detections, 0.55 days apart | 1 | 0 | 1 |
| One station, 2 detections, 0.7 days apart | 0 | 2 | 2 |

A telescope that uses one filter after another (for example g, then r, then i) reports them in the
ADES field `band`, not in `fltr`. These detections can be in the same tracklet.

## How to use it

```python
from datetime import datetime

from mpc_definitions.observations import Detection, split_into_nights, split_into_tracklets

detections = [
    Detection(datetime(2028, 1, 23, 7, 0), "G96", id="a"),  # UTC
    Detection(datetime(2028, 1, 23, 7, 20), "G96", id="b"),
    Detection(datetime(2028, 1, 23, 9, 0), "F51", id="c"),
    Detection(datetime(2028, 1, 23, 9, 20), "F51", id="d"),
    Detection(datetime(2028, 1, 24, 7, 0), "G96", id="e"),
]

track = split_into_tracklets(detections, track_id="abc01")
print(len(track.tracklets), len(track.singletons))  # 2 1

for number, night in enumerate(split_into_nights(track.parts), start=1):
    for part in night.parts:
        print(number, part.station, part.is_tracklet, [d.id for d in part.detections])
# 1 G96 True ['a', 'b']
# 1 F51 True ['c', 'd']
# 2 G96 False ['e']
```

There are four objects. They only hold data, and you cannot change them after you make them. `Part`
is only a name in the code, for "a tracklet or a singleton". It is not an MPC term.

| Object | What it has |
|---|---|
| `Detection` | `time`, `station`, `fltr`, `id` |
| `Part`: a tracklet or a singleton | `detections`, `track_id`, `is_tracklet`, `station`, `fltr`, `start`, `end` |
| `Track` | `id`, `parts`, `tracklets`, `singletons` |
| `Night` | `parts`, `tracklets`, `singletons` |

- **`Detection.id`** can be anything that helps you to find the detection again, for example its
  `obsID`, or your own object. You can leave it out.
- **`track_id`** can be any name for the track. Each tracklet and singleton keeps it, so you
  can still see which track it comes from. Give each track its own name. A `trkSub` is not enough, because two submissions
  can use the same one.
- **`parts`** has the tracklets and the singletons together, in the order of time.
- **Times** are kept in UTC, without a time zone. A time without a time zone is taken as UTC.

**For a linkage,** divide each track separately, and then put their `parts` together:
`split_into_nights(track_a.parts + track_b.parts)`.

**To count nights,** first decide which nights you need. `len(nights)` is all of them.
`sum(1 for night in nights if night.tracklets)` is only the nights that have a tracklet.

**For a tracklet that exists already,** make a `Part` yourself: `Part(detections, track_id)`. Its
detections must have the same station and the same `fltr`.

### Use with ADES data

The code does not read files. If your data is in the
[ADES](https://github.com/IAU-ADES/ADES-Master) format, use these fields to make each `Detection`:

| `Detection` | ADES field | Notes |
|---|---|---|
| `time` | `obsTime` | Convert it to a Python `datetime` |
| `station` | `stn` | For radar, use `trx` and `rcv` together, for example `253/257`. The code does not check that the station exists |
| `fltr` | `fltr` | Leave it out if there is no `fltr`. Do not use `band` |

**Give the detections of one track at a time.** First group the records of the submission by their
designation, or by `trkSub` if they have no designation. Then call `split_into_tracklets` for each
group. Do not group the records of different submissions together: the same `trkSub` in two
submissions gives two tracks.

The code does not use any other field, such as the position or the magnitude. It does not look for
duplicates.

> **TODO:** add a reader for ADES files (XML and PSV), and a small command that shows the tracklets,
> singletons and nights of each track in a file. It will use the `iau-ades` package, and it will be
> optional. We will add it when `iau-ades` has a release that can read ADES in memory
> ([ADES-Master issue 103](https://github.com/IAU-ADES/ADES-Master/issues/103)).

### Other languages

For code in other languages,
[`cases.json`](https://github.com/SAO-MPC/mpc-definitions/blob/main/tests/observations/cases.json)
has test cases with the correct answers. It includes all the examples above. The
answers use positions, and 0 is the first: positions of detections for `tracklets` and `singletons`,
and positions in the list of all tracklets and singletons, in the order of time, for `nights`.

## What is not here

- **Is a track worth an orbit fit, or worth keeping in the ITF?** This includes which nights are good
  enough to count, and how much a singleton is worth. See `association-validation`.
- **Do the detections really belong to one object?** This code looks only at times, stations and
  filters.
- **How are tracklets named?** The format of a `trkID` belongs to the MPC's own systems.
- **Which stations does the MPC trust to link detections over many nights?** This is a policy.
- **Is a detection a duplicate of another one?** See
  [Near-Duplicate Filtering](https://docs.minorplanetcenter.net/mpc-ops-docs/observations/near-duplicates/).
