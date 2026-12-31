/* Two-layer grid router with negotiated congestion (rip-up and re-route) for the ACwing boards (outer layers of the ESC).
 * A net with the plane flag (GND, VBAT) only has to reach a new via or its own earlier copper: the inner planes do the rest.
 * Reads a problem from stdin (see negotiate.py), writes the routed polylines to stdout.
 * Obstacles are kept exactly: one owner map and one congestion map for every (half width, clearance) class. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXC 16
#define MAXN 400
#ifndef NL
#define NL 4                                                                    /* -DNL=5: 8-layer board, In5.Cu as well */
#endif
//                                                                    /* routing layers: F.Cu, B.Cu, In3.Cu, In4.Cu (the inner ones 2 oz: 0.20 mm gap, 0.15 mm track) */
#define INNER 2
#ifndef EX
#define EX .03
#endif
#define EXTRA(cl) (fmax(.2 - (cl), 0.) + EX)                                  /* wider gap and tracks on the inner layer */
typedef struct { int layer; double x0, y0, x1, y1; } prim_t;                    /* terminal copper: segment or shrunk pad box */
typedef struct { int ngroup; int *cells[260]; int ncell[260]; int cls, via; double width, clr, layercost[NL], viacost; int maxvia, quiet_ok, noisy, plane; char name[32];
                 int *occ_idx[MAXC]; int occ_n[MAXC]; int *path; int npath; int routed, fail; } net_t;
static int W, H, N, NC, NN; static double h, ox, oy; static double chw[MAXC], cclr[MAXC]; static int cvia[MAXC];
static int16_t *own[MAXC]; static uint8_t *occ[MAXC]; static float *hist, *mult; static uint8_t *quiet; static net_t net[MAXN];
static float *dist; static int32_t *prev; static uint32_t *ep, *mark; static uint32_t epoch, mepoch; static int8_t *pdir; static uint8_t *tgt; static double pres; static float hstep = .25f;
static int WX0, WX1, WY0, WY1;                                                  /* search window of the present connection */
static int HC = -1;                                                           /* class of a bare hole on the inner layers */
static double par(const char *n, double v) { const char *s = getenv(n); return s ? atof(s) : v; }
 static uint32_t *vban, vepoch;                                  /* cells too near to an own via for another one */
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
static void ban(const vec_t *p, int from) {                                     /* same-net vias stay 0.56 mm apart, or are the same via */
    int P = W * H, r = (int)(.56 / h); for (int k = from; k + 1 < p->n; k++) { int a = p->a[k], b = p->a[k + 1]; if (a < 0 || b < 0 || a / P == b / P) continue; int x = a % P % W, y = a % P / W;
        for (int j = -r; j <= r; j++) for (int i = -r; i <= r; i++) if ((i || j) && i * i + j * j <= r * r && x + i >= 0 && x + i < W && y + j >= 0 && y + j < H) vban[(y + j) * W + x + i] = vepoch; } }
