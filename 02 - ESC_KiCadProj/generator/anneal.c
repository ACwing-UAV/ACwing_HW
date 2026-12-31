/* Annealing of the small parts and of the vias of one channel: net length, crossings, tracks across parts, overlaps. Images: turned by 180 degrees round (X0,0), moved by +-DX.
 * usage: anneal <seconds> <seed> < problem > result       problem written by place3.py */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
#define MP 72
#define MN 90
#define MT 14
#define ME 30                                                                    /* tree edges and pin stubs of a net */
static int NP, NN, NF, NS, NCH; static double X0, DX, LAMX, LAMP;
typedef struct { char name[12]; int sides, npin, nperm; double px[2][4][8], py[2][4][8], tx[2][4][8], ty[2][4][8], r[2][4][4], h[2][4][2][4]; int net[24][8]; } part_t; static part_t P[MP];                /* sides 4 = via: on both sides, only there while its net uses both */
static int act[MP], vnet[MP]; static double TBP = 5;
typedef struct { double x, y; int r, s, q; } pos_t; static pos_t S[MP];
typedef struct { int n; double x[4], y[4], cx[4], cy[4]; int s[4]; double w; } net_t; static net_t F[MN];                        /* fixed terminals */
static int usr[MN][24][2], nusr[MN];
typedef struct { int part, pin; double x, y, w; int s; } spr_t; static spr_t SP[40];
static double CH[2][8][4]; static int NC[2];
typedef struct { double a, b, c, d; int s0, s1; } edge_t; static edge_t E[MN][ME]; static int NE[MN]; static double LEN[MN];
static double frnd(void) { return rand() / (RAND_MAX + 1.0); } static double gs(void) { return sqrt(-2 * log(frnd() + 1e-12)) * cos(6.2831853 * frnd()); }
static double dst(double x, double y, int s, int t) { x = fabs(x); y = fabs(y); return fmax(x, y) + .414 * fmin(x, y) + (s != t && s < 2 && t < 2 ? TBP : 0); }
static void tree(int n) {
    double x[MT], y[MT], b[MT]; int s[MT], from[MT], in[MT] = {0}, m = 0; for (int i = 0; i < F[n].n; i++) x[m] = F[n].x[i], y[m] = F[n].y[i], s[m++] = F[n].s[i];
    int sd = 0, va = -1; for (int i = 0; i < m; i++) sd |= 1 << s[i];
    for (int i = 0; i < nusr[n]; i++) { int p = usr[n][i][0]; if (P[p].sides == 4) va = p; else if (P[p].net[S[p].q][usr[n][i][1]] == n) sd |= 1 << S[p].s; } if (va >= 0) act[va] = P[va].nperm == 2 || sd == 3;
    for (int i = 0; i < nusr[n] && m < MT; i++) { int p = usr[n][i][0], k = usr[n][i][1]; if (P[p].net[S[p].q][k] != n) continue; if (P[p].sides == 4) { if (act[p]) x[m] = S[p].x, y[m] = S[p].y, s[m++] = 2; continue; } x[m] = S[p].x + P[p].tx[S[p].s][S[p].r][k]; y[m] = S[p].y + P[p].ty[S[p].s][S[p].r][k]; s[m++] = S[p].s; }
    NE[n] = 0; LEN[n] = 0; if (m < 2) return; in[0] = 1; for (int i = 1; i < m; i++) b[i] = dst(x[i] - x[0], y[i] - y[0], s[i], s[0]), from[i] = 0;
    for (int e = 1; e < m; e++) { int j = -1; for (int i = 1; i < m; i++) if (!in[i] && (j < 0 || b[i] < b[j])) j = i; in[j] = 1; LEN[n] += b[j]; E[n][NE[n]++] = (edge_t){x[from[j]], y[from[j]], x[j], y[j], s[from[j]] > 1 ? s[j] : s[from[j]], s[j] > 1 ? s[from[j]] : s[j]};
        for (int i = 1; i < m; i++) if (!in[i]) { double t = dst(x[i] - x[j], y[i] - y[j], s[i], s[j]); if (t < b[i]) b[i] = t, from[i] = j; } }
    for (int i = 0; i < F[n].n; i++) if (F[n].cx[i] != F[n].x[i] || F[n].cy[i] != F[n].y[i]) E[n][NE[n]++] = (edge_t){F[n].cx[i], F[n].cy[i], F[n].x[i], F[n].y[i], F[n].s[i], F[n].s[i]};
    for (int i = 0; i < nusr[n] && NE[n] < ME; i++) { int p = usr[n][i][0], k = usr[n][i][1]; if (P[p].npin != 8 || P[p].net[S[p].q][k] != n) continue; const part_t *q = &P[p]; int a = S[p].s, r = S[p].r; E[n][NE[n]++] = (edge_t){S[p].x + q->px[a][r][k], S[p].y + q->py[a][r][k], S[p].x + q->tx[a][r][k], S[p].y + q->ty[a][r][k], a, a}; } }
