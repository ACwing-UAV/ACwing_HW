"""Pin map of the FC from design.py. usage: pinmap.py <output.md>"""
import re
import sys
import design as d

USE = {'IMU_SYNC': 'common sampling trigger, to INT2 of both IMUs through 1 kΩ', 'IMU1_CS': 'chip select IMU 1', 'IMU2_CS': 'chip select IMU 2', 'IMU1_INT1': 'data ready IMU 1', 'IMU2_INT1': 'data ready IMU 2',
       'QWA_EN': 'Qwiic A supply on (high)', 'QWB_EN': 'Qwiic B supply on (high)', 'QWA_FLT': 'Qwiic A power good, valid only while EN is high; needs the internal pull-up', 'QWB_FLT': 'Qwiic B power good, as Qwiic A',
       'VBUS_SNS': 'USB voltage, divider 47 k / 47 k', '5V_SNS': '5 V rail, divider 47 k / 47 k', 'VBAT_SNS': 'battery voltage, divider 100 k / 10 k', 'CUR_A': 'ESC A current, 10 kΩ + 10 nF, 470 kΩ to 3V3_D', 'CUR_B': 'ESC B current, 10 kΩ + 10 nF, 470 kΩ to 3V3_D',
       'BUZZER': 'buzzer, switches BUZ− to ground through Q2 (high = on)', 'SENS_SCL': 'barometer and compass', 'SENS_SDA': 'barometer and compass', 'TLM_A': 'telemetry of ESC A (receive)', 'TLM_B': 'telemetry of ESC B (receive)',
       'WB_BOOT0': 'BOOT0 of the BLE module, 10 kΩ to ground', 'WB_NRST': 'reset of the BLE module', 'BLE_TX': 'to the BLE module (its PA10)', 'BLE_RX': 'from the BLE module (its PA9)', 'BLE_CTS': 'flow control (module PA12)', 'BLE_RTS': 'flow control (module PA11)',
       'BARO_INT': 'data ready barometer', 'MAG_DRDY': 'data ready compass', 'LED_DIN': '**red LED7 (ERR)**, high = on, plain output or PWM', 'LED_STAT': '**yellow LED6 (STAT)**, high = on', 'UART6_TX': 'J6 pin 5, AUX port 2 (send; may be driven as RTS), also pad TX (TP13)', 'UART6_RX': 'J6 pin 4, AUX port 2 (receive; may be read as CTS), also pad RX (TP14)',
       'SD_DET': 'card detect contact', 'RC_RX_MCU': 'J5 pin 3 (receive)', 'RC_TX_MCU': 'J5 pin 4 (send)', 'AUX_RX_MCU': 'J6 pin 3, AUX port 1 (receive)', 'AUX_TX_MCU': 'J6 pin 2, AUX port 1 (send)', 'QWA_SCL': 'J3 pin 4', 'QWA_SDA': 'J3 pin 3', 'QWB_SCL': 'J4 pin 4', 'QWB_SDA': 'J4 pin 3',
       'BOOT0': 'BOOT button SW1, 10 kΩ to ground', 'NRST': 'pad RST (TP3)', 'HSE_IN': '16 MHz crystal', 'HSE_OUT': '16 MHz crystal', 'SWDIO': 'pad DIO (TP1)', 'SWCLK': 'pad CLK (TP2)', 'VREF': 'ADC reference, from 3V3_A through 47 Ω', '3V3_A': 'analog supply, from 3V3_D through FB3',
       'VCAP': 'core supply capacitor 2.2 µF', '3V3_D': 'supply', 'GND': 'ground', 'USB_DM': 'USB-C through U14', 'USB_DP': 'USB-C through U14'}
for i in range(8): USE['M%d_MCU' % (i + 1)] = 'motor %d, %s pin %d, 100 Ω, 220 kΩ to ground' % (i + 1, 'J1' if i < 4 else 'J2', 5 + i % 4)
for i in (1, 2): USE.update({'IMU%d_%s' % (i, k): 'IMU %d' % i for k in ('SCK', 'MISO', 'MOSI')})
USE.update({k: 'microSD' for k in ('SD_D0', 'SD_D1', 'SD_D2', 'SD_D3', 'SD_CK_MCU', 'SD_CMD')})
o = ['# ACwing FC rev A – pin map', '', 'Generated from `01 - FC_KiCadProj/generator/design.py` by `pinmap.py`; do not edit by hand. The peripheral of every pin is checked against the ST pin data by `check_pins.py`. History: identical to the former FC rev B, pin by pin.', '',
     '## STM32H743VIT6 (U4, LQFP-100)', '', '| Pin | Port | Net | Peripheral | Use |', '|---|---|---|---|---|']
free = []
for k, (port, net) in sorted(d.MCU.items()):
    if net is None: free.append('%s (%d)' % (port, k)); continue
    o.append('| %d | %s | %s | %s | %s |' % (k, port, net, d.AF.get(net, ''), USE[net]))
o += ['', '**Not connected (%d):** ' % len(free) + ', '.join(free) + '.', '', '## Interrupt lines', '', 'Two ports with the same pin number share one EXTI line of the H7.', '', '| Line | Nets |', '|---|---|']
ex = {}
for k, (port, net) in d.MCU.items():
    if net and re.search('INT1|DRDY|_INT$|FLT|DET', net): ex.setdefault(int(re.search(r'\d+', port[2:])[0]), []).append('%s (%s)' % (net, port))
o += ['| %d | %s%s |' % (n, ', '.join(v), ' **conflict: poll one of them**' if len(v) > 1 else '') for n, v in sorted(ex.items())]
inv = {n: (p, k) for k, (p, n) in d.MCU.items() if n}
o += ['', '## STM32WB5MMG (U13, BLE module)', '', '| Module pin | Port | Net | Goes to |', '|---|---|---|---|']
tp = {p['pins']['1']: r for r, p in d.PARTS.items() if r[:2] == 'TP'}
for k, (port, net) in sorted(d.WB.items()):
    if net and net not in ('GND', '3V3_D'): o.append('| %d | %s | %s | %s |' % (k, port, net, ', '.join((['H7 %s (pin %d)' % inv[net]] if net in inv else []) + (['pad %s' % tp[net]] if net in tp else []))))
o += ['', 'Every other GPIO of the module is open. PD8 (pin 75) is tied to ground on the board: never drive it high.', '', '## I²C addresses', '', '| Bus | Device | Address (7 bit) |', '|---|---|---|', '| I2C2 | LPS22DF barometer | 0x5D |', '| I2C2 | IIS2MDC compass | 0x1E |', '| I2C1 | Qwiic A (J3) | external |', '| I2C4 | Qwiic B (J4) | external |', '']
open(sys.argv[1], 'w').write('\n'.join(o)); print('pins', len(d.MCU), 'connected', len(d.MCU) - len(free), 'free', len(free), 'without function', [n for _, n in d.MCU.values() if n and not d.AF.get(n) and n not in USE])
