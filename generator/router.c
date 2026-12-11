// Dijkstra grid router: 2 layers, 8 directions, turn + via penalties.
// state = ((layer*H + y)*W + x)*8 + dir
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1};
static const int DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};

typedef struct { uint32_t d; uint32_t s; } item;
static item *hp; static long hn, hcap;
static void push(uint32_t d, uint32_t s) {
    if (hn >= hcap) { hcap = hcap ? hcap * 2 : 1 << 20; hp = realloc(hp, hcap * sizeof(item)); }
    long i = hn++;
    while (i > 0) { long p = (i - 1) / 2; if (hp[p].d <= d) break; hp[i] = hp[p]; i = p; }
    hp[i].d = d; hp[i].s = s;
}
static item pop(void) {
    item top = hp[0], last = hp[--hn];
    long i = 0;
    for (;;) { long c = 2 * i + 1; if (c >= hn) break;
        if (c + 1 < hn && hp[c + 1].d < hp[c].d) c++;
        if (hp[c].d >= last.d) break; hp[i] = hp[c]; i = c; }
    hp[i] = last; return top;
}

// blocked: 2*W*H (layer-major), viablk: W*H, src/dst: 2*W*H masks.
// path out: list of cell indices (layer*W*H + y*W + x) from dst back to src. returns length or -1
int route(const uint8_t *blocked, const uint8_t *viablk, const uint8_t *src, const uint8_t *dst,
          int W, int H, int via_cost, int turn45, int turn90, int pref, int *path, int maxlen) {
    long N = 2L * W * H, S = N * 8;
    uint32_t *dist = malloc(S * sizeof(uint32_t));
    uint32_t *prev = malloc(S * sizeof(uint32_t));
    memset(dist, 0xff, S * sizeof(uint32_t));
    hn = 0;
    for (long c = 0; c < N; c++) if (src[c]) for (int d = 0; d < 8; d++) {
        dist[c * 8 + d] = 0; prev[c * 8 + d] = 0xffffffff; push(0, c * 8 + d); }
    long found = -1;
    while (hn) {
        item it = pop();
        if (it.d != dist[it.s]) continue;
        long c = it.s / 8; int dir = it.s % 8;
        if (dst[c] && !src[c]) { found = it.s; break; }
        int L = c / ((long)W * H); long r = c % ((long)W * H); int y = r / W, x = r % W;
        for (int nd = 0; nd < 8; nd++) {
            int nx = x + DX[nd], ny = y + DY[nd];
            if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
            long nc = (long)L * W * H + (long)ny * W + nx;
            if (blocked[nc] && !dst[nc] && !src[nc]) continue;
            if (nd & 1) { // diagonal: no corner cutting
                long a = (long)L * W * H + (long)y * W + nx, b = (long)L * W * H + (long)ny * W + x;
                if ((blocked[a] && !dst[a] && !src[a]) || (blocked[b] && !dst[b] && !src[b])) continue; }
            int diff = abs(nd - dir); if (diff > 4) diff = 8 - diff;
            uint32_t cost = (nd & 1) ? 14 + pref / 3 : 10;
            if (L == 0 && (nd == 2 || nd == 6)) cost += pref;
            if (L == 1 && (nd == 0 || nd == 4)) cost += pref;
            if (!src[c]) cost += diff == 0 ? 0 : diff == 1 ? turn45 : diff == 2 ? turn90 : 1000;
            uint32_t ndist = it.d + cost; long ns = nc * 8 + nd;
            if (ndist < dist[ns]) { dist[ns] = ndist; prev[ns] = it.s; push(ndist, ns); }
        }
        if (!viablk[r]) { // layer change
            long nc = (long)(1 - L) * W * H + r;
            if (!blocked[nc] || dst[nc] || src[nc]) {
                uint32_t ndist = it.d + via_cost; long ns = nc * 8 + dir;
                if (ndist < dist[ns]) { dist[ns] = ndist; prev[ns] = it.s; push(ndist, ns); }
            }
        }
    }
    int n = -1;
    if (found >= 0) {
        n = 0; uint32_t s = found;
        while (s != 0xffffffff && n < maxlen) { path[n++] = s / 8; s = prev[s]; }
    }
    free(dist); free(prev);
    return n;
}