/* one connection: from the marked sources to the nearest target cell; returns the end cell or -1 */
static int search(net_t *n, int nid, const vec_t *src, double tx0, double ty0, double tx1, double ty1) {
    if (n->plane) tx0 = ty0 = -1e6, tx1 = ty1 = 1e6;
    epoch++; hn = 0; int P = W * H; double mlc = 99; for (int k = 0; k < NL; k++) mlc = fmin(mlc, n->layercost[k]);
#define HEUR(i) (float)(mlc * ({ int q_ = (i) % P; double dx_ = fmax(fmax(tx0 - q_ % W, q_ % W - tx1), 0), dy_ = fmax(fmax(ty0 - q_ / W, q_ / W - ty1), 0); h * (fmax(dx_, dy_) + .414 * fmin(dx_, dy_)); }))
    for (int k = 0; k < src->n; k++) { int i = src->a[k]; ep[i] = epoch; dist[i] = 0; prev[i] = -1; pdir[i] = -1; hpush(HEUR(i), i); }
    while (hn) {
        hn_t t = hpop(); int i = t.i; if (i == N) return N; if (t.f > dist[i] + HEUR(i) + 1e-4) continue;
        if (tgt[i]) return i;
        int l = i / P, q = i % P, x = q % W, y = q / W;
        for (int d = 0; d < 8; d++) {
            int nx = x + DX[d], ny = y + DY[d]; if (nx < WX0 || ny < WY0 || nx > WX1 || ny > WY1) continue;
            double bend = 0; if (pdir[i] >= 0) { int dd = abs(d - pdir[i]); if (dd > 4) dd = 8 - dd; if (dd > 2) continue; bend = dd * .06; }
            int j = id(l, nx, ny); if (!allowed(n, nid, n->cls, j) || n->layercost[l] > 50) continue;
            double len = h * ((d & 1) ? 1.41421 : 1.0), m = mult[j]; if (!n->noisy && m > 1) m = 1 + (m - 1) * .3;
            float c = dist[i] + (float)(len * n->layercost[l] * m * (1 + hist[j]) * (1 + pres * occ[n->cls][j]) + bend);
            if (ep[j] != epoch || c < dist[j] - 1e-6) { ep[j] = epoch; dist[j] = c; prev[j] = i; pdir[j] = d; hpush(c + HEUR(j), j); }
        }
        int ok = n->plane || n->maxvia, oc = 0; double hs = 0;                       /* a via goes through all layers */
        if (vban[q] == vepoch) ok = 0;
        for (int k = 0; k < NL && ok; k++) { int j = id(k, x, y), cv = HC >= 0 && k >= INNER && k != l && !n->plane ? HC : n->via; ok = allowed(n, nid, cv, j); oc += occ[cv][j]; hs += hist[j]; }
        float vc = (float)(n->viacost * (1 + .3 * hs) + pres * .5 * oc * (1 + hs));
        if (n->plane) {                                                             /* virtual target: the plane below a new via */
            if (ok) { float c = dist[i] + vc;
                if (ep[N] != epoch || c < dist[N] - 1e-6) { ep[N] = epoch; dist[N] = c; prev[N] = i; hpush(c, N); } } }
        else if (ok) for (int k = 0; k < NL; k++) { int j = id(k, x, y);
            if (k != l && n->layercost[k] <= 50 && allowed(n, nid, n->cls, j) && (k < INNER || HC < 0 || allowed(n, nid, n->via, j))) {
                float c = dist[i] + vc;
                if (ep[j] != epoch || c < dist[j] - 1e-6) { ep[j] = epoch; dist[j] = c; prev[j] = i; pdir[j] = -1; hpush(c + HEUR(j), j); } } }
    }
    return -1;
}
static void unstamp(net_t *n) { for (int c = 0; c < NC; c++) { for (int k = 0; k < n->occ_n[c]; k++) occ[c][n->occ_idx[c][k]]--; free(n->occ_idx[c]); n->occ_idx[c] = NULL; n->occ_n[c] = 0; } }
static int SYM;                                                                    /* pattern: images turned by 180 degrees (cells RX-x, RY-y) and moved by +-TX cells */
#define RX 360
#define RY 302
#define TX 342
static void restamp(net_t *n) {
    int P = W * H; for (int c = 0; c < NC; c++) { vec_t v = {0}; double cl = fmax(n->clr, cclr[c]); mepoch++;
      for (int im = 0; im < (SYM ? 6 : 1); im++) { if (im && !n->plane && !n->noisy) mepoch++;                                 /* noisy = common line: its image is the same net */ double o = (im >> 1) == 1 ? TX * h : (im >> 1) == 2 ? -TX * h : 0;
        for (int k = 0; k + 1 < n->npath; k++) { int a = n->path[k], b = n->path[k + 1]; if (a < 0 || b < 0) continue; int la = a / P, lb = b / P; a %= P; b %= P;
            double ax = ox + a % W * h, ay = oy + a / W * h, bx = ox + b % W * h, by = oy + b / W * h;
            if (im & 1) { ax = 2 * ox + RX * h - ax; bx = 2 * ox + RX * h - bx; ay = 2 * oy + RY * h - ay; by = 2 * oy + RY * h - by; } ax += o; bx += o;
            if (im && (fmax(ax, bx) < ox - 1 || fmin(ax, bx) > ox + W * h + 1)) continue;
            if (la == lb) each(la, 0, ax, ay, bx, by, n->width / 2 + chw[c] + cl + (la >= INNER ? EXTRA(cl) : 0.), stamp, c, &v); else for (int l = 0; l < NL; l++) { double g = cvia[c] ? fmax(cl, .13) : cl; int bare = HC >= 0 && l >= INNER && l != la && l != lb && !n->plane; if (c == HC && l < INNER) continue; each(l, 0, ax, ay, ax, ay, (bare ? .1 : .225) + chw[c] + g + (l >= INNER ? EXTRA(g) : 0.), stamp, c, &v); } } }
        for (int k = 0; k < v.n; k++) occ[c][v.a[k]]++; n->occ_idx[c] = v.a; n->occ_n[c] = v.n; } }
