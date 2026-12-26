// The merge itself, without anything of the phone in it, so test_align.py can run the same code on the PC.
// p = normal frame (10 bits, black 64), q = darker frame, w = pixels per row, h = 6144 rows. The result goes to p (14 bits).
// Hand movement between the two frames: the picture is split into TX x TY areas. In each area the sums over columns and rows of both frames are compared at
// shifts of up to 64 pixels. One movement and one rotation for the whole picture are made from the areas' results (medians, so
// single wrong areas do not matter). The shift used at a place is always even, so the colour pattern stays the same.
#define H 6144
#define TX 4
#define TY 3
#define S 32                      // largest shift in pairs of pixels
#define LIM 560                   // values above this are not compared, the normal frame is clipped there
#define T0 640                    // from here on the darker frame is mixed in, from T1 on only the darker frame is used
#define T1 896
#define NONE 99.f
struct shift { float x, y, turn; i32 vx, vy; };                    // movement in pairs of pixels in the middle of the picture, turn = change per area, votes = areas with a clear result
static void sums(const u16 *restrict a, u32 w, u32 x0, u32 n, u32 y0, u32 m, i32 mul, i32 *restrict col, i32 *restrict line) {
    for (u32 i = 0; i < n; i++) col[i] = 0;
    for (u32 y = 0; y < m; y++) { const u16 *restrict r = a + (u64)(y0 + y) * w + x0; i32 t = 0;
        for (u32 i = 0; i < n; i++) { i32 v = (r[i] - 64) * mul; v = v > LIM ? LIM : v; col[i] += v; t += v; }
        line[y] = t; }
    for (u32 i = 0; i < n / 2; i++) col[i] = col[2 * i] + col[2 * i + 1];
    for (u32 i = 0; i < m / 2; i++) line[i] = line[2 * i] + line[2 * i + 1];
}
// returns the shift s with a[i] = b[i + s], or NONE if there is no clear result
static float match(const i32 *restrict a, const i32 *restrict b, i32 n, float k) {
    #pragma clang fp reassociate(on)
    float best = 0, zero = 0, all = 0, ee[2 * S + 1]; i32 at = 0, c = n - 2 * S;
    for (i32 s = -S; s <= S; s++) { float t = 0, tt = 0;
        for (i32 i = 0; i < c; i++) { float d = (float)(a[i + S] - b[i + S + s]) * k; t += d; tt += d * d; }
        float e = tt - t * t / (float)c; all += e; ee[s + S] = e; if (s == 0) zero = e; if (s == -S || e < best) { best = e; at = s; } }
    if (!(best < all / (2 * S + 1) * 0.5f)) return NONE;
    if (!at || best > zero * 0.8f) return 0;
    if (at == -S || at == S) return (float)at;
    float l = ee[at + S - 1], u = ee[at + S + 1], g = l + u - 2 * best; return (float)at + (g > 0 ? (l - u) / (2 * g) : 0);      // between two steps: lowest point of a parabola
}
static float median(float *v, i32 n) {
    if (!n) return 0;
    for (i32 i = 1; i < n; i++) { float t = v[i]; i32 j = i; for (; j && v[j - 1] > t; j--) v[j] = v[j - 1]; v[j] = t; }
    return n & 1 ? v[n / 2] : (v[n / 2 - 1] + v[n / 2]) / 2;
}
static void fit(const float *x, const float *y, struct shift *o) {
    float t[TY * 6 + TX * 3]; i32 n = 0; o->turn = 0; o->vx = o->vy = 0;
    for (i32 i = 0; i < TX * TY; i++) { o->vx += x[i] != NONE; o->vy += y[i] != NONE; }
    for (i32 j = 0; j < TY; j++) for (i32 i = 0; i < TX; i++) {                                // a turned picture moves y along the row and x along the column by the same amount
        for (i32 l = i + 1; l < TX; l++) if (y[j * TX + i] != NONE && y[j * TX + l] != NONE) t[n++] = (y[j * TX + l] - y[j * TX + i]) / (float)(l - i);
        for (i32 l = j + 1; l < TY; l++) if (x[j * TX + i] != NONE && x[l * TX + i] != NONE) t[n++] = (x[j * TX + i] - x[l * TX + i]) / (float)(l - j); }
    if (n > 5) o->turn = median(t, n);
    n = 0; for (i32 i = 0; i < TX * TY; i++) if (x[i] != NONE) t[n++] = x[i] + o->turn * ((float)(i / TX) - (TY - 1) / 2.f);
    o->x = n > 1 ? median(t, n) : 0;
    n = 0; for (i32 i = 0; i < TX * TY; i++) if (y[i] != NONE) t[n++] = y[i] - o->turn * ((float)(i % TX) - (TX - 1) / 2.f);
    o->y = n > 1 ? median(t, n) : 0;
}
static void align(const u16 *p, const u16 *q, u32 w, struct shift *o) {
    i32 ca[2048], cb[2048], la[2048], lb[2048]; float sx[TX * TY], sy[TX * TY]; u32 n = (w / TX) & ~1u, m = H / TY;
    for (u32 j = 0; j < TY; j++) for (u32 i = 0; i < TX; i++) {
        sums(p, w, i * n, n, j * m, m, 1, ca, la); sums(q, w, i * n, n, j * m, m, 16, cb, lb);
        sx[j * TX + i] = match(ca, cb, (i32)n / 2, 1.f / (float)m); sy[j * TX + i] = match(la, lb, (i32)m / 2, 1.f / (float)n); }
    fit(sx, sy, o);
}
// shift at area column i, row j (parts are possible), in pixels, even
static inline i32 even(float s) { s = s > S ? S : s < -S ? -S : s; return 2 * (i32)(s + 64.5f) - 128; }
static inline i32 atx(const struct shift *o, float j) { return even(o->x - o->turn * (j - (TY - 1) / 2.f)); }
static inline i32 aty(const struct shift *o, float i) { return even(o->y + o->turn * (i - (TX - 1) / 2.f)); }
static void row(u16 *restrict p, const u16 *restrict q, u32 n, i32 r) {
    for (u32 x = 0; x < n; x++) {
        i32 h = p[x], a = h - 64, b = q[x] >= 1023 ? WHITE - BLACK : ((q[x] - 64) * r) >> 12, w = h - T0;
        w = w < 0 ? 0 : w > T1 - T0 ? T1 - T0 : w; b = b < (a * 3 >> 2) ? a : b;      // much darker than the clipped value: something moved, keep the clipped value
        b = a + (((b - a) * w) >> 8); b = b < -BLACK ? -BLACK : b > WHITE - BLACK ? WHITE - BLACK : b; p[x] = (u16)(b + BLACK);
    }
}
#define SEG 128
static inline const u16 *from(const u16 *q, u32 w, const struct shift *o, u32 x, u32 y) {       // where the 128 pixels at x, y are in the darker frame
    float fx = ((float)x + SEG / 2) * TX / (float)w - .5f, fy = ((float)y + .5f) * TY / H - .5f; i32 X = (i32)x + atx(o, fy), Y = (i32)y + aty(o, fx);
    if (X < 0) X = 0; if (X > (i32)(w - SEG)) X = (i32)(w - SEG); if (Y < (i32)(y & 1)) Y = y & 1; if (Y > H - 2 + (i32)(y & 1)) Y = H - 2 + (y & 1); return q + (u64)Y * w + X;
}
// exposure ratio * 4096 from pixels that are bright, but not clipped, in the normal frame. 0 = too few of them
static i32 ratio(const u16 *p, const u16 *q, u32 w, const struct shift *o, u64 *hn) {
    u64 ha = 0, n = 0; long long hb = 0;
    for (u32 y = 8; y < H; y += 32) for (u32 x = 0; x + SEG <= w; x += SEG) { const u16 *a = p + (u64)y * w + x, *b = from(q, w, o, x, y); u32 s = 0, c = 0; i32 t = 0;
        for (u32 i = 0; i < SEG; i++) { u32 k = a[i] > 300 && a[i] < 800; s += k * (a[i] - 64u); t += (i32)k * (b[i] - 64); c += k; } ha += s; hb += t; n += c; }
    *hn = n; return n > 2000 && hb > 0 ? (i32)((ha << 12) / (u64)hb) : 0;
}
static void blend(u16 *p, const u16 *q, u32 w, const struct shift *o, i32 r) {
    for (u32 y = 0; y < H; y++) for (u32 x = 0; x < w; x += SEG) { u32 X = x + SEG > w ? w - SEG : x; const u16 *s = from(q, w, o, X, y); u32 k = x - X; row(p + (u64)y * w + x, s + k, SEG - k, r); }
}
