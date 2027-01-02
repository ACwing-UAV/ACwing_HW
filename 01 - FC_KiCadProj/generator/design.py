"""ACwing FC rev A - circuit description (single source for schematic, BoM and checks).

part(ref, kind, value, footprint, {pin: net}, mpn=..., lcsc=..., note=...)
A net of None is a no-connect pin.
"""
G, V5, V3, VS, VB = 'GND', '+5V', '3V3_D', '3V3_S', 'VBAT'
C04, C06, C08, C12 = ('C_0402_1005Metric', 'C_0603_1608Metric', 'C_0805_2012Metric', 'C_1206_3216Metric')
R04, R08 = 'R_0402_1005Metric', 'R_0805_2012Metric'
SH4 = 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'
SH8 = 'JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal'
GH4, GH6 = ('JST_GH_SM0%dB-GHS-TB_1x0%d-1MP_P1.25mm_Horizontal' % (n, n) for n in (4, 6))
SOT5, SOT6, SOT3 = 'SOT-23-5', 'SOT-23-6', 'SOT-23'

SHEETS = []          # [(sheet name, [(block title, [part, ...]), ...])]
PARTS = {}


def sheet(name):
    SHEETS.append((name, []))


def block(title):
    SHEETS[-1][1].append((title, []))


def part(ref, kind, value, fp, pins, mpn='', lcsc='', note='', names=None, dnp=False):
    assert ref not in PARTS, ref
    p = dict(ref=ref, kind=kind, value=value, fp=fp, pins={str(k): v for k, v in pins.items()},
             mpn=mpn, lcsc=lcsc, note=note, names=names or {}, dnp=dnp)
    PARTS[ref] = p
    SHEETS[-1][1][-1][1].append(p)


def R(ref, value, a, b, fp=R04, **kw):
    part(ref, 'R', value, fp, {1: a, 2: b}, **kw)


def C(ref, value, a, b=G, fp=C04, **kw):
    part(ref, 'C', value, fp, {1: a, 2: b}, **kw)


def ic(ref, value, fp, table, **kw):
    """table: {pin: (name, net)}"""
    part(ref, 'IC', value, fp, {k: v[1] for k, v in table.items()},
         names={str(k): v[0] for k, v in table.items()}, **kw)


# ============================================================================ 1. POWER
sheet('Power')
block('VBAT input from ESC link A (2S-6S, 6.0-25.2 V) and surge protection')
part('F1', 'F', '2A 63V', 'Fuse_1206_3216Metric', {1: 'VBAT_IN', 2: 'VBAT_F'}, mpn='0437002.WR', note='Fast fuse: a shorted input part must not burn the ESC cable')
part('D1', 'TVS', 'SMAJ30A-TR', 'D_SMA', {1: 'VBAT_F', 2: G}, mpn='SMAJ30A-TR', note='Unidirectional 30 V, clamp 48.4 V: above the SMBJ26A of the ESC, so that surges end there and fuse F1 stays whole')
part('Q3', 'PMOS', 'STN3P6F6', 'SOT-223-3_TabPin2', {1: 'HS_GATE', 2: 'VBAT_SW', 3: 'VBAT_F'}, mpn='STN3P6F6', names={'1': 'G', '2': 'D', '3': 'S'}, note='Input ramp: L7987 allows 0.5 V/us at VIN and VCC')
R('R61', '100k', 'HS_GATE', G, note='Ramp current: 0.05 V/us at 6S')
C('C70', '100nF 50V', 'VBAT_F', 'HS_GATE', note='Holds the gate off at the plug-in step')
C('C71', '4.7nF 50V', 'VBAT_SW', 'HS_GATE', note='Sets the output ramp')
part('D6', 'D', 'BZT52C12S', 'D_SOD-323', {1: 'VBAT_F', 2: 'HS_GATE'}, mpn='BZT52C12S', note='12 V Zener, gate-source limit')
part('FB1', 'FB', '120R@100MHz 3A', 'L_0805_2012Metric', {1: 'VBAT_SW', 2: VB}, mpn='BLM21PG121SN1D')
C('C1', '4.7uF 50V', VB, fp=C12, mpn='CGA5L3X7R1H475K160AE', note='L7987 input loop')
C('C2', '4.7uF 50V', VB, fp=C12, mpn='CGA5L3X7R1H475K160AE', note='L7987 input loop')
C('C3', '100nF 50V', VB, note='At L7987 VIN pins')
C('C4', '4.7uF 50V', 'VBAT_DMP', fp=C12, mpn='CGA5L3X7R1H475K160AE', note='Damping branch for cable inductance')
R('R1', '1R', VB, 'VBAT_DMP', fp=R08, note='Damping branch for cable inductance')
block('5 V buck: L7987, fSW 516 kHz, peak current limit about 3.1 A')
ic('U1', 'L7987TR', 'HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm', {
    1: ('VBIAS', '5V_BUCK'), 2: ('VIN', VB), 3: ('VIN', VB), 4: ('VCC', 'BUCK_VCC'), 5: ('EN', 'BUCK_VCC'),
    6: ('SS', 'BUCK_SS'), 7: ('SYNCH', None), 8: ('COMP', 'BUCK_COMP'), 9: ('FB', 'BUCK_FB'),
    10: ('FSW', 'BUCK_FSW'), 11: ('ILIM', 'BUCK_ILIM'), 12: ('PGOOD', None), 13: ('LX', 'BUCK_LX'),
    14: ('LX', 'BUCK_LX'), 15: ('BOOT', 'BUCK_BOOT'), 16: ('GND', G), 17: ('EP', G)}, mpn='L7987TR')
