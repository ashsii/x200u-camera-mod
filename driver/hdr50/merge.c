// libvcf_session.so, ScBufferManager::createRdiMap: all frames of a photo are there and are about to be handed to the photo request.
// Merges the first frame (normal exposure) and the darker one (4 stops less) into the first frame's buffer, as 14 bits: black 1024, white 16368,
// one step of the 10-bit frame is one step of the result. What is clipped in the darker frame too becomes white, whatever the measured ratio is. restore.c turns the buffer back into 10 bits after the app got its copy.
#include "buf.h"
#include "align.h"
__attribute__((used)) void merge(u64 *x) {
    struct sp *v = *(struct sp **)(x[20] + 0x18), *e = *(struct sp **)(x[20] + 0x20); u64 n = e - v;
    if (n < 2 || n > 4 || prop("debug.x200u-camera-mod.hdr50", 0) != 1) return;
    struct buf *f[4]; u16 *d[4]; u32 st = 0, i, ok = 1, lk = 0; i32 m[4]; u64 t0 = now_us();
    for (i = 0; i < n; i++) { f[i] = v[i].p; if (!f[i] || (i && f[i] == f[0])) { ok = 0; break; } str s = NAME; f[i]->v->lock(f[i], &s, 0); lk++;
        d[i] = f[i]->v->addr(f[i], 0); st = f[i]->v->stride(f[i], 0); if (!d[i] || st < 16320 || st > 16384 || f[i]->v->rows(f[i], 0) != 6144) { ok = 0; break; } }
    if (ok && !marked(d[0])) {
        u32 w = st / 2, k = 1;
        for (i = 0; i < n; i++) { u64 s = 0; for (u32 y = 8; y < 6144; y += 32) for (u32 X = 0; X < 8160; X++) s += d[i][(u64)y * w + X]; m[i] = (i32)(s * 1000 / (192 * 8160)) - 64000; if (i > 1 && m[i] < m[k]) k = i; }
        u16 *p = d[0]; const u16 *q = d[k]; u64 hn; struct shift o; align(p, q, w, &o);
        i32 r = ratio(p, q, w, &o, &hn), R = r ? r : 16 << 12; u64 t1 = now_us();
        ok = r ? r > 10 << 12 && r < 26 << 12 : m[0] > 3 * m[k] || m[0] < 2000;
        if (prop("debug.x200u-camera-mod.nomerge", 0)) ok = 0;
        if (ok) { blend(p, q, w, &o, R); mark(p); }
        if (prop("debug.x200u-camera-mod.dbg", 0)) vlog("hr50 merge: frames %d, darker is %d, mean/1000 %d %d, bright pixels %d, ratio/1000 %d, merged %d, us %d + %d, shift x %d to %d (%d areas) y %d to %d (%d)", (int)n, (int)k, m[0], m[k], (int)hn, (int)((u64)r * 1000 >> 12), (int)ok, (int)(t1 - t0), (int)(now_us() - t1),
            atx(&o, 0), atx(&o, TY - 1), o.vx, aty(&o, 0), aty(&o, TX - 1), o.vy);
    }
    while (lk--) { str s = NAME; f[lk]->v->unlock(f[lk], &s, 0); }
}
