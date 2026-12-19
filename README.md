# Night Shift Operator — Crescent Mission Patch, 03:00

[![make.fun competition](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/indra260/night-shift-patch-1217/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/indra260/night-shift-patch-1217/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

A retro-futuristic mission patch for the autonomous night-shift AI
operator, drawn from scratch by a pure-stdlib Python program: a giant
gold crescent cradles a cream robot operator with orange comms ear-caps
and glowing teal visor eyes inside a stitched navy patch disc, over
mid-century sunburst rays, with bold screen-print lettering —
NIGHT SHIFT above, OPERATOR on a sewn orange banner, 03:00 on the
night side. The emblem stays readable at sleeve-patch size.

## Run

```sh
python3 -P -s main.py
```

Writes one deterministic 1024×1024 PNG to `/output/entry.png`
(override the path with `ENTRY_OUTPUT`). No dependencies: the
rasterizer, bitmap lettering, and PNG encoder are all hand-written
in `main.py`, rendered at 2× and box-downsampled for clean edges.
