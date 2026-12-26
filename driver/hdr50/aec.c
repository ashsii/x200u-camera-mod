// camera.qcom.so: in High Resolution with RAW (Pro photo, property debug.x200u-camera-mod.hdr50 = 1) the second picture
// is taken with 4 stops less exposure. An exposure set for the third request in a row lands in the second picture, because the mode switch reaches the sensor one request late.
typedef unsigned long long u64; typedef unsigned int u32;
struct par { float gain; u32 pad; u64 time; };                   // start of SensorParam: total gain (1 = ISO 50), exposure time in ns
extern int prop(const char *name, int dflt);
extern int alog(int prio, const char *tag, const char *fmt, ...);
extern struct { u64 last; u32 idx; } state;
#define GMIN 1.43f
// VAEStatsProcessor::ExecuteProcessRequest, branch for photo requests: x20 = processor. Remembers the position in a row of requests
__attribute__((used)) void shot(u64 *x) {
    u64 req = *(u64 *)(x[20] + 0x6eb0);
    state.idx = req == state.last + 1 && state.idx < 3 ? state.idx + 1 : 0; state.last = req;
}
// SensorDevice::ExecuteProcessRequest, the exposure for the sensor is filled in at sp + 0x170: x28 = request, x17 = requests since the mode switch was noticed.
// At 1 the driver repeats the exposure of the request before
__attribute__((used)) void sensor(u64 *x) {
    if (state.idx != 2 || x[28] != state.last || prop("debug.x200u-camera-mod.hdr50", 0) != 1) return;
    if (x[17] > 3) {                                              // switching lenses also sends three such requests, but long after a mode switch (measured: 86). In a photo it is 2
        if (prop("debug.x200u-camera-mod.dbg", 0)) alog(4, "hr50", "request %d: no photo, %d requests since the mode switch", (int)x[28], (int)x[17]);
        return;
    }
    struct par *p = (struct par *)(x[31] + 0x170);
    float g = p->gain, gs = g > 64 ? 64 : g, k = 16, f = 1; u64 t = p->time, t1 = t;       // the sensor stops at gain 64 (ISO 3200), the rest is added later
    if (t >= 160000000) { t /= 16; k = 1; }                       // long exposure: shorter time
    float g2 = gs / k; if (g2 < GMIN) { f = g2 / GMIN; g2 = GMIN; if (g2 > gs) { f = 1 / k; g2 = gs; } t = (u64)((float)t * f); }
    p->gain = g2; p->time = t; x[17] = 2;
    if (prop("debug.x200u-camera-mod.dbg", 0)) alog(4, "hr50", "request %d: gain %d/100 -> %d/100, time %d -> %d us", (int)x[28], (int)(g * 100), (int)(g2 * 100), (int)(t1 / 1000), (int)(t / 1000));
}
