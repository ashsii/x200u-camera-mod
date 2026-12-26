// libvivo.vas.adapter.vcf.so, fillCaptureControlInfo: plans the frames of a High Resolution photo. Hook at the ISO check (w6 = ISO, up to 500 stock takes a 50 MP frame, else 12.5 MP).
// debug.x200u-camera-mod.raw50 = 1 (RAW in Pro photo): 50 MP at every ISO. debug.x200u-camera-mod.hdr50 = 1 as well: two 50 MP frames, which aec.c exposes and merge.c merges.
// The driver switches three requests to 50 MP for that. debug.x200u-camera-mod.f = other number of frames, for tests.
typedef unsigned long long u64; typedef unsigned int u32;
extern int prop(const char *name, int dflt);
__attribute__((used)) void plan(u64 *x) {
    if (prop("debug.x200u-camera-mod.raw50", 0) != 1) return;
    x[6] = 0; int n = prop("debug.x200u-camera-mod.hdr50", 0) == 1 ? prop("debug.x200u-camera-mod.f", 2) : 1; if (n < 2 || n > 4) return;
    u32 *p = *(u32 **)(x[31] + 0x2b8); p[0] = n; p[0x54 / 4] = n;                          // frames of the photo, frames of the first batch
    for (int i = 1; i < n; i++) { u32 *f = p + (0x94 + 0x14 * i) / 4; f[0] = f[1] = f[2] = f[3] = 0; f[4] = 1; }   // format, EV, gain, shutter, direction
}
