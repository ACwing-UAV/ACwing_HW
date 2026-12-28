/* Two-layer grid router with negotiated congestion (rip-up and re-route) for the ACwing FC board.
 * Reads a problem from stdin (see negotiate.py), writes the routed polylines to stdout.
 * Obstacles are kept exactly: one owner map and one congestion map for every (half width, clearance) class. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXC 40
#ifndef STALL
#define STALL 70
#endif
#ifndef ITER
#define ITER 200
#endif
#define MAXN 400
#ifndef NL
#define NL 2                                                                    /* signal layers: 0 top, 1 bottom, 2 inner */
#endif
typedef struct { int layer; double x0, y0, x1, y1; } prim_t;                    /* terminal copper: segment or shrunk pad box */
typedef struct { int ngroup; int *cells[80]; int ncell[80]; int cls, via; double width, clr, layercost[3], viacost; int maxvia, quiet_ok, noisy; char name[32];
                 int *occ_idx[MAXC]; int occ_n[MAXC]; int *path; int npath; int routed, fail; } net_t;
static int W, H, N, NC, NN; static double h, ox, oy; static double chw[MAXC], cclr[MAXC]; static int cvia[MAXC];
static int16_t *own[MAXC]; static uint8_t *occ[MAXC]; static float *hist, *mult; static uint8_t *quiet; static net_t net[MAXN];
static float *dist; static int32_t *prev; static uint32_t *ep, *mark; static uint32_t epoch, mepoch; static int8_t *pdir; static uint8_t *tgt; static double pres;
static inline int id(int l, int x, int y) { return (l * H + y) * W + x; }
static double segd(double px, double py, double ax, double ay, double bx, double by) {
    double dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy, t = L > 0 ? ((px - ax) * dx + (py - ay) * dy) / L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; return hypot(px - ax - t * dx, py - ay - t * dy); }
