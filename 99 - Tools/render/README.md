# Photorealistic pictures of the boards

`render.sh <folder with STEP models> [work folder] [samples]` makes every picture of the documents: four of each board, the family and the stack.

| File | What |
|---|---|
| `models.sh` | gets the STEP models of KiCad's library that the boards name |
| `parts.sh` | parts of a board as GLB, without the board. Turns the model of the MOSFETs by 90°: KiCad draws it lying, our footprint is upright |
| `maps.py` | **surface of the board from the Gerber files of the production package**: black mask over copper and laminate, bare copper (finish OSP), solder, legend, vias, relief |
| `marks.py` | laser text on the packages, from the order codes |
| `scene.py` | board, materials and studio light in Blender Cycles |
| `shot.py`, `family.py` | one picture of a board; the family and the stack of ESC and FC |

So a picture shows the copper and the legend that are ordered. After a change of a board run `99 - Tools/publish.sh` first, then this.

**What is not real:** the text on the chips is ours, without the logos of the makers; the flex of cables, solder and dust are missing; the shunts of the ESC are drawn as ordinary resistors. The pictures are for the documents, not for measuring: use the STEP and DXF files.

Needs the `cad` command (Blender 5.2 as a Python module), Python with shapely, numpy and opencv. Check after new models: the dot of every chip has to lie at pad 1.
