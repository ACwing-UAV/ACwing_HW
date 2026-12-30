"""Board size: the one parameter of the outline. E = half the edge length in mm (23 = 46 x 46 mm); FCM_SIZE=48 builds the 48 x 48 mm version.
Holes, MCU and inner blocks stay; everything tied to an edge moves out by X."""
import os
E = float(os.environ.get('FCM_SIZE', 46)) / 2; X = E - 23.0
