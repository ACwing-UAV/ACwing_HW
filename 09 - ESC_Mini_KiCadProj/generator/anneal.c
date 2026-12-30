/* Annealing of the small parts of one channel: net length, crossings, tracks across parts, overlaps. Images: turned by 180 degrees round (X0,0), moved by +-DX.
 * usage: anneal <seconds> <seed> < problem > result       problem written by place3.py */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
#define MP 40
#define MN 60
#define MT 14
static int NP, NN, NF, NS, NCH; static double X0, DX, LAMX, LAMP;
typedef struct { char name[12]; int sides, npin, nperm; double px[2][4][8], py[2][4][8], r[2][4][4]; int net[24][8]; } part_t; static part_t P[MP];
typedef struct { double x, y; int r, s, q; } pos_t; static pos_t S[MP];
typedef struct { int n; double x[4], y[4]; int s[4]; double w; } net_t; static net_t F[MN];                        /* fixed terminals */
static int usr[MN][24][2], nusr[MN];
typedef struct { int part, pin; double x, y, w; int s; } spr_t; static spr_t SP[40];
static double CH[2][8][4]; static int NC[2];
typedef struct { double a, b, c, d; int s0, s1; } edge_t; static edge_t E[MN][MT]; static int NE[MN]; static double LEN[MN];
static double frnd(void) { return rand() / (RAND_MAX + 1.0); } static double gs(void) { return sqrt(-2 * log(frnd() + 1e-12)) * cos(6.2831853 * frnd()); }
static double dst(double x, double y, int s, int t) { x = fabs(x); y = fabs(y); return fmax(x, y) + .414 * fmin(x, y) + (s != t ? .9 : 0); }
static void tree(int n) {
    double x[MT], y[MT], b[MT]; int s[MT], from[MT], in[MT] = {0}, m = 0; for (int i = 0; i < F[n].n; i++) x[m] = F[n].x[i], y[m] = F[n].y[i], s[m++] = F[n].s[i];
    for (int i = 0; i < nusr[n] && m < MT; i++) { int p = usr[n][i][0], k = usr[n][i][1]; if (P[p].net[S[p].q][k] != n) continue; x[m] = S[p].x + P[p].px[S[p].s][S[p].r][k]; y[m] = S[p].y + P[p].py[S[p].s][S[p].r][k]; s[m++] = S[p].s; }
    NE[n] = 0; LEN[n] = 0; if (m < 2) return; in[0] = 1; for (int i = 1; i < m; i++) b[i] = dst(x[i] - x[0], y[i] - y[0], s[i], s[0]), from[i] = 0;
    for (int e = 1; e < m; e++) { int j = -1; for (int i = 1; i < m; i++) if (!in[i] && (j < 0 || b[i] < b[j])) j = i; in[j] = 1; LEN[n] += b[j]; E[n][NE[n]++] = (edge_t){x[from[j]], y[from[j]], x[j], y[j], s[from[j]], s[j]};
        for (int i = 1; i < m; i++) if (!in[i]) { double t = dst(x[i] - x[j], y[i] - y[j], s[i], s[j]); if (t < b[i]) b[i] = t, from[i] = j; } } }
static inline edge_t im(edge_t e, int k) { if (k & 1) e.a = 2 * X0 - e.a, e.c = 2 * X0 - e.c, e.b = -e.b, e.d = -e.d; double o = (k >> 1) == 1 ? DX : (k >> 1) == 2 ? -DX : 0; e.a += o; e.c += o; return e; }
static inline double side(double ax, double ay, double bx, double by, double px, double py) { return (bx - ax) * (py - ay) - (by - ay) * (px - ax); }
static inline double cr(const edge_t *e, const edge_t *f) {
    if (fmax(e->a, e->c) < fmin(f->a, f->c) || fmax(f->a, f->c) < fmin(e->a, e->c) || fmax(e->b, e->d) < fmin(f->b, f->d) || fmax(f->b, f->d) < fmin(e->b, e->d)) return 0;
    if (side(e->a, e->b, e->c, e->d, f->a, f->b) * side(e->a, e->b, e->c, e->d, f->c, f->d) >= 0 || side(f->a, f->b, f->c, f->d, e->a, e->b) * side(f->a, f->b, f->c, f->d, e->c, e->d) >= 0) return 0;
    if (e->s0 == e->s1 && f->s0 == f->s1) return e->s0 == f->s0 ? 1.0 : .15; return .45; }