R('R2', '10R', VB, 'BUCK_VCC', note='VCC input filter')
C('C5', '1uF 50V', 'BUCK_VCC', fp=C06)
C('C6', '22nF', 'BUCK_SS', note='Soft start about 3.5 ms')
C('C7', '100nF 50V', 'BUCK_BOOT', 'BUCK_LX')
R('R3', '47k 1%', 'BUCK_FSW', G, note='250 kHz + 12500/47k = 516 kHz')
R('R4', '22k 1%', 'BUCK_ILIM', G, note='Peak current limit about 3.7 A typical, 3.1 A minimum (scaled from 3.05 A at 27k): room for 1 A out of the AUX port')
part('D2', 'D', 'STPS2L60A', 'D_SMA', {1: 'BUCK_LX', 2: G}, mpn='STPS2L60A', note='Freewheel diode, 60 V 2 A')
part('L1', 'L', '10uH', 'L_Coilcraft_XAL5050-XXX', {1: 'BUCK_LX', 2: '5V_BUCK'}, mpn='XAL5050-103MEC', note='Shielded, 4.9 A saturation; same part as the ST demo board')
C('C8', '22uF 25V', '5V_BUCK', fp=C12)
C('C9', '22uF 25V', '5V_BUCK', fp=C12)
C('C10', '1uF 16V', '5V_BUCK', note='VBIAS bypass')
R('R5', '6.8k 1%', '5V_BUCK', 'BUCK_FB', note='5.0 V = 0.8 V x (1 + 6.8/1.3)')
R('R6', '1.3k 1%', 'BUCK_FB', G)
R('R7', '620R 1%', 'BUCK_COMP', 'BUCK_CZ', note='Type III network of the ST demo board (same L, C, fSW, R5)')
C('C11', '33nF', 'BUCK_CZ', 'BUCK_FB')
C('C12', '1nF', 'BUCK_COMP', 'BUCK_FB')
R('R8', '68R 1%', '5V_BUCK', 'BUCK_CS')
C('C13', '10nF', 'BUCK_CS', 'BUCK_FB')
block('5 V source selection: battery buck or USB (no back-feed to the ESC)')
part('Q1', 'PMOS', 'STR2P3LLH6', SOT3, {1: 'VBUS', 2: V5, 3: '5V_BUCK'}, mpn='STR2P3LLH6', note='On without USB, off with USB')
R('R9', '4.7k', 'VBUS', G, note='Gate pull-down; low value holds VBUS down against the hot leakage of D3')
part('D3', 'D', 'BAT60JFILM', 'D_SOD-323', {1: V5, 2: 'VBUS'}, mpn='BAT60JFILM', note='USB to 5 V')
C('C14', '10uF 16V', V5, fp=C08)
block('3.3 V digital: DCP3601NMR, 1 MHz forced PWM')
ic('U2', 'DCP3601NMR', SOT6, {1: ('BOOT', 'B33_BOOT'), 2: ('GND', G), 3: ('FB', 'B33_FB'), 4: ('EN', V5),
                              5: ('VIN', V5), 6: ('SW', 'B33_SW')}, mpn='DCP3601NMR', note='Constant frequency version')
C('C15', '10uF 16V', V5, fp=C08, note='Input loop')
C('C16', '100nF', 'B33_BOOT', 'B33_SW')
part('L2', 'L', '10uH', 'L_Sunlord_SWPA4030S', {1: 'B33_SW', 2: V3}, mpn='SWPA4030S100MT', note='Shielded')
C('C17', '22uF 10V', V3, fp=C08)
C('C18', '22uF 10V', V3, fp=C08)
R('R10', '86.6k 1%', V3, 'B33_FB', note='3.30 V = 0.85 V x (1 + 86.6/30)')
R('R11', '30k 1%', 'B33_FB', G)
block('3.3 V sensors: LDLN025, 6.5 uVrms')
part('FB2', 'FB', '600R@100MHz', 'L_0402_1005Metric', {1: V5, 2: '5V_S'}, mpn='BLM15AG601SN1D')
C('C19', '1uF 16V', '5V_S')
ic('U3', 'LDLN025M33R', SOT5, {1: ('VIN', '5V_S'), 2: ('GND', G), 3: ('EN', '5V_S'), 4: ('NC', G), 5: ('VOUT', VS)},
   mpn='LDLN025M33R', lcsc='C2970118')
C('C20', '1uF 16V', VS)
C('C21', '4.7uF 10V', VS, fp=C06)

