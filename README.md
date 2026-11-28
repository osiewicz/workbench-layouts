# Workbench layouts

Editable build123d model with OCP CAD Viewer. It retains the original
Remodelaholic long-side saw orientation, six-post frame and partition, no
drawers, and an illustrative zone for the existing, unspecified router lift.
The saw feeds across the 1000 mm depth, not along the 2000 mm length.

## Run locally

Tested with Python 3.13.5 on Linux. From the repository root:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python workbench_viewer.py
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell instead.

Open http://localhost:3939/viewer on that same computer. The launcher loads the
model when the browser connects, including after refresh. Orbit by dragging;
use the tree's visibility controls to hide groups or parts. The lightweight
launcher uses the pinned standalone server's connection API; it is not a
production or multi-user service.

Alternatively use the VS Code OCP CAD Viewer extension, start its viewer,
then run `python workbench_build123d.py`. With the ordinary standalone
`python -m ocp_viewer` server, open its browser first, then run that model
script. Rerun the model after refreshing the ordinary standalone page.

## Model and exports

- Edit the `Params` dataclass in `workbench_build123d.py`; all lengths are mm.
- `python workbench_viewer.py --view frame` shows the base, posts, rails and partition.
- `python workbench_viewer.py --view blank` adds complete undrilled top layers.
- `python workbench_viewer.py --view exploded` separates the top layers for inspection.
- Stop the previous viewer before starting another on the same port.
- Export the undrilled frame/top geometry without needing a viewer:

```sh
mkdir -p exports
python workbench_build123d.py --view blank --export exports/blank.step --no-viewer
```

Use `--view assembled` for the schematic hardware illustration. Generated STEP
files are ignored by Git; the Python source owns the parameters.

## Try a layout without losing the baseline

`main` starts with the original 2000 × 1000 layout. Create one branch per idea:

```sh
git switch -c layout/my-idea
```

Edit `Params` and, for changes to machine positions or orientation, the layout
coordinates in `build_bench()`. Run the viewer again to reload your changes.
Changing dimensions alone does not rotate the saw or redesign the frame.
The `--view` options are inspection modes, not different workshop layouts.

Save the experiment when you like it:

```sh
git add workbench_build123d.py
git commit -m "Try my alternative layout"
```

With your changes committed, `git switch main` returns to the baseline and
`git switch layout/my-idea` restores the experiment. Do not discard uncommitted
edits to switch layouts; commit them or stash them first.

The [metric cut list and assembly guidance](docs/plans.md),
[editable four-sheet drawings](docs/drawings.html) and
[drawing PDF](docs/drawings-A.pdf) are **revision A snapshots**. They do not
regenerate from the CAD model. Update them explicitly when a layout changes.

![Original-layout baseline in OCP CAD Viewer](docs/baseline.png)

Default assumed stock: two 18 mm top layers, 18 mm base/partition,
six 90 × 90 × 721 mm posts, three 45 × 95 × 670 mm transverse rails and
two 45 × 95 × 835 mm centre rails. The 900 mm working height and 125 mm
caster height are examples, not measured requirements. Consult the linked
plans for the metric cut list and assembly hold points.

## Geometry validation, not construction approval

Checked all four modes for valid, positive-volume solids: assembled 68,
frame 13, blank 15, exploded 68. Checked top footprint 2000 × 1000,
member counts and volumes, frame interference, partition notch dimensions,
full blank-top volumes, an asymmetric 2200 mm length/940 mm height parameter
change, and STEP re-import with the same 68 valid solids.

The grey machines, lift plate, saw platform/supports, vise, casters and all
openings are illustrative. Blue strips are clamping-grid layout markers, not
real T-track profiles or released groove coordinates. Dark slot lines are
illustrative saw mitre-slot/relief axes, not validated jig travel. No blade,
guard, fasteners, electrical system or dust collection is modelled.

Do not cut machine openings from this model or treat placeholder supports as
engineered. Actual saw/lift manuals and dimensions, moving envelopes, mounting
and fence hardware, support load paths, joint capacity, residual top strength,
caster capacity/anchorage, levelling, guarding and workshop clearance still
require verification. No safe working load or operating approval is claimed.
The blank mode avoids any suggestion that the example holes are templates.

Only the public Remodelaholic source was used for the adaptation concept;
the paid plan package was not accessed or reproduced:
https://www.remodelaholic.com/table-saw-workbench-building-plans-rockler-t-track-system/
