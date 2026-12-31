# STEP models of KiCad's library that the boards name but do not carry. usage: models.sh <folder>
# Source: github.com/KiCad/kicad-packages3D (CC-BY-SA 4.0 with the KiCad exception). The ESC uses its own footprint names: second column.
set -e; mkdir -p "$1"; B=https://raw.githubusercontent.com/KiCad/kicad-packages3D/master
while read -r path name; do [ -z "$path" ] || curl -sfo "$1/${name:-$(basename "$path")}.step" "$B/$path.step" || echo "not found: $path"; done <<'L'
Button_Switch_SMD.3dshapes/SW_SPST_B3U-1000P
Connector_JST.3dshapes/JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal
Diode_SMD.3dshapes/D_SMA
Diode_SMD.3dshapes/D_SMB
Diode_SMD.3dshapes/D_SOD-123F
Diode_SMD.3dshapes/D_SOD-323
Fuse.3dshapes/Fuse_1206_3216Metric
Inductor_SMD.3dshapes/L_Bourns-SRN4018
Package_DFN_QFN.3dshapes/DFN-6-1EP_3x3mm_P0.95mm_EP1.7x2.6mm
Package_DFN_QFN.3dshapes/QFN-28-1EP_4x4mm_P0.4mm_EP2.4x2.4mm QFN-28_4x4mm
Package_DFN_QFN.3dshapes/VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm VQFN-24_4x4mm
Package_QFP.3dshapes/LQFP-100_14x14mm_P0.5mm
Package_SO.3dshapes/TSSOP-8_4.4x3mm_P0.65mm
Package_TO_SOT_SMD.3dshapes/SOT-223
Package_TO_SOT_SMD.3dshapes/SOT-23-5
Package_TO_SOT_SMD.3dshapes/TDSON-8-1 PG-TDSON-8
Resistor_SMD.3dshapes/R_0603_1608Metric
Resistor_SMD.3dshapes/R_0805_2012Metric
Resistor_SMD.3dshapes/R_2512_6332Metric R_Shunt_2512_CSS2H
Resistor_SMD.3dshapes/R_Array_Convex_4x0402
L
# Newer than that copy: taken from an installed KiCad 10 (KICAD10_3DMODEL_DIR)
for path in Connector_Card.3dshapes/microSD_HC_Hirose_DM3AT-SF-PEJM5 Inductor_SMD.3dshapes/L_Coilcraft_XAL5050-XXX Inductor_SMD.3dshapes/L_Sunlord_SWPA4030S \
    Package_SO.3dshapes/HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm RF_Module.3dshapes/ST-SiP-LGA-86-11x7.3mm; do
    cp "${KICAD10_3DMODEL_DIR:-/usr/share/kicad/3dmodels}/$path.step" "$1/" || echo "missing: $path"
done