# ============================================================================ 2. MCU
sheet('MCU')
block('Flight MCU STM32H743VIT6')
MCU = {
    1: ('PE2', 'IMU2_SCK'), 2: ('PE3', 'IMU2_CS'), 3: ('PE4', 'IMU_SYNC'), 4: ('PE5', 'IMU2_MISO'), 5: ('PE6', 'IMU2_MOSI'),
    6: ('VBAT', V3), 7: ('PC13', 'IMU2_INT1'), 8: ('PC14', 'QWA_FLT'), 9: ('PC15', 'QWB_FLT'), 10: ('VSS', G), 11: ('VDD', V3),
    12: ('PH0', 'HSE_IN'), 13: ('PH1', 'HSE_OUT'), 14: ('NRST', 'NRST'), 15: ('PC0', 'QWA_EN'), 16: ('PC1', 'QWB_EN'),
    17: ('PC2_C', 'VBUS_SNS'), 18: ('PC3_C', None), 19: ('VSSA', G), 20: ('VREF+', 'VREF'), 21: ('VDDA', '3V3_A'),
    22: ('PA0', 'M5_MCU'), 23: ('PA1', 'M6_MCU'), 24: ('PA2', 'M7_MCU'), 25: ('PA3', 'M8_MCU'), 26: ('VSS', G), 27: ('VDD', V3),
    28: ('PA4', '5V_SNS'), 29: ('PA5', 'VBAT_SNS'), 30: ('PA6', 'M1_MCU'), 31: ('PA7', 'M2_MCU'), 32: ('PC4', 'CUR_A'),
    33: ('PC5', 'CUR_B'), 34: ('PB0', 'M3_MCU'), 35: ('PB1', 'M4_MCU'), 36: ('PB2', None), 37: ('PE7', None), 38: ('PE8', None),
    39: ('PE9', None), 40: ('PE10', None), 41: ('PE11', None), 42: ('PE12', None), 43: ('PE13', 'BUZZER'), 44: ('PE14', None),
    45: ('PE15', None), 46: ('PB10', 'SENS_SCL'), 47: ('PB11', 'SENS_SDA'), 48: ('VCAP', 'VCAP'), 49: ('VSS', G), 50: ('VDD', V3),
    51: ('PB12', 'TLM_A'), 52: ('PB13', None), 53: ('PB14', 'WB_BOOT0'), 54: ('PB15', 'TLM_B'), 55: ('PD8', 'BLE_TX'),
    56: ('PD9', 'BLE_RX'), 57: ('PD10', 'WB_NRST'), 58: ('PD11', 'BLE_CTS'), 59: ('PD12', 'BLE_RTS'), 60: ('PD13', 'BARO_INT'),
    61: ('PD14', 'LED_DIN'), 62: ('PD15', 'MAG_DRDY'), 63: ('PC6', 'UART6_TX'), 64: ('PC7', 'UART6_RX'), 65: ('PC8', 'SD_D0'),
    66: ('PC9', 'SD_D1'), 67: ('PA8', None), 68: ('PA9', None), 69: ('PA10', None), 70: ('PA11', 'USB_DM'), 71: ('PA12', 'USB_DP'),
    72: ('PA13', 'SWDIO'), 73: ('VCAP', 'VCAP'), 74: ('VSS', G), 75: ('VDD', V3), 76: ('PA14', 'SWCLK'), 77: ('PA15', None),
    78: ('PC10', 'SD_D2'), 79: ('PC11', 'SD_D3'), 80: ('PC12', 'SD_CK_MCU'), 81: ('PD0', 'RC_RX_MCU'), 82: ('PD1', 'RC_TX_MCU'),
    83: ('PD2', 'SD_CMD'), 84: ('PD3', 'SD_DET'), 85: ('PD4', None), 86: ('PD5', 'AUX_TX_MCU'), 87: ('PD6', 'AUX_RX_MCU'),
    88: ('PD7', 'IMU1_MOSI'), 89: ('PB3', 'IMU1_SCK'), 90: ('PB4', 'IMU1_MISO'), 91: ('PB5', 'IMU1_CS'), 92: ('PB6', 'QWB_SCL'),
    93: ('PB7', 'QWB_SDA'), 94: ('BOOT0', 'BOOT0'), 95: ('PB8', 'QWA_SCL'), 96: ('PB9', 'QWA_SDA'), 97: ('PE0', 'IMU1_INT1'),
    98: ('PE1', 'LED_STAT'), 99: ('VSS', G), 100: ('VDD', V3)}