static inline edge_t im(edge_t e, int k) { if (k & 1) e.a = 2 * X0 - e.a, e.c = 2 * X0 - e.c, e.b = -e.b, e.d = -e.d; double o = (k >> 1) == 1 ? DX : (k >> 1) == 2 ? -DX : 0; e.a += o; e.c += o; return e; }
static inline double side(double ax, double ay, double bx, double by, double px, double py) { return (bx - ax) * (py - ay) - (by - ay) * (px - ax); }
static inline double cr(const edge_t *e, const edge_t *f) {
    if (fmax(e->a, e->c) < fmin(f->a, f->c) || fmax(f->a, f->c) < fmin(e->a, e->c) || fmax(e->b, e->d) < fmin(f->b, f->d) || fmax(f->b, f->d) < fmin(e->b, e->d)) return 0;
    if (side(e->a, e->b, e->c, e->d, f->a, f->b) * side(e->a, e->b, e->c, e->d, f->c, f->d) >= 0 || side(f->a, f->b, f->c, f->d, e->a, e->b) * side(f->a, f->b, f->c, f->d, e->c, e->d) >= 0) return 0;
    if (e->s0 > 1 || f->s0 > 1) return .1; if (e->s0 == e->s1 && f->s0 == f->s1) return e->s0 == f->s0 ? 1.0 : .15; return .45; }
static double BB[MN][4];
static void bbox(int n) { double *b = BB[n]; b[0] = b[1] = 1e9; b[2] = b[3] = -1e9; for (int j = 0; j < NE[n]; j++) { const edge_t *e = &E[n][j]; b[0] = fmin(b[0], fmin(e->a, e->c)); b[1] = fmin(b[1], fmin(e->b, e->d)); b[2] = fmax(b[2], fmax(e->a, e->c)); b[3] = fmax(b[3], fmax(e->b, e->d)); } }
static void imr(double *r, int k);
static double crossnet(int n) { bbox(n); double c = 0; const double *a = BB[n]; for (int m = 0; m < NN; m++) for (int k = 0; k < 6; k++) { if (m == n && k == 0) continue; double b[4]; memcpy(b, BB[m], 32); imr(b, k); if (b[0] > a[2] || a[0] > b[2] || b[1] > a[3] || a[1] > b[3]) continue; double w = m == n ? .5 : 1;
        for (int j = 0; j < NE[m]; j++) { edge_t f = im(E[m][j], k); for (int i = 0; i < NE[n]; i++) c += w * cr(&E[n][i], &f); } } return c; }
static void rect(int p, double *r) { const double *q = P[p].r[S[p].s][S[p].r]; r[0] = S[p].x + q[0]; r[1] = S[p].y + q[1]; r[2] = S[p].x + q[2]; r[3] = S[p].y + q[3]; }
static void imr(double *r, int k) { if (k & 1) { double a = 2 * X0 - r[2], b = -r[3], c = 2 * X0 - r[0], d = -r[1]; r[0] = a; r[1] = b; r[2] = c; r[3] = d; } double o = (k >> 1) == 1 ? DX : (k >> 1) == 2 ? -DX : 0; r[0] += o; r[2] += o; }
static double ov(const double *a, const double *b) { double w = fmin(a[2], b[2]) - fmax(a[0], b[0]), h = fmin(a[3], b[3]) - fmax(a[1], b[1]); return w > 0 && h > 0 ? w * h + .15 * fmin(w, h) : 0; }
static double bad(int p) { double a[4], b = 0; int via = P[p].sides == 4; if (via && !act[p]) return .02 * (fabs(S[p].y) > 4.5); rect(p, a); int s = S[p].s; for (int z = 0; z < 2; z++) if (via || z == s) for (int i = 0; i < NC[z]; i++) b += 1.5 * ov(a, CH[z][i]);
    b += 3 * (fmax(0, a[3] - 4.76) + fmax(0, -4.76 - a[1]) + fmax(0, -17.12 - a[0]) + fmax(0, a[2] - .12));
    for (int q = 0; q < NP; q++) if (P[q].sides == 4 ? act[q] : (via || S[q].s == s)) for (int k = 0; k < 6; k++) { if (q == p && k == 0) continue; double c[4]; rect(q, c); imr(c, k); b += ov(a, c); } return b; }
