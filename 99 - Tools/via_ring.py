"""Largest via pad that fits: every via gets the wide pad, those that then break a rule go back to the narrow one.

usage (in the generator folder of the board): python3 "../../99 - Tools/via_ring.py" <board.kicad_pcb> [wide 0.50] [narrow 0.46]
Hole 0.20 mm: 0.50 gives a ring of 0.15 mm (standard at PCBWay), 0.46 one of 0.13 mm (advanced there; allowed at JLCPCB).
"""
import json
import re
import subprocess
import sys

VIA = re.compile(r'\n\t\(via\n(?:.*\n)*?\t\)')


def ident(via):
    return re.search(r'\(uuid "([^"]*)"', via)[1]


def resize(path, size, only=None):
    text = open(path, encoding='utf-8').read()
    text = VIA.sub(lambda m: re.sub(r'\(size [\d.]+\)', '(size %g)' % size, m[0]) if only is None or ident(m[0]) in only else m[0], text)
    open(path, 'w', encoding='utf-8').write(text)
    subprocess.run(['cad', 'run', 'refill.py', path], check=True, stdout=subprocess.DEVNULL)


def broken(path):
    """Items named in the DRC report."""
    subprocess.run(['cad', 'run', 'kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', '/tmp/via_ring.json', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {i['uuid'] for v in json.load(open('/tmp/via_ring.json'))['violations'] for i in v['items']}


def main():
    path, wide, narrow = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .5, float(sys.argv[3]) if len(sys.argv) > 3 else .46
    resize(path, wide)
    for _ in range(4):
        vias = {ident(v) for v in VIA.findall(open(path, encoding='utf-8').read())}
        back = broken(path) & vias
        if not back:
            break
        resize(path, narrow, back)
    sizes = re.findall(r'\n\t\(via\n(?:.*\n)*?\t\t\(size ([\d.]+)\)', open(path, encoding='utf-8').read())
    print({s: sizes.count(s) for s in set(sizes)}, 'still named by the DRC:', len(broken(path)))


if __name__ == '__main__':
    main()