# alternate function claimed for each net on its pin, checked against ST's pin database (check_pins.py)
AF = {'IMU2_SCK': 'SPI4_SCK', 'IMU2_MISO': 'SPI4_MISO', 'IMU2_MOSI': 'SPI4_MOSI', 'IMU_SYNC': 'TIM15_CH1N',
      'IMU1_SCK': 'SPI1_SCK', 'IMU1_MISO': 'SPI1_MISO', 'IMU1_MOSI': 'SPI1_MOSI',
      'M1_MCU': 'TIM3_CH1', 'M2_MCU': 'TIM3_CH2', 'M3_MCU': 'TIM3_CH3', 'M4_MCU': 'TIM3_CH4',
      'M5_MCU': 'TIM5_CH1', 'M6_MCU': 'TIM5_CH2', 'M7_MCU': 'TIM5_CH3', 'M8_MCU': 'TIM5_CH4',
      'VBUS_SNS': 'ADC3_INP0', '5V_SNS': 'ADC1_INP18', 'VBAT_SNS': 'ADC1_INP19', 'CUR_A': 'ADC1_INP4', 'CUR_B': 'ADC1_INP8',
      'BUZZER': 'TIM1_CH3', 'SENS_SCL': 'I2C2_SCL', 'SENS_SDA': 'I2C2_SDA', 'TLM_A': 'UART5_RX', 'TLM_B': 'USART1_RX',
      'BLE_TX': 'USART3_TX', 'BLE_RX': 'USART3_RX', 'BLE_CTS': 'USART3_CTS', 'BLE_RTS': 'USART3_RTS', 'LED_DIN': 'TIM4_CH3',
      'SD_D0': 'SDMMC1_D0', 'SD_D1': 'SDMMC1_D1', 'SD_D2': 'SDMMC1_D2', 'SD_D3': 'SDMMC1_D3', 'SD_CK_MCU': 'SDMMC1_CK',
      'SD_CMD': 'SDMMC1_CMD', 'USB_DM': 'USB_OTG_FS_DM', 'USB_DP': 'USB_OTG_FS_DP', 'SWDIO': 'DEBUG_JTMS-SWDIO',
      'SWCLK': 'DEBUG_JTCK-SWCLK', 'RC_RX_MCU': 'UART4_RX', 'RC_TX_MCU': 'UART4_TX', 'AUX_TX_MCU': 'USART2_TX',
      'AUX_RX_MCU': 'USART2_RX', 'UART6_TX': 'USART6_TX', 'UART6_RX': 'USART6_RX', 'QWA_SCL': 'I2C1_SCL', 'QWA_SDA': 'I2C1_SDA', 'QWB_SCL': 'I2C4_SCL', 'QWB_SDA': 'I2C4_SDA',
      'HSE_IN': 'RCC_OSC_IN', 'HSE_OUT': 'RCC_OSC_OUT'}
ic('U4', 'STM32H743VIT6', 'LQFP-100_14x14mm_P0.5mm', MCU, mpn='STM32H743VIT6', lcsc='C114409')
block('Core supply decoupling, one 100 nF per VDD pin')
for ref, pin in (('C22', 11), ('C23', 27), ('C24', 50), ('C25', 75), ('C26', 100)):
    C(ref, '100nF', V3, note='VDD pin %d' % pin)
C('C27', '100nF', V3, note='VBAT pin 6')
C('C28', '10uF 10V', V3, fp=C06, note='VDD bulk')
C('C29', '2.2uF 10V', 'VCAP', note='VCAP pin 48, low ESR')
C('C30', '2.2uF 10V', 'VCAP', note='VCAP pin 73, low ESR')
block('Analog supply and reference')
part('FB3', 'FB', '600R@100MHz', 'L_0402_1005Metric', {1: V3, 2: '3V3_A'}, mpn='BLM15AG601SN1D')
C('C31', '100nF', '3V3_A')
C('C32', '1uF 16V', '3V3_A')
R('R12', '47R', '3V3_A', 'VREF')
C('C33', '100nF', 'VREF')
C('C34', '1uF 16V', 'VREF')
block('16 MHz crystal, reset, boot')
part('Y1', 'XTAL', '16MHz 8pF', 'Crystal_SMD_2016-4Pin_2.0x1.6mm', {1: 'HSE_IN', 2: G, 3: 'HSE_OUT', 4: G}, mpn='NX2016SA-16MHZ-EXS00A-CS07826', note='ESR 200 ohm max: needs about 0.8 mA/V, the MCU allows 1.5')
C('C35', '10pF C0G', 'HSE_IN')
C('C36', '10pF C0G', 'HSE_OUT')
C('C37', '100nF', 'NRST')
R('R13', '10k', 'BOOT0', G)
part('SW1', 'SW', 'BOOT', 'SW_SPST_B3U-1000P', {1: V3, 2: 'BOOT0'}, mpn='B3U-1000P', note='Hold at power-up for USB DFU')
block('Voltage monitors')
R('R14', '100k 1%', VB, 'VBAT_SNS', note='25.2 V gives 2.29 V')
R('R15', '10k 1%', 'VBAT_SNS', G)
C('C38', '100nF', 'VBAT_SNS')
R('R16', '47k 1%', V5, '5V_SNS')
R('R17', '47k 1%', '5V_SNS', G)
C('C39', '100nF', '5V_SNS')
R('R18', '47k 1%', 'VBUS', 'VBUS_SNS')
R('R19', '47k 1%', 'VBUS_SNS', G)
C('C40', '100nF', 'VBUS_SNS')
block('Fixture pads on the bottom: first programming of both cores, board supplied through VBUS')
for i, (n, net) in enumerate((('SWDIO', 'SWDIO'), ('SWCLK', 'SWCLK'), ('NRST', 'NRST'), ('3V3', V3), ('GND', G),
                              ('BLE SWDIO', 'WB_SWDIO'), ('BLE SWCLK', 'WB_SWCLK'), ('BLE NRST', 'WB_NRST'), ('VBUS', 'VBUS'), ('GND', G)), 1):
    part('TP%d' % i, 'TP', n, 'TestPoint_Pad_D1.5mm', {1: net})