static void route_plane(net_t *n, int nid);
static int viabad(net_t *n, int q); static int viabad2(net_t *n, int q, int la, int lb);
static void window(net_t *n, int g0, int g1, double mm) {
    int P = W * H, m = (int)(mm / h); WX0 = W; WX1 = 0; WY0 = H; WY1 = 0; for (int g = g0; g < g1; g++) { int a = W, b = 0, c = H, d = 0; for (int k = 0; k < n->ncell[g]; k++) { int q = n->cells[g][k] % P, x = q % W, y = q / W; if (x < a) a = x; if (x > b) b = x; if (y < c) c = y; if (y > d) d = y; }
        if (b - a > 90 && n->ngroup > 2 && g == 0) continue; if (a < WX0) WX0 = a; if (b > WX1) WX1 = b; if (c < WY0) WY0 = c; if (d > WY1) WY1 = d; }          /* a large area does not widen the window */
    WX0 = WX0 - m < 1 ? 1 : WX0 - m; WY0 = WY0 - m < 1 ? 1 : WY0 - m; WX1 = WX1 + m > W - 2 ? W - 2 : WX1 + m; WY1 = WY1 + m > H - 2 ? H - 2 : WY1 + m; }
static void route_net(net_t *n, int nid) {
    if (n->plane) { route_plane(n, nid); return; } window(n, 0, n->ngroup, 2.5);
    unstamp(n); free(n->path); vepoch++; vec_t path = {0}, src = {0}; int done[260] = {1}; n->fail = 0; int P = W * H;
    for (int k = 0; k < n->ncell[0]; k++) push(&src, n->cells[0][k]);
    for (int left = n->ngroup - 1; left > 0; left--) {
        double x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) for (int k = 0; k < n->ncell[g]; k++) { int i = n->cells[g][k], q = i % P; tgt[i] = 1; x0 = fmin(x0, q % W); x1 = fmax(x1, q % W); y0 = fmin(y0, q / W); y1 = fmax(y1, q / W); }
        int e = search(n, nid, &src, x0, y0, x1, y1), was = path.n;
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) for (int k = 0; k < n->ncell[g]; k++) tgt[n->cells[g][k]] = 0;
        if (e < 0) { n->fail++; if (pres < .61) { for (int g = 0; g < n->ngroup; g++) if (!done[g]) { int i = n->cells[g][0], q = i % P; fprintf(stderr, "FAIL %s to (%.2f %.2f) layer %d\n", n->name, ox + q % W * h, oy + q / W * h, i / P); } } break; }
        for (int i = e; i >= 0; i = prev[i]) { push(&path, i); push(&src, i); } push(&path, -1); ban(&path, was);
        for (int g = 0; g < n->ngroup; g++) if (!done[g]) { int hit = 0; for (int k = 0; k < n->ncell[g] && !hit; k++) hit = n->cells[g][k] == e; if (hit) { done[g] = 1; for (int k = 0; k < n->ncell[g]; k++) push(&src, n->cells[g][k]); break; } } }
    free(src.a); n->path = path.a; n->npath = path.n; restamp(n); }