static double boxd(double px, double py, double x0, double y0, double x1, double y1) { double dx = fmax(fmax(x0 - px, px - x1), 0), dy = fmax(fmax(y0 - py, py - y1), 0); return hypot(dx, dy); }
typedef void (*cell_fn)(int c, int i, void *u);
static void each(int l, int box, double x0, double y0, double x1, double y1, double r, cell_fn f, int c, void *u) {
    int i0 = (int)ceil((fmin(x0, x1) - r - ox) / h), i1 = (int)floor((fmax(x0, x1) + r - ox) / h), j0 = (int)ceil((fmin(y0, y1) - r - oy) / h), j1 = (int)floor((fmax(y0, y1) + r - oy) / h);
    if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 >= W) i1 = W - 1; if (j1 >= H) j1 = H - 1;
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { double x = ox + i * h, y = oy + j * h, d = box ? boxd(x, y, x0, y0, x1, y1) : segd(x, y, x0, y0, x1, y1); if (d < r - 1e-6 || (r == 0 && d == 0)) f(c, id(l, i, j), u); } }
static void set_owner(int c, int i, void *u) { int n = *(int *)u; int16_t *o = &own[c][i]; *o = (*o == 0 || *o == n) ? n : -1; }
static void set_mult(int c, int i, void *u) { (void)c; float m = *(float *)u; if (m > mult[i]) mult[i] = m; }
static void set_quiet(int c, int i, void *u) { (void)c; (void)u; quiet[i] = 1; }
typedef struct { int *a; int n, cap; } vec_t;
static void push(vec_t *v, int x) { if (v->n == v->cap) { v->cap = v->cap ? 2 * v->cap : 256; v->a = realloc(v->a, v->cap * sizeof(int)); } v->a[v->n++] = x; }
static void stamp(int c, int i, void *u) { (void)c; if (mark[i] != mepoch) { mark[i] = mepoch; push((vec_t *)u, i); } }
/* ---- binary heap */
typedef struct { float f; int i; } hn_t; static hn_t *hp; static int hn, hcap;
static void hpush(float f, int i) { if (hn == hcap) { hcap = hcap ? 2 * hcap : 1 << 20; hp = realloc(hp, hcap * sizeof(hn_t)); } int k = hn++; while (k && hp[(k - 1) / 2].f > f) { hp[k] = hp[(k - 1) / 2]; k = (k - 1) / 2; } hp[k].f = f; hp[k].i = i; }
static hn_t hpop(void) { hn_t r = hp[0], x = hp[--hn]; int k = 0; for (;;) { int c = 2 * k + 1; if (c >= hn) break; if (c + 1 < hn && hp[c + 1].f < hp[c].f) c++; if (hp[c].f >= x.f) break; hp[k] = hp[c]; k = c; } hp[k] = x; return r; }
static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};
static inline int allowed(const net_t *n, int nid, int c, int i) { int o = own[c][i]; return (o == 0 || o == nid) && (!quiet[i] || n->quiet_ok); }
/* one connection: from the marked sources to the nearest target cell; returns the end cell or -1 */
static int search(net_t *n, int nid, const vec_t *src, double tx0, double ty0, double tx1, double ty1) {
    epoch++; hn = 0; int P = W * H; double mlc = fmin(fmin(n->layercost[0], n->layercost[1]), NL > 2 ? n->layercost[2] : 99);
#define HEUR(i) (float)(mlc * ({ int q_ = (i) % P; double dx_ = fmax(fmax(tx0 - q_ % W, q_ % W - tx1), 0), dy_ = fmax(fmax(ty0 - q_ / W, q_ / W - ty1), 0); h * (fmax(dx_, dy_) + .414 * fmin(dx_, dy_)); }))
    for (int k = 0; k < src->n; k++) { int i = src->a[k]; ep[i] = epoch; dist[i] = 0; prev[i] = -1; pdir[i] = -1; hpush(HEUR(i), i); }
    while (hn) {
        hn_t t = hpop(); int i = t.i; if (t.f > dist[i] + HEUR(i) + 1e-4) continue;
        if (tgt[i]) return i;
        int l = i / P, q = i % P, x = q % W, y = q / W;
        for (int d = 0; d < 8; d++) {
            int nx = x + DX[d], ny = y + DY[d]; if (nx < 1 || ny < 1 || nx >= W - 1 || ny >= H - 1) continue;
            double bend = 0; if (pdir[i] >= 0) { int dd = abs(d - pdir[i]); if (dd > 4) dd = 8 - dd; if (dd > 2) continue; bend = dd * .06; }
            int j = id(l, nx, ny); if (!allowed(n, nid, n->cls, j) || n->layercost[l] > 50) continue;
            double len = h * ((d & 1) ? 1.41421 : 1.0), m = mult[j]; if (!n->noisy && m > 1) m = 1 + (m - 1) * .3;
            float c = dist[i] + (float)(len * n->layercost[l] * m * (1 + hist[j]) * (1 + pres * occ[n->cls][j]) + bend);
            if (ep[j] != epoch || c < dist[j] - 1e-6) { ep[j] = epoch; dist[j] = c; prev[j] = i; pdir[j] = d; hpush(c + HEUR(j), j); }
        }
        int vok = n->maxvia > 0; double vocc = 0; for (int z = 0; z < NL && vok; z++) { int j = id(z, x, y); vok = allowed(n, nid, n->via, j); vocc += occ[n->via][j]; }
        for (int z = 0; z < NL && vok; z++) if (z != l) { int j = id(z, x, y);
            if (n->layercost[z] <= 50 && allowed(n, nid, n->cls, j)) {
                float c = dist[i] + (float)(n->viacost * (1 + .3 * (hist[i] + hist[j])) + pres * .5 * vocc * (1 + hist[i] + hist[j]));
                if (ep[j] != epoch || c < dist[j] - 1e-6) { ep[j] = epoch; dist[j] = c; prev[j] = i; pdir[j] = -1; hpush(c + HEUR(j), j); } } }
    }
    return -1;
}
static void unstamp(net_t *n) { for (int c = 0; c < NC; c++) { for (int k = 0; k < n->occ_n[c]; k++) occ[c][n->occ_idx[c][k]]--; free(n->occ_idx[c]); n->occ_idx[c] = NULL; n->occ_n[c] = 0; } }
static void restamp(net_t *n) {
    int P = W * H; for (int c = 0; c < NC; c++) { vec_t v = {0}; mepoch++; double cl = fmax(n->clr, cclr[c]);
        for (int k = 0; k + 1 < n->npath; k++) { int a = n->path[k], b = n->path[k + 1]; if (a < 0 || b < 0) continue; int la = a / P, lb = b / P; a %= P; b %= P;
            double ax = ox + a % W * h, ay = oy + a / W * h, bx = ox + b % W * h, by = oy + b / W * h;
            if (la == lb) each(la, 0, ax, ay, bx, by, n->width / 2 + chw[c] + cl, stamp, c, &v); else for (int l = 0; l < NL; l++) each(l, 0, ax, ay, ax, ay, .225 + chw[c] + (cvia[c] ? fmax(cl, .13) : cl), stamp, c, &v); }
        for (int k = 0; k < v.n; k++) occ[c][v.a[k]]++; n->occ_idx[c] = v.a; n->occ_n[c] = v.n; } }
