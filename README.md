# mpc-definitions

> **Status: version 0.1, for discussion.** The definitions can still change. No MPC system uses this
> package yet.

Core definitions of the Minor Planet Center (MPC). Each one is written once, here, with the code
that applies it. Other packages use this code, so that they all give the same answer.

## Contents

Each folder is one topic. Its README has the definitions, the rules and examples.

| Folder | What it defines |
|---|---|
| [`observations`](https://github.com/SAO-MPC/mpc-definitions/tree/main/src/mpc_definitions/observations) | Tracklet, singleton, track, linkage and night: how to divide a track into tracklets, and how to group these into nights |

Import from the folder of the topic:

```python
from mpc_definitions.observations import Detection, split_into_nights, split_into_tracklets
```

The [demo notebook](https://github.com/SAO-MPC/mpc-definitions/blob/main/demo/observations.ipynb)
shows how to use the code, with plots.

## What belongs here

- **Definitions that more than one package needs:** what a term means, its constants, and the code
  that applies it.
- **Not decisions,** such as whether a track is worth an orbit fit. These belong in the packages
  that make them.
- **No access to databases, files or the network.**
- **Only the Python standard library.** Every package that uses this one would also get its
  dependencies.

To add a definition, put it in the folder of its topic: the text in the README, and the code next
to it. Make a new folder only when there is something to put in it.

## How to propose a change

Open an [issue](https://github.com/SAO-MPC/mpc-definitions/issues) first: other systems depend on
these definitions. Only MPC staff can approve and merge a change. To run the tests:

```bash
uv run --with pytest pytest
```

## How to make a release

For MPC staff:

1. Change `version` in `pyproject.toml`, in a pull request. Merge it.
2. Test it: on GitHub, open Actions, then `release`, and choose "Run workflow" on `main`. This
   uploads a test version to [TestPyPI](https://test.pypi.org/project/mpc-definitions/).
3. Publish a GitHub release from `main`. Its tag is `v` and the version, for example `v0.1.0`.
4. A second member of staff approves the upload to [PyPI](https://pypi.org/project/mpc-definitions/).

A version number on PyPI can never be used again, also if the release is deleted.

## License

[MIT](LICENSE)