for i, (n, net) in enumerate((('3V3 sensors', VS), ('5V buck', '5V_BUCK'), ('VBAT', VB)), 15):      # second step of the fixture, board supplied through J1
    part('TP%d' % i, 'TP', n, 'TestPoint_Pad_D1.5mm', {1: net})

# ============================================================================ 3. SENSORS
sheet('Sensors')
def imu(ref, value, n, c1, c2, rs, rsync):
    ic(ref, value, 'LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', {
        1: ('SDO', 'IMU%d_MISO' % n), 2: ('SDx', G), 3: ('SCx', G), 4: ('INT1', 'IMU%d_INT1' % n), 5: ('VDDIO', VS), 6: ('GND', G),
        7: ('GND', G), 8: ('VDD', VS), 9: ('INT2', 'IMU%d_INT2' % n), 10: ('OCS_Aux', None), 11: ('SDO_Aux', None),
        12: ('CS', 'IMU%d_CS' % n), 13: ('SPC', 'IMU%d_SCK_S' % n), 14: ('SDI', 'IMU%d_MOSI' % n)}, mpn=value)
    C(c1, '100nF', VS, note='VDDIO')
    C(c2, '100nF', VS, note='VDD')
    R(rs, '33R', 'IMU%d_SCK' % n, 'IMU%d_SCK_S' % n, note='At the MCU')
    R(rsync, '1k', 'IMU_SYNC', 'IMU%d_INT2' % n, note='Common sampling trigger / DRDY')
block('IMU 1: LSM6DSV16X on SPI1')
imu('U5', 'LSM6DSV16XTR', 1, 'C41', 'C42', 'R20', 'R21')
block('IMU 2: LSM6DSV32X on SPI4')
imu('U6', 'LSM6DSV32XTR', 2, 'C43', 'C44', 'R22', 'R23')
C('C45', '1uF 16V', VS, fp=C06, note='Sensor island bulk')
block('Barometer LPS22DF (I2C2, 0x5D), under foam')
ic('U7', 'LPS22DFTR', 'ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y', {
    1: ('VDD_IO', VS), 2: ('SCL', 'SENS_SCL'), 3: ('GND', G), 4: ('SDA', 'SENS_SDA'), 5: ('SA0', VS), 6: ('CS', VS),
    7: ('INT_DRDY', 'BARO_INT'), 8: ('GND_IO', G), 9: ('GND', G), 10: ('VDD', VS)}, mpn='LPS22DFTR')
C('C46', '100nF', VS)
C('C47', '1uF 16V', VS, note='Local reservoir')
block('Magnetometer IIS2MDC (I2C2, 0x1E), quiet corner')
ic('U8', 'IIS2MDCTR', 'LGA-12_2x2mm_P0.5mm', {
    1: ('SCL', 'SENS_SCL'), 2: ('NC', None), 3: ('CS', VS), 4: ('SDA', 'SENS_SDA'), 5: ('C1', 'MAG_C1'), 6: ('GND', G),
    7: ('INT/DRDY', 'MAG_DRDY'), 8: ('GND', G), 9: ('VDD', VS), 10: ('VDD_IO', VS), 11: ('NC', None), 12: ('NC', None)}, mpn='IIS2MDCTR')
C('C48', '220nF', 'MAG_C1', note='Set / reset pulse capacitor')
C('C49', '100nF', VS)
C('C50', '1uF 16V', VS, note='Local reservoir for the measurement pulses')
for i in range(3):
    C('C%d' % (76 + i), '100pF C0G', G, note='Bridges the plane slot round the magnetometer at 2.4 GHz; open at DC')
R('R24', '4.7k', VS, 'SENS_SCL')
R('R25', '4.7k', VS, 'SENS_SDA')

# ============================================================================ 4. CONNECTORS
sheet('Connectors')
def esc(ref, name, vbat, s, first, r0, c0):
    m = ['M%d' % (first + i) for i in range(4)]
    ic(ref, name, SH8, dict([(1, ('VBAT', vbat)), (2, ('GND', G)), (3, ('CUR', 'CUR_%s_IN' % s)), (4, ('TLM', 'TLM_%s_IN' % s))]
                            + [(5 + i, (m[i], m[i])) for i in range(4)] + [('MP', ('MP', G))]),
       mpn='SM08B-SRSS-TB(LF)(SN)', lcsc='C160407')
    for i in range(4):
        R('R%d' % (r0 + i), '100R', m[i] + '_MCU', m[i], note='DShot edge damping, at the MCU')
    R('R%d' % (r0 + 4), '100R', 'TLM_%s_IN' % s, 'TLM_%s' % s)
    R('R%d' % (r0 + 5), '10k', 'CUR_%s_IN' % s, 'CUR_%s' % s, note='Limits the clamp current if CUR touches VBAT')
    C(c0, '10nF', 'CUR_%s' % s, note='At the MCU ADC pin')
    part({'A': 'D7', 'B': 'D8'}[s], 'DD', 'BAT54SFILM', SOT3, {1: G, 2: V3, 3: 'CUR_%s' % s}, mpn='BAT54SFILM', note='ADC pin limit is 4 V')
    R({'A': 'R71', 'B': 'R72'}[s], '470k', V3, 'CUR_%s' % s, note='Bias of +69 mV with the 10 k: the ground offset of the FC cannot push the reading below 0 V, an open wire reads 3.2 V')
    for i in range(4):
        R('R%d' % (62 + first - 1 + i), '220k', m[i], G, note='Motor line low during reset')