static void route_net(net_t *n, int nid) {
    unstamp(n); free(n->path); vec_t path = {0}, src = {0}; int done[80] = {1}; n->fail = 0; int P = W * H;
    for (int k = 0; k < n->ncell[0]; k++) push(&src, n->cells[0][k]);
    for (int left = n->ngroup - 1; left > 0; left--) {
        double x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) for (int k = 0; k < n->ncell[g]; k++) { int i = n->cells[g][k], q = i % P; tgt[i] = 1; x0 = fmin(x0, q % W); x1 = fmax(x1, q % W); y0 = fmin(y0, q / W); y1 = fmax(y1, q / W); }
        int e = search(n, nid, &src, x0, y0, x1, y1);
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) for (int k = 0; k < n->ncell[g]; k++) tgt[n->cells[g][k]] = 0;
        if (e < 0) { n->fail++; if (getenv("PROBE") && !n->routed) { n->routed = 1; for (int g = 0; g < n->ngroup; g++) if (n->ncell[g]) { int q = n->cells[g][n->ncell[g] / 2] % P; fprintf(stderr, "STUCK %s group %d %s %.2f %.2f\n", n->name, g, done[g] ? "joined" : "out", ox + q % W * h, oy + q / W * h); } } break; }
        for (int i = e; i >= 0; i = prev[i]) { push(&path, i); push(&src, i); } push(&path, -1);
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) { int hit = 0; for (int k = 0; k < n->ncell[g] && !hit; k++) hit = n->cells[g][k] == e; if (hit) { done[g] = 1; for (int k = 0; k < n->ncell[g]; k++) push(&src, n->cells[g][k]); break; } } }
    free(src.a); n->path = path.a; n->npath = path.n; restamp(n); }
static int conflict(net_t *n, int learn) {                                       /* cells of the path inside another net's clearance */
    int P = W * H, bad = 0;
    for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) continue; int o = occ[n->cls][i] - 1 > 0;   /* own stamp counts once */
        if (k + 1 < n->npath && n->path[k + 1] >= 0 && n->path[k + 1] / P != i / P) for (int z = 0; z < NL; z++) if (occ[n->via][z * P + i % P] > 1) o = 1;
        if (o) { bad++; if (learn) hist[i] += .25f; } } return bad; }
