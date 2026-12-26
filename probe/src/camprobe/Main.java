package camprobe;

import android.content.Context;
import android.content.ContextWrapper;
import android.hardware.camera2.*;
import android.hardware.camera2.params.*;
import android.media.Image;
import android.media.ImageReader;
import android.os.*;
import android.util.Range;
import java.io.*;
import java.lang.reflect.Method;
import java.nio.*;
import java.util.*;

/** Test tool, run as shell with app_process: forces one sensor mode, saves the middle of a RAW frame and prints pixel statistics. */
public final class Main {
    static final Object lock = new Object();
    static CameraDevice dev; static CameraCaptureSession ses; static String err; static int seen, got, res, yuv, fails;

    static final class Shell extends ContextWrapper {
        Shell(Context c) { super(c); }
        @Override public Context getApplicationContext() { return this; }
        @Override public String getPackageName() { return "com.android.shell"; }
        @Override public String getOpPackageName() { return "com.android.shell"; }
        @Override public android.content.AttributionSource getAttributionSource() { return new android.content.AttributionSource.Builder(android.os.Process.myUid()).setPackageName("com.android.shell").build(); }
        @Override public int getDeviceId() { return 0; }
    }

    static <T> CaptureRequest.Key<T> rk(String n, Class<T> c) { return new CaptureRequest.Key<>(n, c); }
    static <T> T val(CaptureResult r, String n, Class<T> c) { try { return r.get(new CaptureResult.Key<>(n, c)); } catch (Throwable t) { return null; } }

    /** The settings provider refuses a process that is not a registered app, so hand it over directly (as adb's own tools do). */
    static void settings() throws Exception {
        Object am = Class.forName("android.app.ActivityManager").getMethod("getService").invoke(null);
        for (Method m : am.getClass().getMethods()) if (m.getName().equals("getContentProviderExternal")) {
            Object holder = m.invoke(am, "settings", 0, Class.forName("android.os.Binder").getConstructor().newInstance(), null);
            Object prov = holder.getClass().getField("provider").get(holder);
            for (String c : new String[]{"Global", "Secure", "System"}) {
                java.lang.reflect.Field f = Class.forName("android.provider.Settings$" + c).getDeclaredField("sProviderHolder"); f.setAccessible(true);
                Object ph = f.get(null); java.lang.reflect.Field g = ph.getClass().getDeclaredField("mContentProvider"); g.setAccessible(true); g.set(ph, prov);
            }
            return;
        }
    }