block('ESC link A: supplies the FC, motors 1-4')
esc('J1', 'ESC A', 'VBAT_IN', 'A', 1, 26, 'C51')
C('C74', '100nF', V5, note='Return path for the motor lines across the edge of the 5 V island')
C('C75', '100nF', V5, note='As C74')
block('ESC link B: motors 5-8, VBAT not connected')
esc('J2', 'ESC B', None, 'B', 5, 32, 'C52')
def qwiic(ref, s, u, d, r0, c0):
    v = 'QW%s_3V3' % s
    ic(ref, 'Qwiic ' + s, SH4, {1: ('GND', G), 2: ('3V3', v), 3: ('SDA', 'QW%s_SDA' % s), 4: ('SCL', 'QW%s_SCL' % s), 'MP': ('MP', G)},
       mpn='SM04B-SRSS-TB(LF)(SN)')
    ic(u, 'LD39050PU33R', 'DFN-6-1EP_3x3mm_P0.95mm_EP1.7x2.6mm', {1: ('EN', 'QW%s_EN' % s), 2: ('GND', G), 3: ('PG', 'QW%s_FLT' % s), 4: ('VOUT', v), 5: ('NC', None), 6: ('VIN', V5), 7: ('EP', G)},
       mpn='LD39050PU33R', note='Own 3.3 V, 500 mA: a shorted chain cannot pull down the MCU supply. PG is valid only while EN is high; pull-up inside the MCU')
    ic(d, 'USBLC6-2SC6', SOT6, {1: ('IO1', 'QW%s_SDA' % s), 2: ('GND', G), 3: ('IO2', 'QW%s_SCL' % s), 4: ('IO2', 'QW%s_SCL' % s),
                                5: ('VBUS', v), 6: ('IO1', 'QW%s_SDA' % s)}, mpn='USBLC6-2SC6')
    R('R%d' % r0, '2.2k', v, 'QW%s_SDA' % s)
    R('R%d' % (r0 + 1), '2.2k', v, 'QW%s_SCL' % s)
    R('R%d' % (r0 + 2), '100k', 'QW%s_EN' % s, G, note='Port off at reset')
    C('C%d' % c0, '1uF 16V', V5)
    C('C%d' % (c0 + 1), '4.7uF 10V', v)
block('Expansion chain A (I2C1)')
qwiic('J3', 'A', 'U9', 'U10', 38, 53)
block('Expansion chain B (I2C4)')
qwiic('J4', 'B', 'U11', 'U12', 41, 55)
C('C80', '100nF', 'QWB_3V3', note='At pin 5 of U12, C56 is 17 mm away')
def port_switch(u, v, ci, c, mpn, lcsc, note):
    """Current limited 5 V supply of an external port."""
    ic(u, mpn, SOT5, {1: ('OUT', v), 2: ('GND', G), 3: ('FAULT', None), 4: ('EN', V5), 5: ('IN', V5)}, mpn=mpn, lcsc=lcsc, note=note)
    C(ci, '1uF 16V', V5)
    C(c, '10uF 16V', v, fp=C08)


block('ELRS receiver (UART4, CRSF)')
ic('J5', 'ELRS', GH4, {1: ('GND', G), 2: ('5V', 'RC_5V'), 3: ('RX', 'RC_RX'), 4: ('TX', 'RC_TX'), 'MP': ('MP', G)}, mpn='SM04B-GHS-TB(LF)(SN)',
   note='JST-GH: 5 V port, must not mate with the 3.3 V Qwiic cable')
port_switch('U15', 'RC_5V', 'C72', 'C57', 'STMPS2151STR', 'C135998', '0.5 A port switch: a shorted cable cannot pull down the 5 V rail')
R('R44', '100R', 'RC_RX', 'RC_RX_MCU')
R('R45', '100R', 'RC_TX_MCU', 'RC_TX')
block('AUX: generic port, pin order of the Pixhawk TELEM ports; port 1 USART2, port 2 USART6')
ic('J6', 'AUX', GH6, {1: ('5V', 'AUX_5V'), 2: ('TX1', 'AUX_TX'), 3: ('RX1', 'AUX_RX'), 4: ('RX2', 'AUX2_RX'), 5: ('TX2', 'AUX2_TX'), 6: ('GND', G), 'MP': ('MP', G)},
   mpn='SM06B-GHS-TB(LF)(SN)', lcsc='C133065', note='Pin 1 is 5 V and pin 6 ground, as on Pixhawk TELEM ports: never the order of J5. Pins 4 and 5 stand where CTS and RTS are there, same directions')
port_switch('U16', 'AUX_5V', 'C73', 'C58', 'STMPS2171STR', 'C157437', '1 A port switch: a shorted cable cannot pull down the 5 V rail')
R('R46', '100R', 'AUX_RX', 'AUX_RX_MCU')
R('R47', '100R', 'AUX_TX_MCU', 'AUX_TX')
R('R73', '100R', 'AUX2_RX', 'UART6_RX')
R('R74', '100R', 'UART6_TX', 'AUX2_TX')

