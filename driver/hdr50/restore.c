// libvcf_features.so, CopyNode (AlgoEntrance::processRequest): copies the photo's RAW frame into the app's buffers. When the frame was merged by merge.c,
// it is turned back into 10 bits after the last copy, because the JPG is made from it.
#include "buf.h"
extern struct { struct buf *b; } state;
extern int copy_orig(struct sp *in, struct sp *out);
__attribute__((used)) int copy(struct sp *in, struct sp *out) { if (in->p) state.b = in->p; return copy_orig(in, out); }
static inline u64 now(void) { return now_us(); }
static void row(u16 *p, u32 n) { for (u32 x = 0; x < n; x++) { i32 v = (p[x] & 0x3fff) - BLACK + 64; p[x] = (u16)(v < 0 ? 0 : v > 1023 ? 1023 : v); } }
__attribute__((used)) void restore(u64 *x) {
    (void)x; struct buf *a = state.b; state.b = 0; if (!a) return;           // no look at hdr50: the marker decides, also when the app changed mode meanwhile
    str s1 = NAME, s2 = NAME; u64 t0 = now(); a->v->lock(a, &s1, 0);
    u16 *p = a->v->addr(a, 0); u32 st = a->v->stride(a, 0), rows = a->v->rows(a, 0);
    if (p && st >= 16320 && st <= 16384 && rows == 6144 && marked(p)) { for (u32 y = 0; y < rows; y++) row(p + (u64)y * (st / 2), st / 2); if (prop("debug.x200u-camera-mod.dbg", 0)) vlog("hr50 merge: restored, us %d", (int)(now() - t0)); }
    a->v->unlock(a, &s2, 0);
}