static double crossnet(int n) { double c = 0; for (int i = 0; i < NE[n]; i++) for (int k = 0; k < 6; k++) for (int m = 0; m < NN; m++) { if (m == n && k == 0) continue; double w = m == n ? .5 : 1; for (int j = 0; j < NE[m]; j++) { edge_t f = im(E[m][j], k); c += w * cr(&E[n][i], &f); } } return c; }
static void rect(int p, double *r) { const double *q = P[p].r[S[p].s][S[p].r]; r[0] = S[p].x + q[0]; r[1] = S[p].y + q[1]; r[2] = S[p].x + q[2]; r[3] = S[p].y + q[3]; }
static void imr(double *r, int k) { if (k & 1) { double a = 2 * X0 - r[2], b = -r[3], c = 2 * X0 - r[0], d = -r[1]; r[0] = a; r[1] = b; r[2] = c; r[3] = d; } double o = (k >> 1) == 1 ? DX : (k >> 1) == 2 ? -DX : 0; r[0] += o; r[2] += o; }
static double ov(const double *a, const double *b) { double w = fmin(a[2], b[2]) - fmax(a[0], b[0]), h = fmin(a[3], b[3]) - fmax(a[1], b[1]); return w > 0 && h > 0 ? w * h + .15 * fmin(w, h) : 0; }
static double bad(int p) { double a[4], b = 0; rect(p, a); int s = S[p].s; for (int i = 0; i < NC[s]; i++) b += 1.5 * ov(a, CH[s][i]);
    b += 3 * (fmax(0, a[3] - 4.76) + fmax(0, -4.76 - a[1]) + fmax(0, -17.12 - a[0]) + fmax(0, a[2] - .12));
    for (int q = 0; q < NP; q++) if (S[q].s == s) for (int k = 0; k < 6; k++) { if (q == p && k == 0) continue; double c[4]; rect(q, c); imr(c, k); b += ov(a, c); } return b; }
/* track over a part on its own side: Liang-Barsky with a slightly smaller body */
static int hit(const edge_t *e, const double *r) { double t0 = 0, t1 = 1, d[2] = {e->c - e->a, e->d - e->b}, o[2] = {e->a, e->b}; for (int i = 0; i < 2; i++) { double lo = r[i] + .3, hi = r[i + 2] - .3; if (lo > hi) lo = hi = (r[i] + r[i + 2]) / 2; if (fabs(d[i]) < 1e-9) { if (o[i] < lo || o[i] > hi) return 0; continue; } double a = (lo - o[i]) / d[i], b = (hi - o[i]) / d[i]; if (a > b) { double t = a; a = b; b = t; } if (a > t0) t0 = a; if (b < t1) t1 = b; if (t0 > t1) return 0; } return t1 - t0 > .05; }
static int owns(int n, int p) { for (int k = 0; k < P[p].npin; k++) if (P[p].net[S[p].q][k] == n) return 1; return 0; }
static double over(void) { double c = 0; for (int s = 0; s < 2; s++) { double R[MP * 6 + 8][4]; int ow[MP * 6 + 8], n = 0; for (int p = 0; p < NP; p++) if (S[p].s == s) for (int k = 0; k < 6; k++) { rect(p, R[n]); imr(R[n], k); if (R[n][2] < -17.2 || R[n][0] > .2) continue; ow[n++] = k ? -1 : p; } for (int i = 0; i < NC[s]; i++) { memcpy(R[n], CH[s][i], 32); ow[n++] = i ? -1 : -2; }
        for (int m = 0; m < NN; m++) for (int j = 0; j < NE[m]; j++) { const edge_t *e = &E[m][j]; double w = e->s0 == e->s1 ? (e->s0 == s ? 1 : 0) : .4; if (w == 0) continue; for (int i = 0; i < n; i++) if (ow[i] != -2 && !(ow[i] >= 0 && owns(m, ow[i])) && hit(e, R[i])) c += w; } } return c; }
