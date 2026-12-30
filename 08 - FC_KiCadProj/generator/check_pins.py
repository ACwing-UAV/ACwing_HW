"""Checks every MCU and BLE pin name and alternate function against ST's STM32_open_pin_data."""
import re, sys, xml.etree.ElementTree as ET
import design as d
def load(path):
    r = ET.parse(path).getroot(); ns = re.match(r'\{.*\}', r.tag).group(0)
    return {p.get('Position'): (p.get('Name'), {s.get('Name') for s in p.findall(ns + 'Signal')}) for p in r.findall(ns + 'Pin')}
err = n = 0
H = load(sys.argv[1] + '/STM32H743VITx.xml')
assert len(d.MCU) == 100
for pin, (name, net) in d.MCU.items():
    nm, sig = H[str(pin)]
    if name.split('_')[0] not in nm: print('NAME', pin, name, nm); err += 1
    if net in d.AF:
        n += 1
        if d.AF[net] not in sig: print('AF', pin, nm, net, d.AF[net], sorted(s for s in sig if s.split('_')[0] == d.AF[net].split('_')[0])); err += 1
used = [d.AF[k] for k in d.AF]; assert len(set(used)) == len(used)
assert all(k in {v[1] for v in d.MCU.values()} for k in d.AF)
W = load(sys.argv[1] + '/STM32WB5MMGHx.xml')
for pin, (name, net) in d.WB.items():
    if W[str(pin)][0].replace(' ', '') != name: print('WB', pin, name, W[str(pin)][0]); err += 1
for pin, f in ((28, 'USART1_RX'), (51, 'USART1_TX'), (30, 'USART1_CTS'), (29, 'USART1_RTS')):
    if f not in W[str(pin)][1]: print('WB AF', pin, f, W[str(pin)][1]); err += 1
print('MCU alternate functions checked:', n, 'errors:', err); sys.exit(bool(err))
