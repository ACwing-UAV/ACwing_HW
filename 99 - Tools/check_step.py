"""Is every part of the board in its STEP file? KiCad skips a part whose 3D model it cannot find and still ends without an error.

usage: python3 check_step.py <board.kicad_pcb> <board.step>       exit 1 when a part is missing
"""
import re
import sys
from pathlib import Path


def expected_parts(board):
    """References of the fitted footprints that name a 3D model. Parts marked 'dnp' (not fitted) are left out of the STEP on purpose."""
    footprints = re.split(r'\n\t\(footprint ', board)[1:]
    return {re.search(r'"Reference" "([^"]*)"', f).group(1) for f in footprints
            if '(model ' in f and not re.search(r'\(attr[^)]*\bdnp\b', f)}


def placed_parts(step):
    """References of the bodies that are placed in the STEP assembly."""
    return set(re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\s*\(\s*'[^']*'\s*,\s*'([^']*)'", step))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    board, step = (Path(p).read_text(encoding='utf-8', errors='replace') for p in sys.argv[1:])
    expected = expected_parts(board)
    missing = sorted(expected - placed_parts(step))
    if missing:
        sys.exit('STEP: %d of %d parts missing: %s' % (len(missing), len(expected), ' '.join(missing)))
    print('STEP: all %d parts are there' % len(expected))


if __name__ == '__main__':
    main()