/* track over a part or a via on its side (Liang-Barsky); body = how much smaller the part is taken */
static int hit(const edge_t *e, const double *r, double body) { double t0 = 0, t1 = 1, d[2] = {e->c - e->a, e->d - e->b}, o[2] = {e->a, e->b}; for (int i = 0; i < 2; i++) { double lo = r[i] + body, hi = r[i + 2] - body; if (lo > hi) lo = hi = (r[i] + r[i + 2]) / 2; if ((o[i] < lo && o[i] + d[i] < lo) || (o[i] > hi && o[i] + d[i] > hi)) return 0; if (fabs(d[i]) < 1e-9) continue; double a = (lo - o[i]) / d[i], b = (hi - o[i]) / d[i]; if (a > b) { double t = a; a = b; b = t; } if (a > t0) t0 = a; if (b < t1) t1 = b; if (t0 > t1) return 0; } return 1; }
static int owns(int n, int p) { for (int k = 0; k < P[p].npin; k++) if (P[p].net[S[p].q][k] == n) return 1; return 0; }
static double pairs(int m, int p) { double c = 0, R[4]; int via = P[p].sides == 4; if (via && !act[p]) return 0; int own = owns(m, p); for (int k = 0; k < 6; k++) { if (own && k == 0 && P[p].npin != 2) continue; rect(p, R); imr(R, k); if (R[0] > BB[m][2] || R[2] < BB[m][0] || R[1] > BB[m][3] || R[3] < BB[m][1]) continue;
        for (int z = 0; z < (via || P[p].npin == 1 ? 1 : 2); z++) {                       /* pads of a chip part, pin rows of an array: a track may pass between them */
            if (!via && P[p].npin > 1) { if (own && k == 0 && P[p].net[S[p].q][z] == m) continue; const double *q = P[p].h[S[p].s][S[p].r][z]; R[0] = S[p].x + q[0]; R[1] = S[p].y + q[1]; R[2] = S[p].x + q[2]; R[3] = S[p].y + q[3]; imr(R, k); }
            for (int j = 0; j < NE[m]; j++) { const edge_t *e = &E[m][j]; double w = e->s0 > 1 ? 0 : e->s0 != e->s1 ? .4 : via ? 1 : e->s0 == S[p].s; if (w > 0) c += w * hit(e, R, via ? .06 : -.05); } } } return c; }
