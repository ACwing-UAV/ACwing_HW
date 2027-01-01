"""Laser marks for the packages, from the circuit description and the placement. usage: python3 marks.py <generator folder> <out.json>"""
import json
import subprocess
import sys

# order code -> lines, height of the letters in mm, turn against the part in degrees
TEXT = {
    'STM32H743VIT6': (['STM32H743', 'VIT6', '', 'ARM'], 1.55, -90), 'STM32WB5MMGH6TR': (['STM32WB5M', 'MGH6'], 1.0, 0), 'L7987TR': (['L7987'], .95, 90),
    'XAL5050-103MEC': (['103'], 1.5, 0), 'SWPA4030S100MT': (['100'], 1.2, 0), 'STN3P6F6': (['3P6F6'], 1.0, 90), 'LSM6DSV16XTR': (['V16X'], .62, 0), 'LSM6DSV32XTR': (['V32X'], .62, 0),
    'ISC009N06NM6ATMA1': (['009N06N6'], .85, 0), 'BSC016N06NSATMA1': (['016N06NS'], .85, 0), 'AT32F421G8U7': (['AT32F421', 'G8U7'], .55, 0), 'DRV8300DRGER': (['DRV', '8300D'], .75, 0), 'INA240A3PWR': (['I240A3'], .62, 90),
    'FNR4020S330MT': (['330'], 1.3, 0), 'ASR-M-3-0.3F': (['0M30'], 1.3, 0), 'SMBJ26A': (['LE'], 1.2, 0), 'SMAJ30A': (['CK'], .9, 0), 'STPS2L60A': (['G26'], .8, 0),
    'TESEO-LIV4FTR': (['TESEO-LIV4F'], 1.0, 0), 'STM32C011F4U6TR': (['C011', 'F4U6'], .6, 0), 'LD39050PU33R': (['50P33'], .62, 0)}


def main():
    folder, out = sys.argv[1:3]
    code = "import design, json; print(json.dumps({r: p['mpn'] for r, p in design.PARTS.items() if p['kind'] not in ('TP', 'HOLE') and not p['dnp']}))"
    parts = json.loads(subprocess.run([sys.executable, '-c', code], cwd=folder, check=True, capture_output=True, text=True).stdout.splitlines()[-1])
    place = json.load(open(folder + '/placement.json'))
    marks = [[150 + place[r][0], place[r][1] - 100, 'B' if place[r][3] == 'B' else 'T', place[r][2] + TEXT[m][2], *TEXT[m][:2]] for r, m in parts.items() if m in TEXT and r in place]
    json.dump(marks, open(out, 'w'))
    print(len(marks), 'marks')


if __name__ == '__main__':
    main()
