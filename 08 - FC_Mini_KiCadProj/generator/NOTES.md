# FC Mini rev A - state of the layout work

- Router treats every supply/ground pad as an own object that looks for the place of its via (this removed about 2/3 of the conflicts), slow nets may use In2 where it is ground.
- `local.py` moves one part near a conflict, re-routes only what changed, keeps improvements; `placement.json`, `islands.json`, `routes.txt` are its result (routes.txt = warm start of negotiate.py).
- 46 x 46 mm, 4 layers: 0 conflicts reached; open point: branches of VBAT_F.
- Tried: USB-C left (no gain in conflicts), converter with input at the back (long battery path), smaller grid 0.1 (useless as estimate).
- Next: close VBAT_F, pours (`widen.py`), stitching, DRC, checks (`post.sh`).
