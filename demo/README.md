# Demo

[`observations.ipynb`](observations.ipynb) shows how to use `mpc_definitions.observations`: how to
divide a track into tracklets and singletons, and how to group these into nights. All its detections are made
up.

You can read the notebook on GitHub, with its results. To run it yourself, clone this repository.
Then, in its top folder:

```bash
python -m venv .venv
source .venv/bin/activate
pip install notebook
jupyter notebook demo/observations.ipynb
```

The first code cell installs this package and matplotlib. Only the demo needs matplotlib, not the
package.

If you change the notebook, run it again from top to bottom before you save it:

```bash
jupyter nbconvert --to notebook --execute --inplace demo/observations.ipynb
```