static int *lab, uf[20000];
static int root(int a) { while (uf[a] != a) a = uf[a] = uf[uf[a]]; return a; }
/* connected pieces of a plane net that touch nobody stay as they are; the rest of the path is dropped. lab marks the cells that stay. */
static int term_of(net_t *n, int i) { for (int g = 0; g < n->ngroup; g++) for (int k = 0; k < n->ncell[g]; k++) if (n->cells[g][k] == i) return 1; return 0; }
static void keep_good(net_t *n, vec_t *out) {
    int P = W * H, c = 0; char *bad = calloc(20000, 1);
    for (int pass = 0; pass < 2; pass++) { c = 0; for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) { c++; continue; } if (!pass) { uf[c] = c; } }
        if (!pass) { c = 0; for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) { c++; continue; } if (lab[i]) uf[root(c)] = root(lab[i] - 1); else lab[i] = c + 1; } }
        else for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) { c++; continue; } if (occ[n->cls][i] > 1 || (!term_of(n, i) && !allowed(n, (int)(n - net), n->cls, i)) || (k + 1 < n->npath && n->path[k + 1] >= 0 && n->path[k + 1] / P != i / P && viabad(n, i % P))) bad[root(c)] = 1; } }
    c = 0; for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) { if (!bad[root(c)] && out->n && out->a[out->n - 1] >= 0) push(out, -1); c++; continue; } if (!bad[root(c)]) push(out, i); }
    for (int k = 0; k < n->npath; k++) if (n->path[k] >= 0) lab[n->path[k]] = 0;
    for (int k = 0; k < out->n; k++) if (out->a[k] >= 0) lab[out->a[k]] = 1;
    free(bad); }
static void route_plane(net_t *n, int nid) {                                      /* every group on its own: to a new via or to earlier copper of this net */
    vepoch++; vec_t path = {0}; if (n->npath) keep_good(n, &path); ban(&path, 0); int kept = path.n;
    unstamp(n); free(n->path); n->fail = 0; int P = W * H;
    for (int g = 1; g < n->ngroup; g++) { vec_t src = {0}; int has = 0; for (int k = 0; k < n->ncell[g]; k++) { push(&src, n->cells[g][k]); has |= lab[n->cells[g][k]]; }
        if (has) { free(src.a); continue; }
        for (int k = 0; k < path.n; k++) if (path.a[k] >= 0) tgt[path.a[k]] = 1;
        for (int k = 0; k < n->ncell[0]; k++) tgt[n->cells[0][k]] = 1;
        int was = path.n; window(n, g, g + 1, 2.0);
        int e = search(n, nid, &src, 0, 0, 0, 0), dup = 0;
        for (int k = 0; k < path.n; k++) if (path.a[k] >= 0) tgt[path.a[k]] = 0;
        for (int k = 0; k < n->ncell[0]; k++) tgt[n->cells[0][k]] = 0;
        for (int k = 0; k < src.n && e >= 0; k++) dup |= src.a[k] == e;
        if (e < 0) { n->fail++; if (pres < .61) { int i = n->cells[g][0], q = i % P; fprintf(stderr, "FAIL %s pad (%.2f %.2f) layer %d\n", n->name, ox + q % W * h, oy + q / W * h, i / P); } } else if (!dup) { if (e == N) { int i = prev[N]; push(&path, (i / P == 1 ? 0 : P) + i % P); e = i; } for (int i = e; i >= 0; i = prev[i]) push(&path, i); push(&path, -1); ban(&path, was); }
        free(src.a); }
    for (int k = 0; k < kept; k++) if (path.a[k] >= 0) lab[path.a[k]] = 0;
    n->path = path.a; n->npath = path.n; restamp(n); }
static int viabad2(net_t *n, int q, int la, int lb) { for (int l = 0; l < NL; l++) { int cv = HC >= 0 && l >= INNER && l != la && l != lb && !n->plane ? HC : n->via; if (occ[cv][l * W * H + q] > 1) return 1; } return 0; }
static int viabad(net_t *n, int q) { return viabad2(n, q, -1, -1); }
static uint8_t *term;                                                             /* own terminal cells: always allowed */
static int stat_via(net_t *n, int nid, int q, int la, int lb) { for (int l = 0; l < NL; l++) { int cv = HC >= 0 && l >= INNER && l != la && l != lb && !n->plane ? HC : n->via; if (!allowed(n, nid, cv, l * W * H + q)) return 1; } return 0; }
static int conflict(net_t *n, int learn) {                                       /* cells of the path inside another net's clearance, moving or fixed copper */
    int P = W * H, bad = 0, nid = (int)(n - net); if (!term) term = calloc(N, 1);
    for (int g = 0; g < n->ngroup; g++) for (int k = 0; k < n->ncell[g]; k++) term[n->cells[g][k]] = 1;
    for (int k = 0; k < n->npath; k++) { int i = n->path[k]; if (i < 0) continue; int o = occ[n->cls][i] - 1 > 0 || (!term[i] && !allowed(n, nid, n->cls, i));   /* own stamp counts once */
        if (k + 1 < n->npath && n->path[k + 1] >= 0 && n->path[k + 1] / P != i / P && (viabad2(n, i % P, i / P, n->path[k + 1] / P) || (!term[i] && stat_via(n, nid, i % P, i / P, n->path[k + 1] / P)))) o = 1;
        if (o) { bad++; if (learn) hist[i] += hstep; } }
    for (int g = 0; g < n->ngroup; g++) for (int k = 0; k < n->ncell[g]; k++) term[n->cells[g][k]] = 0; return bad; }
