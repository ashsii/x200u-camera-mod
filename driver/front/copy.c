// libvcf_features.so, CopyNode (AlgoEntrance::processRequest): copies the photo's RAW frame into the app's buffers. Front camera only, all other copies go to vivo's function.
// The front camera's frame is packed RAW10 (format 0x25), the app asks for RAW16 (0x20). vivo's copyBuffer refuses that and the DNG stays empty, so unpack it here.
// Its 50 MP frame (8160x6144) has the colours in groups of 2x2 pixels (quad Bayer: G G R R / G G R R / B B G G / B B G G), but the DNG and the JPG chain expect G R / B G:
//   app buffer 4080 wide: each group is summed. 4 x 10 bits = 12 bits, times 4 so that black is 1024 and white 16368 as in the 14-bit DNGs of the rear cameras
//   app buffer 8160 wide, and the frame itself, from which the JPG is made: sorted into the normal pattern (sort)
#include <arm_neon.h>
#include "../hdr50/buf.h"
extern int copy_orig(struct sp *in, struct sp *out);
extern void *mem_new(u64 n); extern void mem_free(void *p);
extern struct { u64 b; } state;                                  // the 50 MP frame of this photo, bit 0: already sorted
typedef short i16;
static const u8 HI[8] = {0, 1, 2, 3, 5, 6, 7, 8}, LO[8] = {4, 4, 4, 4, 9, 9, 9, 9}; static const signed char SH[8] = {0, -2, -4, -6, 0, -2, -4, -6};
static void unpack(const u8 *p, u16 *q, u32 n) {                 // 5 bytes hold 4 pixels: the upper 8 bits of each, then the lower 2 bits of all four
    uint8x8_t hi = vld1_u8(HI), lo = vld1_u8(LO); int8x8_t sh = vld1_s8(SH); u32 x = 0;
    for (; x + 16 <= n; x += 8, p += 10) { uint8x16_t v = vld1q_u8(p); uint8x8_t l = vand_u8(vshl_u8(vqtbl1_u8(v, lo), sh), vdup_n_u8(3)); vst1q_u16(q + x, vorrq_u16(vshll_n_u8(vqtbl1_u8(v, hi), 2), vmovl_u8(l))); }
    for (; x < n; x++) q[x] = (u16)(p[(x & 3)] << 2 | (p[4] >> (x & 3) * 2 & 3)), p += (x & 3) == 3 ? 5 : 0;
}
static void pack(const u16 *q, u8 *p, u32 n) {                   // the reverse, n is a multiple of 4
    static const u8 ORD[16] = {0, 1, 2, 3, 8, 4, 5, 6, 7, 9, 255, 255, 255, 255, 255, 255}; static const signed char UP[8] = {0, 2, 4, 6, 0, 2, 4, 6};
    uint8x16_t ord = vld1q_u8(ORD); int8x8_t up = vld1_s8(UP); u32 x = 0;
    for (; x + 16 <= n; x += 8, p += 10) { uint16x8_t v = vld1q_u16(q + x); uint8x8_t l = vshl_u8(vmovn_u16(vandq_u16(v, vdupq_n_u16(3))), up); l = vpadd_u8(l, l); l = vpadd_u8(l, l); vst1q_u8(p, vqtbl1q_u8(vcombine_u8(vshrn_n_u16(v, 2), l), ord)); }
    for (; x < n; x += 4, p += 5) { for (int i = 0; i < 4; i++) p[i] = (u8)(q[x + i] >> 2); p[4] = (u8)((q[x] & 3) | (q[x + 1] & 3) << 2 | (q[x + 2] & 3) << 4 | (q[x + 3] & 3) << 6); }
}
#define W 8160
#define H 6144
#define C (W / 4)
#define L (W + 8)                                                // one line with a border of 4 pixels on each side
struct tmp { u16 s[16][L]; i16 r[4][C + 2], b[4][C + 2]; u16 o[L]; u8 pad[64]; };   // rings: 4 cell rows of lines, 4 cell rows of colour differences
#define LINE(k, i) (t->s[((k) & 3) * 4 + (i)] + 4)
static void load(struct tmp *t, const u8 *p, u32 st, int k) {    // a cell is 4x4 pixels. Past the edges the first or last cell is repeated
    int kk = k < 0 ? 0 : k >= H / 4 ? H / 4 - 1 : k;
    for (int i = 0; i < 4; i++) { u16 *q = LINE(k, i); unpack(p + (u64)(kk * 4 + i) * st, q, W); for (int j = 0; j < 4; j++) q[j - 4] = q[j], q[W + j] = q[W - 4 + j]; }
}
// Green for the red (or blue) group of every cell, from the greens left and right (g, h: the lines, a: first column of the group, up and dn: nearest green lines), along
// the direction with less change. Writes it in place and leaves the colour difference (sum over the group) in d.
static void green(u16 *restrict g, u16 *restrict h, const u16 *restrict up, const u16 *restrict dn, i16 *restrict d) {
    for (int c = 0; c < C * 4; c += 4) {
        int l0 = g[c - 1], r0 = g[c + 2], l1 = h[c - 1], r1 = h[c + 2], u0 = up[c], u1 = up[c + 1], d0 = dn[c], d1 = dn[c + 1], a = g[c], b = g[c + 1], e = h[c], f = h[c + 1];
        int gh = (l0 > r0 ? l0 - r0 : r0 - l0) + (l1 > r1 ? l1 - r1 : r1 - l1) + (a > b ? a - b : b - a) + (e > f ? e - f : f - e);
        int gv = (u0 > d0 ? u0 - d0 : d0 - u0) + (u1 > d1 ? u1 - d1 : d1 - u1) + (a > e ? a - e : e - a) + (b > f ? b - f : f - b);
        int wh = gv > 2 * gh + 8 ? 2 : gh > 2 * gv + 8 ? 0 : 1, wv = 2 - wh;                                                    // sums are 6 times the value
        int g0 = ((2 * l0 + r0) * wh + (2 * u0 + d0) * wv + 3) * 10923 >> 16, g1 = ((l0 + 2 * r0) * wh + (2 * u1 + d1) * wv + 3) * 10923 >> 16;
        int g2 = ((2 * l1 + r1) * wh + (u0 + 2 * d0) * wv + 3) * 10923 >> 16, g3 = ((l1 + 2 * r1) * wh + (u1 + 2 * d1) * wv + 3) * 10923 >> 16;
        g[c] = (u16)g0; g[c + 1] = (u16)g1; h[c] = (u16)g2; h[c + 1] = (u16)g3; d[c >> 2] = (i16)(a + b + e + f - g0 - g1 - g2 - g3);
    }
}
static void cells(struct tmp *t, int k) {                        // needs the lines of cell rows k-1, k and k+1
    u16 *a = LINE(k, 0), *b = LINE(k, 1), *c = LINE(k, 2), *d = LINE(k, 3); i16 *r = t->r[k & 3] + 1, *e = t->b[k & 3] + 1;
    green(a + 2, b + 2, LINE(k - 1, 3) + 2, c + 2, r); green(c, d, b, LINE(k + 1, 0), e);
    r[-1] = r[0]; r[C] = r[C - 1]; e[-1] = e[0]; e[C] = e[C - 1];
    for (int i = 0; i < 4; i++) { u16 *q = LINE(k, i); for (int j = 0; j < 4; j++) q[j - 4] = q[j], q[W + j] = q[W - 4 + j]; }
}
// one line: the wanted greens as they are, red or blue = green + colour difference, interpolated between the 4 nearest groups. x: first column (1 red, 0 blue).
// Weights in eighths: v for the cell row in d1 (the rest for d0), first column: m0 for the cell on the left, second column: m1 for the cell on the right
static void colour(const u16 *restrict g, u16 *restrict o, const i16 *restrict d0, const i16 *restrict d1, int x, int v, int m0, int m1) {
    for (int c = 0; c < C; c++) {
        int l = d0[c - 1] * (8 - v) + d1[c - 1] * v, m = d0[c] * (8 - v) + d1[c] * v, n = d0[c + 1] * (8 - v) + d1[c + 1] * v;
        int p = g[c * 4 + x] + ((l * m0 + m * (8 - m0) + 128) >> 8), q = g[c * 4 + x + 2] + ((n * m1 + m * (8 - m1) + 128) >> 8);
        o[c * 4 + 1 - x] = g[c * 4 + 1 - x]; o[c * 4 + 3 - x] = g[c * 4 + 3 - x];
        o[c * 4 + x] = (u16)(p < 0 ? 0 : p > 1023 ? 1023 : p); o[c * 4 + x + 2] = (u16)(q < 0 ? 0 : q > 1023 ? 1023 : q);
    }
}
__attribute__((used)) void sort(u8 *p, u32 st, struct tmp *t) {  // in place: a cell row is written after the lines it needs were read
    load(t, p, st, -1); load(t, p, st, 0); load(t, p, st, 1); 
    cells(t, 0); for (int j = 0; j < C + 2; j++) t->r[3][j] = t->r[0][j], t->b[3][j] = t->b[0][j];
    for (int k = 0; k < H / 4; k++) {
        if (k + 1 < H / 4) { load(t, p, st, k + 2); cells(t, k + 1); } else for (int j = 0; j < C + 2; j++) t->r[(k + 1) & 3][j] = t->r[k & 3][j], t->b[(k + 1) & 3][j] = t->b[k & 3][j];
        const i16 *r0 = t->r[(k - 1) & 3] + 1, *r1 = t->r[k & 3] + 1, *r2 = t->r[(k + 1) & 3] + 1, *b0 = t->b[(k - 1) & 3] + 1, *b1 = t->b[k & 3] + 1, *b2 = t->b[(k + 1) & 3] + 1; u8 *q = p + (u64)(k * 4) * st;
        colour(LINE(k, 0), t->o, r0, r1, 1, 7, 3, 1); pack(t->o, q, W); colour(LINE(k, 1), t->o, b0, b1, 0, 5, 1, 3); pack(t->o, q + st, W);
        colour(LINE(k, 2), t->o, r1, r2, 1, 3, 3, 1); pack(t->o, q + 2 * (u64)st, W); colour(LINE(k, 3), t->o, b1, b2, 0, 1, 1, 3); pack(t->o, q + 3 * (u64)st, W);
    }
}
static void sum(const u8 *p, u32 st, struct tmp *t, u16 *o, u32 so) {
    for (u32 y = 0; y < H / 2; y++, o = (u16 *)((u8 *)o + so)) {
        u16 *restrict a = t->s[0], *restrict b = t->s[1]; unpack(p + (u64)(2 * y) * st, a, W); unpack(p + (u64)(2 * y + 1) * st, b, W);
        for (u32 x = 0; x < W / 2; x++) o[x] = (u16)((a[2 * x] + a[2 * x + 1] + b[2 * x] + b[2 * x + 1]) << 2);
    }
}
static int quad(struct buf *a) {                                 // the size is only known while the buffer is locked
    if (a->v->format(a) != 0x25 || prop("debug.x200u-camera-mod.front", 0) != 1) return 0;
    str s1 = NAME, s2 = NAME; a->v->lock(a, &s1, 0); int r = a->v->stride(a, 0) / 5 * 4 >= W && a->v->rows(a, 0) == H; a->v->unlock(a, &s2, 0); return r;
}
static void sorted(struct buf *a, u8 *p, u32 st) { struct tmp *t = mem_new(sizeof *t); u64 t0 = now_us(); sort(p, st, t); mem_free(t); vlog("x200u-camera-mod: front frame %p sorted in %d us", (void *)a, (int)(now_us() - t0)); }
__attribute__((used)) int copy(struct sp *in, struct sp *out) {
    struct buf *a = in->p, *b = out->p; int q = a && quad(a);
    if (q && (state.b & ~1ull) != (u64)a) state.b = (u64)a;
    if (!a || !b || a == b || a->v->format(a) != 0x25 || b->v->format(b) != 0x20) return copy_orig(in, out);
    str s1 = NAME, s2 = NAME, s3 = NAME, s4 = NAME; int ok = 0; a->v->lock(a, &s1, 0); b->v->lock(b, &s2, 0);
    u8 *p = a->v->addr(a, 0); u16 *o = b->v->addr(b, 0); u32 sa = a->v->stride(a, 0), sb = b->v->stride(b, 0), h = a->v->rows(a, 0), hb = b->v->rows(b, 0), n = sa / 5 * 4;
    if (n > sb / 2) n = sb / 2; if (h > hb) h = hb;
    if (p && o && q && sb < W * 2) {                             // half size. If the frame is already sorted, the app also asked for the full size and drops this one
        if (!(state.b & 1) && hb >= H / 2 && sb >= W) { struct tmp *t = mem_new(sizeof *t); sum(p, sa, t, o, sb); mem_free(t); } ok = 1;
    } else if (p && o) {
        if (q && !(state.b & 1)) { sorted(a, p, sa); state.b |= 1; }
        for (u32 y = 0; y < h; y++) unpack(p + (u64)y * sa, (u16 *)((u8 *)o + (u64)y * sb), n); ok = 1;
    }
    b->v->unlock(b, &s3, 0); a->v->unlock(a, &s4, 0); return ok;
}
__attribute__((used)) void done(u64 *x) {                        // after the last copy of a photo
    (void)x; u64 s = state.b; state.b = 0; struct buf *a = (struct buf *)(s & ~1ull); if (!a || s & 1) return;
    str s1 = NAME, s2 = NAME; a->v->lock(a, &s1, 0); u8 *p = a->v->addr(a, 0); if (p) sorted(a, p, a->v->stride(a, 0)); a->v->unlock(a, &s2, 0);
}