static double spring(int p) { double e = 0; for (int i = 0; i < NS; i++) if (SP[i].part == p) e += SP[i].w * dst(S[p].x + P[p].px[S[p].s][S[p].r][SP[i].pin] - SP[i].x, S[p].y + P[p].py[S[p].s][S[p].r][SP[i].pin] - SP[i].y, S[p].s, SP[i].s); return e; }
static double WL(void) { double e = 0; for (int n = 0; n < NN; n++) e += F[n].w * LEN[n]; for (int p = 0; p < NP; p++) e += spring(p); return e; }
static double X(void) { double e = 0; for (int n = 0; n < NN; n++) e += crossnet(n); return e / 2; }
static double O(void) { double e = 0; for (int p = 0; p < NP; p++) e += bad(p); return e / 2; }
int main(int c, char **v) {
    double T = atof(v[1]); srand(atoi(v[2])); if (scanf("%lf %lf %lf %lf %d %d %d", &X0, &DX, &LAMX, &LAMP, &NP, &NN, &NS) != 7) return 1;
    for (int s = 0; s < 2; s++) { scanf("%d", &NC[s]); for (int i = 0; i < NC[s]; i++) for (int k = 0; k < 4; k++) scanf("%lf", &CH[s][i][k]); }
    for (int n = 0; n < NN; n++) { scanf("%lf %d", &F[n].w, &F[n].n); for (int i = 0; i < F[n].n; i++) scanf("%lf %lf %d", &F[n].x[i], &F[n].y[i], &F[n].s[i]); }
    for (int p = 0; p < NP; p++) { part_t *q = &P[p]; scanf("%11s %d %d %d", q->name, &q->sides, &q->npin, &q->nperm); for (int s = 0; s < 2; s++) for (int r = 0; r < 4; r++) { for (int k = 0; k < q->npin; k++) scanf("%lf %lf", &q->px[s][r][k], &q->py[s][r][k]); for (int k = 0; k < 4; k++) scanf("%lf", &q->r[s][r][k]); }
        for (int m = 0; m < q->nperm; m++) for (int k = 0; k < q->npin; k++) scanf("%d", &q->net[m][k]); scanf("%lf %lf %d %d %d", &S[p].x, &S[p].y, &S[p].r, &S[p].s, &S[p].q);
        for (int k = 0; k < q->npin; k++) for (int n = 0; n < NN; n++) { int u = 0; for (int m = 0; m < q->nperm; m++) u |= q->net[m][k] == n; if (u) usr[n][nusr[n]][0] = p, usr[n][nusr[n]++][1] = k; } }
    for (int i = 0; i < NS; i++) scanf("%d %d %lf %lf %d %lf", &SP[i].part, &SP[i].pin, &SP[i].x, &SP[i].y, &SP[i].s, &SP[i].w);
    for (int n = 0; n < NN; n++) tree(n); double hot = c > 3 ? atof(v[3]) : 6; clock_t t0 = clock(); double fr = 0; long it = 0; double cur_ov = over();
    while (1) { if (!(it++ & 255)) { fr = (clock() - t0) / (double)CLOCKS_PER_SEC / T; if (fr >= 1) break; }
        double Te = hot * pow(1 - fr, 2.5) + .03, lam = 3 + 37 * fr; int a = rand() % NP, b = -1; pos_t oa = S[a], ob = {0}; double m = frnd();
        if (m < .5) { double sg = .08 + 2.5 * (1 - fr) * frnd(); S[a].x += gs() * sg; S[a].y += gs() * sg; } else if (m < .62) S[a].r = rand() & 3; else if (m < .72) { if (P[a].sides != 3) continue; S[a].s ^= 1; } else if (m < .8) { if (P[a].nperm < 2) continue; S[a].q = rand() % P[a].nperm; }
        else if (m < .92) { b = rand() % NP; if (b == a) continue; ob = S[b]; if (S[a].s != S[b].s && (P[a].sides != 3 || P[b].sides != 3)) continue; S[a].x = ob.x; S[a].y = ob.y; S[a].s = ob.s; S[b].x = oa.x; S[b].y = oa.y; S[b].s = oa.s; } else { S[a].x = -17 + 17 * frnd(); S[a].y = -4.4 + 8.8 * frnd(); }
        S[a].x = round(S[a].x * 20) / 20; S[a].y = round(S[a].y * 20) / 20; pos_t na = S[a], nb = b >= 0 ? S[b] : ob; int nt[40], k = 0; char seen[MN] = {0};
        for (int z = 0; z < 2; z++) { int p = z ? b : a; if (p < 0) continue; for (int i = 0; i < P[p].npin; i++) for (int w = 0; w < 2; w++) { int n = P[p].net[w ? (z ? ob.q : oa.q) : S[p].q][i]; if (n >= 0 && !seen[n]) seen[n] = 1, nt[k++] = n; } }
        S[a] = oa; if (b >= 0) S[b] = ob; double e0 = lam * bad(a) + spring(a) + (b >= 0 ? lam * bad(b) + spring(b) : 0); S[a] = na; if (b >= 0) S[b] = nb; double e1 = lam * bad(a) + spring(a) + (b >= 0 ? lam * bad(b) + spring(b) : 0);
        if (e1 - e0 > 14 * Te + 60) { S[a] = oa; if (b >= 0) S[b] = ob; continue; }
        static edge_t KE[40][MT]; int kn[40]; double kl[40]; for (int i = 0; i < k; i++) { e0 += F[nt[i]].w * LEN[nt[i]] + LAMX * crossnet(nt[i]); }
        for (int i = 0; i < k; i++) { memcpy(KE[i], E[nt[i]], sizeof KE[0]); kn[i] = NE[nt[i]]; kl[i] = LEN[nt[i]]; tree(nt[i]); }
        for (int i = 0; i < k; i++) e1 += F[nt[i]].w * LEN[nt[i]] + LAMX * crossnet(nt[i]); double no = over(); e0 += LAMP * cur_ov; e1 += LAMP * no;
        if (e1 > e0 && frnd() > exp(-(e1 - e0) / Te)) { S[a] = oa; if (b >= 0) S[b] = ob; for (int i = 0; i < k; i++) { memcpy(E[nt[i]], KE[i], sizeof KE[0]); NE[nt[i]] = kn[i]; LEN[nt[i]] = kl[i]; } } else cur_ov = no; }
    fprintf(stderr, "moves %ld length %.1f crossings %.1f over parts %.1f overlap %.3f\n", it, WL(), X(), over(), O());
    for (int p = 0; p < NP; p++) printf("%s %.3f %.3f %d %d %d\n", P[p].name, S[p].x, S[p].y, S[p].r * 90, S[p].s, S[p].q); return 0; }