static int total(void) { int s = 0; for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) s += conflict(&net[k], 0); return s; }
/* a stuck corner: forget the history around the conflicts and take out every net that passes there */
static void shake(double rad) {
    int P = W * H, r = (int)(rad / h); uint8_t *hot = calloc(P, 1);
    for (int k = 1; k <= NN; k++) for (int a = 0; a < net[k].npath; a++) { int i = net[k].path[a]; if (i < 0 || occ[net[k].cls][i] < 2) continue; int x = i % P % W, y = i % P / W;
        for (int dy = -r; dy <= r; dy++) for (int dx = -r; dx <= r; dx++) if (x + dx >= 0 && x + dx < W && y + dy >= 0 && y + dy < H) hot[(y + dy) * W + x + dx] = 1; }
    for (int i = 0; i < N; i++) if (hot[i % P]) hist[i] = 0;
    for (int k = 1; k <= NN; k++) { net_t *n = &net[k]; int near = 0; for (int a = 0; a < n->npath && !near; a++) near = n->path[a] >= 0 && hot[n->path[a] % P]; if (near && !n->plane) { unstamp(n); n->npath = 0; n->fail = 1; } }
    free(hot); }
/* the best state so far, by conflicting cells */
static int *bpath[MAXN], bnp[MAXN], bcells = 1 << 30;
static void keep_best(int bad) { if (bad >= bcells) return; bcells = bad; for (int k = 1; k <= NN; k++) { bpath[k] = realloc(bpath[k], (net[k].npath + 1) * sizeof(int)); if (net[k].npath) memcpy(bpath[k], net[k].path, net[k].npath * sizeof(int)); bnp[k] = net[k].npath; } }
static void load_best(void) { for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) { net_t *n = &net[k]; unstamp(n); n->path = realloc(n->path, (bnp[k] + 1) * sizeof(int)); if (bnp[k]) memcpy(n->path, bpath[k], bnp[k] * sizeof(int)); n->npath = bnp[k]; n->fail = 0; restamp(n); } }
int main(void) {
    SYM = getenv("ROUTER_SYM") != NULL;
    char t[32]; if (scanf("%d %d %lf %lf %lf %d %d", &W, &H, &h, &ox, &oy, &NC, &NN) != 7) return 1; N = NL * W * H;
    for (int c = 0; c < NC; c++) { if (scanf("%lf %lf %d", &chw[c], &cclr[c], &cvia[c]) != 3) return 1; if (cvia[c] == 2) { HC = c; cvia[c] = 1; } own[c] = calloc(N, 2); occ[c] = calloc(N, 1); }
    hist = calloc(N, 4); mult = malloc(N * 4); quiet = calloc(N, 1); dist = malloc((N + 1) * 4); prev = malloc((N + 1) * 4); ep = calloc(N + 1, 4); mark = calloc(N, 4); vban = calloc(W * H, 4); lab = calloc(N, 4); pdir = malloc(N); tgt = calloc(N, 1); for (int i = 0; i < N; i++) mult[i] = 1;
    while (scanf("%31s", t) == 1 && strcmp(t, "END")) {
        int l, n, k, box; double x0, y0, x1, y1, r, cl; float m;
        if (!strcmp(t, "O")) { if (scanf("%d %d %d %lf %lf %lf %lf %lf %lf", &l, &n, &box, &x0, &y0, &x1, &y1, &r, &cl) != 9) return 2; for (int c = 0; c < NC; c++) each(l, box, x0, y0, x1, y1, r + chw[c] + (n < 0 ? 0 : fmax(cl, cclr[c])), set_owner, c, &n); }
        else if (!strcmp(t, "K")) { if (scanf("%d %d %d %lf %lf %lf %lf %lf", &l, &k, &box, &x0, &y0, &x1, &y1, &r) != 8) return 2; n = -1; for (int c = 0; c < NC; c++) if (k == 2 || cvia[c] == k) each(l, box, x0, y0, x1, y1, r + chw[c], set_owner, c, &n); }
        else if (!strcmp(t, "V")) { if (scanf("%d %d %lf %lf %lf", &l, &n, &x0, &y0, &r) != 5) return 2; for (int c = 0; c < NC; c++) if (cvia[c]) each(l, 0, x0, y0, x0, y0, r + chw[c], set_owner, c, &n); }   /* vias of one net only */
        else if (!strcmp(t, "M")) { if (scanf("%d %lf %lf %lf %lf %lf %f", &l, &x0, &y0, &x1, &y1, &r, &m) != 7) return 2; each(l, 0, x0, y0, x1, y1, r, set_mult, 0, &m); }
        else if (!strcmp(t, "Q")) { if (scanf("%lf %lf %lf %lf", &x0, &y0, &x1, &y1) != 4) return 2; for (l = 0; l < NL; l++) each(l, 1, x0, y0, x1, y1, 1e-3, set_quiet, 0, NULL); }
        else if (!strcmp(t, "I")) { if (scanf("%d %d %lf %lf", &k, &l, &x0, &y0) != 4) return 2; net_t *q = &net[k]; q->path = realloc(q->path, (q->npath + 1) * sizeof(int)); q->path[q->npath++] = l < 0 ? -1 : id(l, (int)lround((x0 - ox) / h), (int)lround((y0 - oy) / h)); }   /* earlier route */
        else if (!strcmp(t, "NET")) { if (scanf("%d", &k) != 1) return 2; net_t *q = &net[k]; if (scanf("%31s %d %d %lf %lf", q->name, &q->cls, &q->via, &q->width, &q->clr) != 5) return 2; for (int b = 0; b < NL; b++) if (scanf("%lf", &q->layercost[b]) != 1) return 2; if (scanf("%lf %d %d %d %d %d", &q->viacost, &q->maxvia, &q->quiet_ok, &q->noisy, &q->plane, &q->ngroup) != 6) return 2;
            for (int g = 0; g < q->ngroup; g++) { int np; vec_t v = {0}; if (scanf("%d", &np) != 1) return 2; while (np--) { if (scanf("%d %d %lf %lf %lf %lf", &l, &box, &x0, &y0, &x1, &y1) != 6) return 2; mepoch++;
                    if (box) each(l, 1, x0, y0, x1, y1, 1e-3, stamp, 0, &v); else each(l, 0, x0, y0, x1, y1, h * .75, stamp, 0, &v); } q->cells[g] = v.a; q->ncell[g] = v.n; if (!v.n) if (g) fprintf(stderr, "no cells: %s group %d\n", q->name, g); } } }
    for (int k = 1; k <= NN; k++) if (net[k].npath) restamp(&net[k]); else net[k].fail = 1;
    hstep = (float)par("ROUTER_HIST", .25); pres = par("ROUTER_PRES0", .6); int best = 1 << 30, stall = 0, shakes = 0;
    static int ord[MAXN]; for (int k = 1; k <= NN; k++) ord[k] = k; int seed = (int)par("ROUTER_SEED", 0); srand((unsigned)seed);     /* with a seed the order of the nets changes in every pass */
    int itmax = getenv("ROUTER_IT") ? atoi(getenv("ROUTER_IT")) : 200;
    { int un = 0; for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) un += net[k].npath == 0; if (!un) keep_best(total()); }                    /* the state we start from counts too */
    for (int it = 0; it < itmax; it++) {
        int nr = 0, bad = 0, badnets = 0, fail = 0;
        if (seed) for (int k = NN; k > 1; k--) { int j = 1 + rand() % k, x = ord[k]; ord[k] = ord[j]; ord[j] = x; }
        for (int o = 1; o <= NN; o++) { int k = ord[o]; if ((net[k].ngroup > 1 || net[k].plane) && (net[k].fail || conflict(&net[k], 0))) { route_net(&net[k], k); nr++; } }
        for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) { int c = conflict(&net[k], 1); bad += c; badnets += c > 0; fail += net[k].fail; }
        fprintf(stderr, "iteration %d rerouted %d conflict nets %d cells %d unreachable %d\n", it, nr, badnets, bad, fail);
        if (getenv("ROUTER_MAP") && (it == itmax - 1 || it % 20 == 19)) for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) for (int a = 0; a < net[k].npath; a++) { int i = net[k].path[a]; if (i >= 0) fprintf(stderr, "MAP %s %d %.2f %.2f %d\n", net[k].name, i / (W * H), ox + i % (W * H) % W * h, oy + i % (W * H) / W * h, occ[net[k].cls][i] > 1 || (a + 1 < net[k].npath && net[k].path[a + 1] >= 0 && net[k].path[a + 1] / (W * H) != i / (W * H) && viabad(&net[k], i % (W * H)))); }
        if (!fail) keep_best(bad); if (!bad) break; if (bad < best) { best = bad; stall = 0; } else stall++; pres = fmin(pres * par("ROUTER_GROW", 1.35), par("ROUTER_PMAX", 60)); if (stall > 24 && shakes < (int)par("ROUTER_SHAKE", 0)) { shakes++; fprintf(stderr, "shake %d\n", shakes); shake(1.0 + .4 * (shakes % 5)); pres = par("ROUTER_PRES", 6.0); stall = 0; best = 1 << 30; } else if (stall > 70) break; }
    if (bcells < total()) load_best();
    pres = 1e4; memset(hist, 0, N * 4);                                         /* tidy up: every net once more, others fixed */
    for (int r = 0; r < (int)par("ROUTER_TIDY", 2); r++) for (int k = 1; k <= NN; k++) if ((net[k].ngroup > 1 || net[k].plane) && !net[k].fail) {
        net_t *n = &net[k]; int *old = malloc((n->npath + 1) * sizeof(int)), no = n->npath, was = total(); memcpy(old, n->path, no * sizeof(int)); route_net(n, k);
        if (n->fail || total() > was) { unstamp(n); free(n->path); n->path = old; n->npath = no; n->fail = 0; restamp(n); } else free(old); }
    { int cells = 0, fails = 0; for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) { net_t *n = &net[k]; cells += conflict(n, 0); fails += n->fail; int P = W * H;
        for (int a = 0; a < n->npath; a++) { int i = n->path[a]; if (i < 0) continue; int v = a + 1 < n->npath && n->path[a + 1] >= 0 && n->path[a + 1] / P != i / P && viabad2(n, i % P, i / P, n->path[a + 1] / P);
            if (occ[n->cls][i] > 1 || v || (!term_of(n, i) && !allowed(n, k, n->cls, i))) fprintf(stderr, "HOT %s %d %.2f %.2f\n", n->name, i / P, ox + i % P % W * h, oy + i % P / W * h); } }
      fprintf(stderr, "FINAL cells %d fail %d\n", cells, fails); }
    for (int k = 1; k <= NN; k++) if (net[k].ngroup > 1 || net[k].plane) { net_t *n = &net[k]; int c = conflict(n, 0); if (c || n->fail) { fprintf(stderr, "UNRESOLVED %s conflict %d unreachable %d:", n->name, c, n->fail); for (int a = 0; a < n->npath && c; a++) if (n->path[a] >= 0 && occ[n->cls][n->path[a]] > 1) { int q = n->path[a] % (W * H); fprintf(stderr, " (%.2f %.2f)", ox + q % W * h, oy + q / W * h); break; } fprintf(stderr, "\n"); }
        for (int a = 0; a < n->npath; a++) { int i = n->path[a]; if (i < 0) printf("%d -1 0 0\n", k); else { int q = i % (W * H); printf("%d %d %.4f %.4f\n", k, i / (W * H), ox + q % W * h, oy + q / W * h); } } }
    return 0; }