# ============================================================================ 5. BLE, USB, SD, LED
sheet('BLE_USB_SD_LED')
block('Bluetooth module STM32WB5MMG on USART3')
import re as _re, os as _os
WB = {4: ('VREF+', V3), 5: ('VSS', G), 6: ('VDDA', V3), 10: ('NRST', 'WB_NRST'), 13: ('PH3-BOOT0', 'WB_BOOT0'), 15: ('VBAT', V3), 16: ('VSSSMPS', G),
      17: ('VDDSMPS', V3), 25: ('PA13', 'WB_SWDIO'), 26: ('PA14', 'WB_SWCLK'), 28: ('PA10', 'BLE_TX'), 29: ('PA12', 'BLE_CTS'),
      30: ('PA11', 'BLE_RTS'), 31: ('VSS', G), 32: ('VDDUSB', V3), 51: ('PA9', 'BLE_RX'), 57: ('VSS', G), 58: ('ANT_IN', G), 59: ('RF_OUT', G),
      60: ('VSS', G), 75: ('PD8', G), 84: ('VSS', G), 85: ('ANT_NC', None), 86: ('VSS', G)}
_n = '''PA2 PA1 PA0 VREF+ VSS VDDA PC3 PC2 PC1 NRST PB9 PC0 PH3-BOOT0 PB8 VBAT VSSSMPS VDDSMPS PB7 PB5 PB4 PB3 PC10 PC11 PC12 PA13 PA14
PA15 PA10 PA12 PA11 VSS VDDUSB PD0 PD1 PB13 PC6 PB14 PB15 PB6 PC13 PB12 PE4 PB1 PB0 PC5 PB11 PB10 PB2 PC4 PA8 PA9 PA7 PA6 PA5 PA4 PA3 VSS
ANT_IN RF_OUT VSS PH0 PH1 PD14 PE1 PD13 PD12 PD7 PD2 PC9 PD3 PC7 PE3 PD4 PD9 PD8 PD15 PD10 PE2 PE0 PD5 PD6 PD11 PC8 VSS ANT_NC VSS'''.split()
for i, nm in enumerate(_n, 1):
    if i in WB:
        assert WB[i][0] == nm, (i, nm, WB[i])
    else:
        WB[i] = (nm, None)
ic('U13', 'STM32WB5MMGH6TR', 'ST-SiP-LGA-86-11x7.3mm', dict(sorted(WB.items())), mpn='STM32WB5MMGH6TR', note='Antenna edge aligned with the board edge. PD8 (unused) is tied to GND: it carries the inner VSS pad 84 out without a via in the pad; keep PD8 as analog input')
C('C59', '4.7uF 10V', V3, fp=C06)
C('C60', '100nF', V3)
C('C61', '100nF', 'WB_NRST')
R('R70', '10k', 'WB_BOOT0', G, note='Defined level while the H7 is not programmed or in reset: the module starts from its flash')
block('USB-C (data, DFU, bench supply)')
part('J7', 'IC', 'USB-C', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12',
     {'A1': G, 'A4': 'VBUS', 'A5': 'USB_CC1', 'A6': 'USB_C_DP', 'A7': 'USB_C_DM', 'A8': None, 'A9': 'VBUS', 'A12': G,
      'B1': G, 'B4': 'VBUS', 'B5': 'USB_CC2', 'B6': 'USB_C_DP', 'B7': 'USB_C_DM', 'B8': None, 'B9': 'VBUS', 'B12': G, 'S1': G},
     names={'A1': 'GND', 'A4': 'VBUS', 'A5': 'CC1', 'A6': 'D+', 'A7': 'D-', 'A8': 'SBU1', 'A9': 'VBUS', 'A12': 'GND', 'B1': 'GND', 'B4': 'VBUS',
            'B5': 'CC2', 'B6': 'D+', 'B7': 'D-', 'B8': 'SBU2', 'B9': 'VBUS', 'B12': 'GND', 'S1': 'SHELL'}, mpn='TYPE-C-31-M-12', lcsc='C165948')
ic('U14', 'USBLC6-2SC6', SOT6, {1: ('IO1', 'USB_C_DM'), 2: ('GND', G), 3: ('IO2', 'USB_C_DP'), 4: ('IO2', 'USB_DP'), 5: ('VBUS', 'VBUS'), 6: ('IO1', 'USB_DM')},
   mpn='USBLC6-2SC6', note='Pins 1-6 and 3-4 are joined inside: flow-through')
R('R48', '5.1k 1%', 'USB_CC1', G)
R('R49', '5.1k 1%', 'USB_CC2', G)
C('C62', '4.7uF 10V', 'VBUS', fp=C06)
block('microSD (bottom side, SDMMC1 4-bit)')
ic('J8', 'microSD', 'microSD_HC_Hirose_DM3AT-SF-PEJM5', {
    1: ('DAT2', 'SD_D2'), 2: ('DAT3', 'SD_D3'), 3: ('CMD', 'SD_CMD'), 4: ('VDD', V3), 5: ('CLK', 'SD_CK'), 6: ('VSS', G), 7: ('DAT0', 'SD_D0'),
    8: ('DAT1', 'SD_D1'), 9: ('DET_B', 'SD_DET'), 10: ('DET_A', G), 'SH': ('SHELL', G)}, mpn='DM3AT-SF-PEJM5')