static int total(void) { int s = 0; for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1) s += conflict(&net[k], 0); return s; }
int main(void) {
    char t[32]; if (scanf("%d %d %lf %lf %lf %d %d", &W, &H, &h, &ox, &oy, &NC, &NN) != 7) return 1; N = NL * W * H;
    for (int c = 0; c < NC; c++) { if (scanf("%lf %lf %d", &chw[c], &cclr[c], &cvia[c]) != 3) return 1; own[c] = calloc(N, 2); occ[c] = calloc(N, 1); }
    hist = calloc(N, 4); mult = malloc(N * 4); quiet = calloc(N, 1); dist = malloc(N * 4); prev = malloc(N * 4); ep = calloc(N, 4); mark = calloc(N, 4); pdir = malloc(N); tgt = calloc(N, 1); for (int i = 0; i < N; i++) mult[i] = 1;
    while (scanf("%31s", t) == 1 && strcmp(t, "END")) {
        int l, n, k, box; double x0, y0, x1, y1, r, cl; float m;
        if (!strcmp(t, "O")) { if (scanf("%d %d %d %lf %lf %lf %lf %lf %lf", &l, &n, &box, &x0, &y0, &x1, &y1, &r, &cl) != 9) return 2; for (int c = 0; c < NC; c++) each(l, box, x0, y0, x1, y1, r + chw[c] + (n < 0 ? 0 : fmax(cl, cclr[c])), set_owner, c, &n); }
        else if (!strcmp(t, "K")) { if (scanf("%d %d %d %lf %lf %lf %lf %lf", &l, &k, &box, &x0, &y0, &x1, &y1, &r) != 8) return 2; n = -1; for (int c = 0; c < NC; c++) if (k == 2 || cvia[c] == k) each(l, box, x0, y0, x1, y1, r + chw[c], set_owner, c, &n); }
        else if (!strcmp(t, "V")) { if (scanf("%d %d %lf %lf %lf", &l, &n, &x0, &y0, &r) != 5) return 2; for (int c = 0; c < NC; c++) if (cvia[c]) each(l, 0, x0, y0, x0, y0, r + chw[c], set_owner, c, &n); }   /* vias of one net only */
        else if (!strcmp(t, "M")) { if (scanf("%d %lf %lf %lf %lf %lf %f", &l, &x0, &y0, &x1, &y1, &r, &m) != 7) return 2; each(l, 0, x0, y0, x1, y1, r, set_mult, 0, &m); }
        else if (!strcmp(t, "Q")) { if (scanf("%lf %lf %lf %lf", &x0, &y0, &x1, &y1) != 4) return 2; for (l = 0; l < NL; l++) each(l, 1, x0, y0, x1, y1, 1e-3, set_quiet, 0, NULL); }
        else if (!strcmp(t, "NET")) { if (scanf("%d", &k) != 1) return 2; net_t *q = &net[k]; if (scanf("%31s %d %d %lf %lf %lf %lf %lf %lf %d %d %d %d", q->name, &q->cls, &q->via, &q->width, &q->clr, &q->layercost[0], &q->layercost[1], &q->layercost[2], &q->viacost, &q->maxvia, &q->quiet_ok, &q->noisy, &q->ngroup) != 13) return 2;
            for (int g = 0; g < q->ngroup; g++) { int np; vec_t v = {0}; if (scanf("%d", &np) != 1) return 2; while (np--) { if (scanf("%d %d %lf %lf %lf %lf", &l, &box, &x0, &y0, &x1, &y1) != 6) return 2; mepoch++;
                    if (box) each(l, 1, x0, y0, x1, y1, 1e-3, stamp, 0, &v); else each(l, 0, x0, y0, x1, y1, h * .75, stamp, 0, &v); } q->cells[g] = v.a; q->ncell[g] = v.n; if (!v.n) fprintf(stderr, "no cells: %s group %d\n", q->name, g); } } }
    pres = .6; int best = 1 << 30, stall = 0;
    for (int it = 0; it < ITER; it++) {
        int nr = 0, bad = 0, badnets = 0, fail = 0;
        for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 && (it == 0 || net[k].fail || conflict(&net[k], 0))) { route_net(&net[k], k); nr++; }
        for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1) { int c = conflict(&net[k], 1); bad += c; badnets += c > 0; fail += net[k].fail; }
        fprintf(stderr, "iteration %d rerouted %d conflict nets %d cells %d unreachable %d\n", it, nr, badnets, bad, fail);
        if (!bad) break; if (bad < best) { best = bad; stall = 0; } else stall++; pres = fmin(pres * 1.35, 60); if (stall > STALL) break; }
    { FILE *f = fopen("/tmp/fcm_build/hot.txt", "w"); int P_ = W * H; for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1) { net_t *n = &net[k]; for (int a = 0; a < n->npath; a++) { int i = n->path[a]; if (i >= 0 && occ[n->cls][i] > 1) fprintf(f, "%s %d %.2f %.2f\n", n->name, i / P_, ox + i % P_ % W * h, oy + i % P_ / W * h); } if (n->fail) fprintf(f, "FAIL %s\n", n->name); } fclose(f); }
    if (getenv("PROBE")) return 0;
    pres = 1e4; memset(hist, 0, N * 4);                                         /* tidy up: every net once more, others fixed */
    for (int r = 0; r < 2; r++) for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 && !net[k].fail) {
        net_t *n = &net[k]; int *old = malloc((n->npath + 1) * sizeof(int)), no = n->npath, was = total(); memcpy(old, n->path, no * sizeof(int)); route_net(n, k);
        if (n->fail || total() > was) { unstamp(n); free(n->path); n->path = old; n->npath = no; n->fail = 0; restamp(n); } else free(old); }
    for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1) { net_t *n = &net[k]; int c = conflict(n, 0); if (c || n->fail) { fprintf(stderr, "UNRESOLVED %s conflict %d unreachable %d:", n->name, c, n->fail); for (int a = 0; a < n->npath && c; a++) if (n->path[a] >= 0 && occ[n->cls][n->path[a]] > 1) { int q = n->path[a] % (W * H); fprintf(stderr, " (%.2f %.2f)", ox + q % W * h, oy + q / W * h); break; } fprintf(stderr, "\n"); }
        for (int a = 0; a < n->npath; a++) { int i = n->path[a]; if (i < 0) printf("%d -1 0 0\n", k); else { int q = i % (W * H); printf("%d %d %.4f %.4f\n", k, i / (W * H), ox + q % W * h, oy + q / W * h); } } }
    return 0; }