static double chips(int m) { double c = 0; for (int j = 0; j < NE[m]; j++) { const edge_t *e = &E[m][j]; if (e->s0 > 1) continue; for (int i = 0; i < NC[e->s0]; i++) c += 1.5 * hit(e, CH[e->s0][i], .95); } return c; }
static double over(const char *cn, const char *cp) { double c = 0; for (int m = 0; m < NN; m++) if (!cn || cn[m]) bbox(m); for (int m = 0; m < NN; m++) { if (!cn || cn[m]) c += chips(m); for (int p = 0; p < NP; p++) if (!cn || cn[m] || cp[p]) c += pairs(m, p); } return c; }
static double spring(int p) { double e = 0; for (int i = 0; i < NS; i++) if (SP[i].part == p) e += SP[i].w * dst(S[p].x + P[p].px[S[p].s][S[p].r][SP[i].pin] - SP[i].x, S[p].y + P[p].py[S[p].s][S[p].r][SP[i].pin] - SP[i].y, S[p].s, SP[i].s); return e; }
static double WL(void) { double e = 0; for (int n = 0; n < NN; n++) e += F[n].w * LEN[n]; for (int p = 0; p < NP; p++) e += spring(p); return e; }
static double X(void) { double e = 0; for (int n = 0; n < NN; n++) e += crossnet(n); return e / 2; }
static double O(void) { double e = 0; for (int p = 0; p < NP; p++) e += bad(p); return e / 2; }
int main(int c, char **v) {
    double T = atof(v[1]); srand(atoi(v[2])); if (scanf("%lf %lf %lf %lf %d %d %d", &X0, &DX, &LAMX, &LAMP, &NP, &NN, &NS) != 7) return 1;
    for (int s = 0; s < 2; s++) { scanf("%d", &NC[s]); for (int i = 0; i < NC[s]; i++) for (int k = 0; k < 4; k++) scanf("%lf", &CH[s][i][k]); }
    for (int n = 0; n < NN; n++) { scanf("%lf %d", &F[n].w, &F[n].n); for (int i = 0; i < F[n].n; i++) scanf("%lf %lf %d %lf %lf", &F[n].x[i], &F[n].y[i], &F[n].s[i], &F[n].cx[i], &F[n].cy[i]); }
    for (int p = 0; p < NP; p++) { part_t *q = &P[p]; scanf("%11s %d %d %d", q->name, &q->sides, &q->npin, &q->nperm); for (int s = 0; s < 2; s++) for (int r = 0; r < 4; r++) { for (int k = 0; k < q->npin; k++) scanf("%lf %lf %lf %lf", &q->px[s][r][k], &q->py[s][r][k], &q->tx[s][r][k], &q->ty[s][r][k]); for (int k = 0; k < 4; k++) scanf("%lf", &q->r[s][r][k]); for (int k = 0; k < 8; k++) scanf("%lf", &q->h[s][r][k / 4][k % 4]); }
        for (int m = 0; m < q->nperm; m++) for (int k = 0; k < q->npin; k++) scanf("%d", &q->net[m][k]); scanf("%lf %lf %d %d %d", &S[p].x, &S[p].y, &S[p].r, &S[p].s, &S[p].q);
        for (int k = 0; k < q->npin; k++) for (int n = 0; n < NN; n++) { int u = 0; for (int m = 0; m < q->nperm; m++) u |= q->net[m][k] == n; if (u) usr[n][nusr[n]][0] = p, usr[n][nusr[n]++][1] = k; } }
    for (int i = 0; i < NS; i++) scanf("%d %d %lf %lf %d %lf", &SP[i].part, &SP[i].pin, &SP[i].x, &SP[i].y, &SP[i].s, &SP[i].w);
    static int nv[MN]; for (int n = 0; n < NN; n++) { nv[n] = -1; for (int i = 0; i < nusr[n]; i++) if (P[usr[n][i][0]].sides == 4) nv[n] = usr[n][i][0]; }
    for (int n = 0; n < NN; n++) tree(n), bbox(n); double hot = c > 3 ? atof(v[3]) : 6; clock_t t0 = clock(); double fr = 0; long it = 0; 
    while (1) { if (!(it++ & 255)) { fr = (clock() - t0) / (double)CLOCKS_PER_SEC / T; if (fr >= 1) break; }
        double Te = hot * pow(1 - fr, 2.5) + .03, lam = 3 + 37 * fr; int a = rand() % NP, b = -1; pos_t oa = S[a], ob = {0}; double m = frnd();
        if (m < .5) { double sg = .08 + 2.5 * (1 - fr) * frnd(); S[a].x += gs() * sg; S[a].y += gs() * sg; } else if (m < .62) { if (P[a].sides == 4) { int n = P[a].net[0][0]; if (!NE[n]) continue; int j = rand() % NE[n]; if (E[n][j].s0 > 1) j = 0; double t = frnd(); S[a].x = E[n][j].a + t * (E[n][j].c - E[n][j].a) + .3 * gs(); S[a].y = E[n][j].b + t * (E[n][j].d - E[n][j].b) + .3 * gs(); } else S[a].r = rand() & 3; } else if (m < .72) { if (P[a].sides != 3) continue; S[a].s ^= 1; } else if (m < .8) { if (P[a].nperm < 3) continue; S[a].q = rand() % P[a].nperm; }
        else if (m < .92) { b = rand() % NP; if (b == a || (P[a].sides == 4) != (P[b].sides == 4)) continue; ob = S[b]; if (S[a].s != S[b].s && (P[a].sides != 3 || P[b].sides != 3)) continue; S[a].x = ob.x; S[a].y = ob.y; S[a].s = ob.s; S[b].x = oa.x; S[b].y = oa.y; S[b].s = oa.s; } else { S[a].x = -17 + 17 * frnd(); S[a].y = -4.4 + 8.8 * frnd(); }
        S[a].x = round(S[a].x * 20) / 20; S[a].y = round(S[a].y * 20) / 20; pos_t na = S[a], nb = b >= 0 ? S[b] : ob; int nt[40], k = 0; char seen[MN] = {0}, cp[MP] = {0};
        for (int z = 0; z < 2; z++) { int p = z ? b : a; if (p < 0) continue; for (int i = 0; i < P[p].npin; i++) for (int w = 0; w < 2; w++) { int n = P[p].net[w ? (z ? ob.q : oa.q) : S[p].q][i]; if (n >= 0 && !seen[n]) seen[n] = 1, nt[k++] = n; } }
        cp[a] = 1; if (b >= 0) cp[b] = 1; for (int i = 0; i < k; i++) if (nv[nt[i]] >= 0) cp[nv[nt[i]]] = 1;       /* its via may come or go */
        S[a] = oa; if (b >= 0) S[b] = ob; double e0 = lam * bad(a) + spring(a) + (b >= 0 ? lam * bad(b) + spring(b) : 0); for (int i = 0; i < k; i++) { int w = nv[nt[i]]; if (w >= 0 && w != a && w != b) e0 += lam * bad(w); } e0 += LAMP * over(seen, cp);
        double e1; int ka[40]; for (int i = 0; i < k; i++) ka[i] = nv[nt[i]] >= 0 ? act[nv[nt[i]]] : 0; S[a] = oa; if (b >= 0) S[b] = ob;
        static edge_t KE[40][ME]; int kn[40]; double kl[40]; for (int i = 0; i < k; i++) { e0 += F[nt[i]].w * LEN[nt[i]] + LAMX * crossnet(nt[i]); }
        for (int i = 0; i < k; i++) { memcpy(KE[i], E[nt[i]], sizeof KE[0]); kn[i] = NE[nt[i]]; kl[i] = LEN[nt[i]]; } S[a] = na; if (b >= 0) S[b] = nb; for (int i = 0; i < k; i++) tree(nt[i]), bbox(nt[i]);
        e1 = lam * bad(a) + spring(a) + (b >= 0 ? lam * bad(b) + spring(b) : 0); for (int i = 0; i < k; i++) { int w = nv[nt[i]]; if (w >= 0 && w != a && w != b) e1 += lam * bad(w); e1 += F[nt[i]].w * LEN[nt[i]] + LAMX * crossnet(nt[i]); } e1 += LAMP * over(seen, cp);
        if (e1 > e0 && frnd() > exp(-(e1 - e0) / Te)) { S[a] = oa; if (b >= 0) S[b] = ob; for (int i = 0; i < k; i++) { memcpy(E[nt[i]], KE[i], sizeof KE[0]); NE[nt[i]] = kn[i]; LEN[nt[i]] = kl[i]; bbox(nt[i]); if (nv[nt[i]] >= 0) act[nv[nt[i]]] = ka[i]; } } }
    fprintf(stderr, "cost %.0f moves %ld length %.1f crossings %.1f over parts %.1f overlap %.3f\n", WL() + LAMX * X() + LAMP * over(NULL, NULL), it, WL(), X(), over(NULL, NULL), O());
    if (c > 4) for (int n = 0; n < NN; n++) for (int i = 0; i < NE[n]; i++) for (int k = 0; k < 6; k++) for (int m = 0; m < NN; m++) for (int j = 0; j < NE[m]; j++) { edge_t f = im(E[m][j], k); double w = (m == n && k == 0) || (k == 0 && m < n) ? 0 : cr(&E[n][i], &f); if (w > .3) fprintf(stderr, "X %d %d image %d %.2f at %.1f %.1f\n", n, m, k, w, (E[n][i].a + E[n][i].c) / 2, (E[n][i].b + E[n][i].d) / 2); }
    for (int p = 0; p < NP; p++) printf("%s %.3f %.3f %d %d %d\n", P[p].name, S[p].x, S[p].y, S[p].r * 90, P[p].sides == 4 ? 2 + act[p] : S[p].s, S[p].q); return 0; }