R('R50', '33R', 'SD_CK_MCU', 'SD_CK', note='At the MCU')
for i, n in enumerate(('CMD', 'D0', 'D1', 'D2', 'D3')):
    R('R%d' % (51 + i), '47k', V3, 'SD_' + n)
C('C63', '10uF 10V', V3, fp=C06)
C('C64', '100nF', V3)
block('Spare serial port USART6 on pads (GND: TP10)')
part('TP13', 'TP', 'UART6 TX', 'TestPoint_Pad_D1.5mm', {1: 'UART6_TX'})
part('TP14', 'TP', 'UART6 RX', 'TestPoint_Pad_D1.5mm', {1: 'UART6_RX'})
block('Status LEDs and buzzer')
R('R57', '2.2k', V3, 'LED_PWR_A')
part('LED5', 'LED', 'green', 'LED_0402_1005Metric', {1: G, 2: 'LED_PWR_A'}, mpn='LTST-C281KGKT', note='Power')
R('R58', '1k', 'LED_STAT', 'LED_STAT_A')
part('LED6', 'LED', 'yellow', 'LED_0402_1005Metric', {1: G, 2: 'LED_STAT_A'}, mpn='LTST-C281KSKT', note='Status')
R('R56', '1k', 'LED_DIN', 'LED_FAULT_A')
part('LED7', 'LED', 'red', 'LED_0402_1005Metric', {1: G, 2: 'LED_FAULT_A'}, mpn='LTST-C281KRKT', note='Fault / low battery')
part('Q2', 'NMOS', 'STR2N2VH5', SOT3, {1: 'BUZZ_G', 2: G, 3: 'BUZZ_N'}, mpn='STR2N2VH5')
R('R59', '100R', 'BUZZER', 'BUZZ_G')
R('R60', '100k', 'BUZZ_G', G)
part('D5', 'D', 'BAT60JFILM', 'D_SOD-323', {1: V5, 2: 'BUZZ_N'}, mpn='BAT60JFILM', note='Freewheel')
part('TP11', 'TP', 'BUZ+', 'TestPoint_Pad_1.75x2.0mm', {1: V5})
part('TP12', 'TP', 'BUZ-', 'TestPoint_Pad_1.75x2.0mm', {1: 'BUZZ_N'})
block('Mounting holes (isolated)')
for i in range(4):
    part('H%d' % (i + 1), 'HOLE', 'M3 grommet', 'MountingHole_4.0mm_M3_Grommet', {})
block('Fiducials: three per side')
for i in range(6):
    part('FID%d' % (i + 1), 'HOLE', 'Fiducial', 'Fiducial_1mm_Mask2mm', {})


# ============================================================================ ORDER CODES OF THE PASSIVES (equivalents allowed)
MPN = {
    ('C', '100nF 50V', C04): 'GRM155R71H104KE14D', ('C', '4.7nF 50V', C04): 'GRM155R71H472KA01D', ('C', '1uF 50V', C06): 'CL10A105KB8NNNC',
    ('C', '22nF', C04): 'GRM155R71H223KA12D', ('C', '22uF 25V', C12): 'CL31A226KAHNNNE', ('C', '1uF 16V', C04): 'CL05A105KO5NNNC',
    ('C', '33nF', C04): 'GRM155R71C333KA01D', ('C', '1nF', C04): 'GRM155R71H102KA01D', ('C', '10nF', C04): 'GRM155R71H103KA88D',
    ('C', '10uF 16V', C08): 'CL21A106KAYNNNE', ('C', '100nF', C04): 'GRM155R71C104KA88D', ('C', '22uF 10V', C08): 'CL21A226MAQNNNE',
    ('C', '4.7uF 10V', C06): 'CL10A475KO8NNNC', ('C', '10uF 10V', C06): 'CL10A106KP8NNNC', ('C', '2.2uF 10V', C04): 'GRM155R61A225KE95D',
    ('C', '10pF C0G', C04): 'GRM1555C1H100JA01D', ('C', '100pF C0G', C04): 'GRM1555C1H101JA01D', ('C', '1uF 16V', C06): 'CL10B105KO8NNNC',
    ('C', '220nF', C04): 'GRM155R71C224KA12D', ('C', '4.7uF 10V', C04): 'CL05A475MP5NRNC'}


def resistor(value, fp):
    """Yageo RC series, 1 %: 4.7k -> RC0402FR-074K7L"""
    v = value.split()[0].upper(); u = v[-1]; n = v[:-1]
    return 'RC%sFR-07%sL' % ('0402' if fp == R04 else '0805', n.replace('.', u) if '.' in n else n + u)


for _p in PARTS.values():
    if not _p['mpn'] and _p['kind'] == 'R': _p['mpn'] = resistor(_p['value'], _p['fp'])
    if not _p['mpn'] and _p['kind'] == 'C': _p['mpn'] = MPN[_p['kind'], _p['value'], _p['fp']]