    public static void main(String[] a) throws Exception {
        Map<String, String> o = new HashMap<>();
        for (String s : a) { int i = s.indexOf('='); if (i > 0) o.put(s.substring(0, i), s.substring(i + 1)); }
        final String cam = o.getOrDefault("cam", "4"), out = o.getOrDefault("out", "/data/local/tmp/camprobe/frame");
        final int row = Integer.parseInt(o.getOrDefault("row", "-1")), w = Integer.parseInt(o.getOrDefault("w", "8192")), h = Integer.parseInt(o.getOrDefault("h", "6144"));
        final String[] isos = o.getOrDefault("iso", "400").split("/"); final int iso = Integer.parseInt(isos[0]), frames = Integer.parseInt(o.getOrDefault("frames", "1")), skip = Integer.parseInt(o.getOrDefault("skip", "6"));
        final int crop = Integer.parseInt(o.getOrDefault("crop", "2048")), wait = Integer.parseInt(o.getOrDefault("wait", "8000"));
        final int cx = Integer.parseInt(o.getOrDefault("cx", "-1")), cy = Integer.parseInt(o.getOrDefault("cy", "-1"));
        final long exp = (long) (Double.parseDouble(o.getOrDefault("ms", "20")) * 1e6);
        Looper.prepareMainLooper();
        Context sys = android.app.ActivityThread.systemMain().getSystemContext();
        Context base = sys.createPackageContext("com.android.shell", 0), ctx = new Shell(base);
        java.lang.reflect.Field at = Class.forName("android.app.ContextImpl").getDeclaredField("mAttributionSource");
        at.setAccessible(true); at.set(base, ctx.getAttributionSource()); at.set(sys, ctx.getAttributionSource());
        Object app = Class.forName("android.app.ActivityThread").getMethod("currentApplication").invoke(null);
        java.lang.reflect.Field mb = ContextWrapper.class.getDeclaredField("mBase"); mb.setAccessible(true);
        if (app != null) at.set(mb.get(app), ctx.getAttributionSource());
        settings();
        Class<?> api = Class.forName("android.hardware.vivocamera.VivoCameraManager");
        Object gate = api.getMethod("getInstance").invoke(null);
        Method get = api.getMethod("getInfo", int.class), set = api.getMethod("setValue", int.class, int.class);
        int old = (Integer) get.invoke(gate, 40);
        System.out.println("uid " + android.os.Process.myUid() + " key40 was " + old);
        set.invoke(gate, 40, 1);
        Thread restore = new Thread(() -> { try { set.invoke(gate, 40, old); Thread.sleep(150); System.out.println("key40 restored to " + get.invoke(gate, 40)); } catch (Exception e) { System.out.println("restore failed " + e); } });
        Runtime.getRuntime().addShutdownHook(restore);
        Thread.sleep(100);
        HandlerThread t = new HandlerThread("cb"); t.start(); final Handler hd = new Handler(t.getLooper());
        try {
            CameraManager m = new CameraManager(ctx);
            for (int i = 0; i < 50; i++) try { m.getCameraCharacteristics(cam); if (i > 0) { System.out.println("camera service was down, waited " + i * 400 + " ms"); Thread.sleep(1500); } break; } catch (IllegalArgumentException e) { Thread.sleep(400); }
            ImageReader rd = ImageReader.newInstance(w, h, 32, 4, 0L);
            rd.setOnImageAvailableListener(r -> {
                Image i = r.acquireNextImage(); if (i == null) return;
                try { if (++seen > skip && got < frames) { save(i, out + (frames > 1 ? "_" + got : ""), crop, cx, cy); got++; synchronized (lock) { lock.notifyAll(); } } }
                catch (Throwable e) { err = "save " + e; } finally { i.close(); }
            }, hd);
            final int yw = Integer.parseInt(o.getOrDefault("yw", "1920")), yh = Integer.parseInt(o.getOrDefault("yh", "1080"));
            ImageReader yr = yw > 0 ? ImageReader.newInstance(yw, yh, 35, 4) : null;
            HandlerThread t2 = new HandlerThread("yuv"); t2.start();
            if (yr != null) yr.setOnImageAvailableListener(r -> { Image i = r.acquireNextImage(); if (i != null) { yuv++; i.close(); } }, new Handler(t2.getLooper()));
            m.openCamera(cam, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice d) { synchronized (lock) { dev = d; lock.notifyAll(); } }
                @Override public void onDisconnected(CameraDevice d) { synchronized (lock) { err = "disconnected"; lock.notifyAll(); } }
                @Override public void onError(CameraDevice d, int e) { synchronized (lock) { err = "device error " + e; lock.notifyAll(); } }
            }, hd);
            synchronized (lock) { if (dev == null && err == null) lock.wait(5000); }
            if (dev == null) throw new IllegalStateException("open: " + err);
            CaptureRequest.Builder b = dev.createCaptureRequest(1), sb = dev.createCaptureRequest(1);
            b.addTarget(rd.getSurface()); if (yr != null && !"0".equals(o.get("yuvon"))) b.addTarget(yr.getSurface());
            b.set(rk("android.control.aeMode", Integer.class), 0);
            b.set(rk("android.sensor.sensitivity", Integer.class), iso);
            b.set(rk("android.sensor.exposureTime", Long.class), exp);
            b.set(rk("android.sensor.frameDuration", Long.class), (long) Math.max(exp, 1e6 * Double.parseDouble(o.getOrDefault("fd", "33.333333"))));
            if (o.get("fd") != null) { int f = (int) Math.max(1, Math.floor(1000 / Double.parseDouble(o.get("fd")))); for (CaptureRequest.Builder q : new CaptureRequest.Builder[]{b, sb}) q.set((CaptureRequest.Key<Range<Integer>>) CaptureRequest.class.getField("CONTROL_AE_TARGET_FPS_RANGE").get(null), new Range<Integer>(f, f)); }
            if (row >= 0) { b.set(rk("vivo.control.forceSensorMode", int[].class), new int[]{row}); sb.set(rk("vivo.control.forceSensorMode", int[].class), new int[]{row}); }
            List<String> ks = new ArrayList<>();
            if ("1".equals(o.get("dcg"))) ks.addAll(Arrays.asList("org.codeaurora.qcamera3.sessionParameters.EnableSHDR=1", "org.codeaurora.qcamera3.sessionParameters.EnableHDRDCGMode=2", "vivo.control.EnableDCGHDR=1"));
            if (o.get("keys") != null) ks.addAll(Arrays.asList(o.get("keys").split(",")));
            for (String k : ks) { int e = k.indexOf('='); int[] v = {Integer.parseInt(k.substring(e + 1))}; b.set(rk(k.substring(0, e), int[].class), v); sb.set(rk(k.substring(0, e), int[].class), v); }
            SessionConfiguration sc = new SessionConfiguration(0, yr == null ? Collections.singletonList(new OutputConfiguration(rd.getSurface())) : Arrays.asList(new OutputConfiguration(yr.getSurface()), new OutputConfiguration(rd.getSurface())), r -> hd.post(r),
                new CameraCaptureSession.StateCallback() {
                    @Override public void onConfigured(CameraCaptureSession s) { synchronized (lock) { ses = s; lock.notifyAll(); } }
                    @Override public void onConfigureFailed(CameraCaptureSession s) { synchronized (lock) { err = "configure failed"; lock.notifyAll(); } }
                });
            sc.setSessionParameters(sb.build());
            dev.createCaptureSession(sc);
            synchronized (lock) { if (ses == null && err == null) lock.wait(8000); }
            if (ses == null) throw new IllegalStateException("session: " + err);
            long t0 = System.currentTimeMillis();
            List<CaptureRequest> burst = new ArrayList<>();
            for (String q : isos) { b.set(rk("android.sensor.sensitivity", Integer.class), Integer.parseInt(q)); burst.add(b.build()); }
            ses.setRepeatingBurst(burst, new CameraCaptureSession.CaptureCallback() {
                @Override public void onCaptureCompleted(CameraCaptureSession s, CaptureRequest q, TotalCaptureResult r) {
                    Integer rs = val(r, "android.sensor.sensitivity", Integer.class); Long ts = val(r, "android.sensor.timestamp", Long.class); if (rs != null && ts != null) System.out.println("ts " + ts + " iso " + rs);
                    if (++res == 4) System.out.println("result iso=" + val(r, "android.sensor.sensitivity", Integer.class) + " exp=" + val(r, "android.sensor.exposureTime", Long.class)
                        + " frame=" + val(r, "android.sensor.frameDuration", Long.class) + " white=" + val(r, "android.sensor.dynamicWhiteLevel", Integer.class)
                        + " black=" + Arrays.toString(val(r, "android.sensor.dynamicBlackLevel", float[].class)) + " mode=" + val(r, "vivo.feedback.sensorMode", Integer.class));
                }
                @Override public void onCaptureFailed(CameraCaptureSession s, CaptureRequest q, CaptureFailure f) { System.out.println("failed frame " + f.getFrameNumber()); if (++fails >= 2) synchronized (lock) { err = "frames fail"; lock.notifyAll(); } }
            }, hd);
            synchronized (lock) { long end = System.currentTimeMillis() + wait; while (got < frames && err == null && System.currentTimeMillis() < end) lock.wait(200); }
            System.out.println("frames " + seen + " preview " + yuv + " results " + res + " saved " + got + " in " + (System.currentTimeMillis() - t0) + " ms, error " + err);
            if (err == null) Thread.sleep(300);
            try { ses.stopRepeating(); Thread.sleep(500); } catch (Throwable e) { System.out.println("stop: " + e); }
        } catch (Throwable e) { System.out.println("FAILED " + e); e.printStackTrace(System.out); }
        finally { if (dev != null) dev.close(); Thread.sleep(300); }
        System.exit(0);
    }

    static void save(Image i, String out, int crop, int cx, int cy) throws IOException {
        Image.Plane p = i.getPlanes()[0]; int st = p.getRowStride(), w = i.getWidth(), h = i.getHeight();
        ByteBuffer b = p.getBuffer().order(ByteOrder.LITTLE_ENDIAN);
        int[] hist = new int[65536]; int max = 0, min = 65535; long sum = 0, n = 0; int[] mod = new int[16];
        for (int y = 0; y < h; y += 7) for (int x = y % 2; x < w; x += 5) { int v = b.getShort(y * st + x * 2) & 65535; hist[v]++; sum += v; n++; mod[v & 15]++; if (v > max) max = v; if (v < min) min = v; }
        int codes = 0; for (int v : hist) if (v > 0) codes++;
        System.out.println("image ts " + i.getTimestamp() + " " + w + "x" + h + " stride " + st + " min " + min + " max " + max + " mean " + sum / n + " codes " + codes + " low4 " + Arrays.toString(mod));
        int cw = Math.min(crop, w), ch = Math.min(crop, h), x0 = (cx < 0 ? (w - cw) / 2 : cx) & ~3, y0 = (cy < 0 ? (h - ch) / 2 : cy) & ~3;
        new File(out).getParentFile().mkdirs();
        try (FileOutputStream f = new FileOutputStream(out + "_" + cw + "x" + ch + ".raw")) {
            byte[] l = new byte[cw * 2];
            for (int y = 0; y < ch; y++) { b.position((y0 + y) * st + x0 * 2); b.get(l); f.write(l); }
        }
    }
}
