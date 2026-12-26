/* Voltage spike on the low-side MOSFET when the high side turns on (6S), and on the high side when it turns off.
 * Lumped model with data-sheet values of the STL160N6LF7: linear transconductance, constant Cgs, voltage dependent Cgd and Coss,
 * body diode with recovery charge, loop inductance and resistance, gate driver limited in current. Estimate, not a measurement.
 * build: gcc -O2 -o spike_model spike_model.c -lm */
#include <math.h>
#include <stdio.h>

#define DT      (2e-13)
#define V_TH    (3.0)    /* gate plateau at 0 A, V */
#define GM      (120.0)  /* transconductance, S */
#define C_GS    (2.4e-9)
#define C_GD0   (1.0e-9)
#define C_GDMIN (4.0e-11)
#define C_OSS0  (3.4e-9)
#define V_DRV   (12.0)
#define R_LOOP  (0.012)  /* ceramic capacitors and copper at the ringing frequency, ohm */

static double cgd(double v) { return C_GDMIN + C_GD0 / (1.0 + pow(fmax(v, 0.0) / 1.2, 1.4)); }
static double coss(double v) { return C_OSS0 / pow(1.0 + fmax(v, 0.0) / 1.0, 0.42); }

/* Peak voltage of the low-side MOSFET. l: loop inductance, r: gate resistance with the driver, i_max: driver limit, i0: phase current, qrr: recovery charge, r_s and c_s: snubber */
static double peak(double v_bus, double l, double r, double i_max, double i0, double qrr, double r_s, double c_s)
{
    double vgs = 0.0, il = 0.0, vls = 0.0, vhs = v_bus, q = qrr, top = 0.0, vcs = 0.0;

    for (long n = 0; n < 1500000L; n++) {
        double ig = fmin((V_DRV - vgs) / r, i_max);
        double ich = fmin(GM * fmax(vgs - V_TH, 0.0), (vhs > 0.0) ? vhs / 0.0021 : 0.0);
        double dvhs = (il - ich) / coss(vhs);
        double cg = cgd(vhs);

        vgs += DT * (ig + cg * dvhs) / (C_GS + cg);
        vhs = fmax(vhs + DT * dvhs, 0.0);
        if (il <= i0) { vls = 0.0; }                       /* diode conducts */
        else if (q > 0.0) { q -= DT * (il - i0); vls = 0.0; }
        else { vls += DT * (il - i0 - ((vls - vcs) / r_s)) / coss(vls); }
        vcs += DT * (vls - vcs) / (r_s * c_s);
        il += DT * (v_bus - vhs - vls - R_LOOP * il) / l;
        top = fmax(top, vls);
    }
    return top;
}

int main(void)
{
    static const double loop[] = { 1.0e-9, 1.5e-9, 2.5e-9, 4.0e-9 };
    static const double res[] = { 4.7, 10.0, 22.0, 33.0 };

    static const double cap[] = { 1.0e-12, 1.0e-9 };           /* without and with the snubber */

    for (int s = 0; s < 2; s++) {
        printf("%s: peak at the low side, V (bus 25.2 V, 25 A, 15 nC of recovery)\n  Rg ohm   1.0 nH  1.5 nH  2.5 nH  4.0 nH\n", (s == 0) ? "no snubber" : "snubber 2.2 ohm, 1 nF");
        for (int i = 0; i < 4; i++) {
            printf("  %5.1f ", res[i]);
            for (int k = 0; k < 4; k++) { printf("  %6.1f", peak(25.2, loop[k], res[i] + 4.0, 0.6, 25.0, 15e-9, 2.2, cap[s])); }
            printf("\n");
        }
    }
    return 0;
}
