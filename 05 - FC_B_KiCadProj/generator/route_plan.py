"""Nets to route: order of priority, width (mm) and layer cost."""
F, B = 'F.Cu', 'B.Cu'
FB = {F: 1, B: 1.15}
n = lambda *a, **k: [dict({'net': x}, **k) for x in a]
STEPS = [
    ('buck', [dict(net='x', pads=('U1.1', 'R5.1'), layers=[F, B], width=0.2)] + n('BUCK_BOOT', 'BUCK_FB', 'BUCK_COMP', 'BUCK_CZ', 'BUCK_CS', 'BUCK_FSW', 'BUCK_ILIM', 'BUCK_SS', width=0.2, layers=[F, B]) + n('BUCK_VCC', 'VBAT_DMP', 'VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', width=0.3, layers=[F, B])
        + n('B33_BOOT', 'B33_FB', width=0.2, layers=[F, B]) + n('B33_SW', width=0.4, layers=[F])),
    ('clock and references', n('HSE_IN', 'HSE_OUT', layers=[F], vias=0) + n('VCAP', width=0.15, layers=FB) + n('VREF', '3V3_A', width=0.2, layers=FB) + n('NRST', 'BOOT0', layers=FB)),
    ('IMU', n('QWB_SCL', 'QWB_SDA', 'QWA_SCL', 'QWA_SDA', 'IMU2_SCK', 'IMU1_SCK', layers=FB) + n('LED_STAT', 'IMU1_MISO', 'IMU1_MOSI', 'IMU1_SCK_S', 'IMU1_CS', 'IMU1_INT1', 'IMU2_MISO', 'IMU2_MOSI', 'IMU2_SCK_S', 'IMU2_CS', 'IMU2_INT1', 'IMU1_INT2', 'IMU2_INT2', 'IMU_SYNC', layers=FB)),
    ('sensor supply', n('MAG_C1', layers=[F]) + n('SENS_SDA', 'SENS_SCL', layers=FB) + n('3V3_S', '5V_S', width=0.2, layers=FB) + n('BARO_INT', 'MAG_DRDY', layers=FB)),
    ('card', n('SWDIO', 'SWCLK', layers=FB) + n('RC_RX_MCU', 'RC_TX_MCU', 'AUX_RX_MCU', 'AUX_TX_MCU', 'SD_CK_MCU', 'SD_CK', 'SD_CMD', 'SD_D0', 'SD_D1', 'SD_D2', 'SD_D3', 'SD_DET', layers=FB)),
    ('ESC', n(*['M%d_MCU' % i for i in (8, 7, 6, 5, 1, 2, 3, 4)], *['M%d' % i for i in range(1, 9)], layers={F: 1.3, B: 1}) + n('CUR_A', 'CUR_B', 'VBAT_SNS', '5V_SNS', 'CUR_A_IN', 'CUR_B_IN', 'TLM_A_IN', 'TLM_B_IN', 'TLM_A', 'TLM_B', layers=FB)),
    ('BLE', n('LED_DIN', 'WB_SWCLK', 'WB_SWDIO', 'BLE_TX', 'BLE_RX', 'BLE_CTS', 'BLE_RTS', 'WB_NRST', 'WB_BOOT0', layers=FB) + [dict(net='WB33', pads=('U13.32', 'C59.1'), layers=FB, width=0.2), dict(net='TP33', pads=('TP4.1', 'C24.1'), layers=FB, width=0.2)]),
    ('chains', n('QWB_EN', 'QWA_EN', layers=FB) + n('QWA_3V3', 'QWB_3V3', width=0.4, layers=FB) + n('QWA_FLT', 'QWB_FLT', layers=FB)),
    ('UART and debug', n('RC_RX', 'RC_TX', 'AUX_RX', 'AUX_TX', layers=FB)),
    ('5 V ports', n('RC_5V', 'AUX_5V', width=0.4, layers=FB) + n('HS_GATE', width=0.2, layers=FB)),
    ('LED and buzzer', n('VLED', width=0.3, layers=FB) + n('LED1_DIN', 'LED2_DIN', 'LED3_DIN', 'LED4_DIN', 'LED_STAT_A', 'LED_PWR_A', 'BUZZER', 'BUZZ_G', layers=FB) + n('BUZZ_N', width=0.3, layers=FB)),
    ('supplies', n('USB_CC1', 'USB_CC2', layers=FB) + n('VBUS', width=0.4, layers=FB) + n('VBUS_SNS', layers=FB) + n('5V_BUCK', '+5V', width=0.3, layers=FB) + n('3V3_D', width=0.2, layers=FB)),
]
