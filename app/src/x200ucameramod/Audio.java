package x200ucameramod;

import android.app.ActivityThread;
import android.media.AudioManager;
import android.util.Log;
import android.view.View;
import com.android.camera.advanced.ui.moduleui.customview.AudioLevelView;
import com.android.camera.setting.api.ISettingManager;
import com.android.camera.ui.settingsui.b0;
import java.io.File;
import java.io.FileOutputStream;

/**
 * x200u-camera-mod: sound of Pro video. Page: AudioPage.java, opened from a row on the Pro features page.
 *
 * Level: the app sends its "Audio level" bar (0 to 100) to the phone when a recording starts. Locked, it sends the level set here and the bar no longer moves.
 *
 * Wind noise reduction and EQ are done by the phone's own recording software (NXP LVACFS in audioserver). It reads a text file when its recording mode changes (reload()).
 * The app may not write there, so it writes the wanted values to files/x200u_audio/params; driver/audio/audio.sh (root) copies them into that file.
 */
public final class Audio {
    private static final String TAG = "x200u-camera-mod", LEVEL_KEY = "pref_audio_level_adjust_volume";
    static final String TITLE = "Audio";
    static final int BANDS = 5, MAX = 12;                                            // dB up or down
    static final int[] FREQ = {200, 500, 1200, 3000, 6000};
    static final String[] NAMES = {"Bass", "Low mid", "Mid", "Presence", "Treble"};
    // LVACFS numbers: filter type 4 low shelf, 3 bell, 5 high shelf; gain in 1/512 dB; QFactor = 200 * Q, not used by the shelves (all measured).
    // SLOT: the five bands that vivo leaves unused in the Pro video file.
    private static final int[] SLOT = {7, 0, 5, 8, 9}, TYPE = {4, 3, 3, 3, 5};
    private static final double Q = 1;
    private static final int STOCK_GAIN = 16;                                        // dB after the EQ, before the compressor
    private static volatile boolean loaded;
    private static volatile boolean moved;                                           // the level was changed on our page, the bar does not know yet

    private static String get(String k, String d) { try { return Iq.store().getString(k, d); } catch (Throwable t) { Log.w(TAG, "audio load", t); return d; } }
    private static void put(String k, String v) { try { Iq.store().edit().putString(k, v).apply(); } catch (Throwable t) { Log.w(TAG, "audio save", t); } }
    private static int number(String s, int lo, int hi, int d) { try { return Math.max(lo, Math.min(hi, Integer.parseInt(s.trim()))); } catch (RuntimeException e) { return d; } }

    // level
    static boolean locked() { return "1".equals(get("audioLock", "0")); }
    static void lock(boolean on) { int now = level(); put("audioLevel", "" + now); put("audioLock", on ? "1" : "0"); if (!on) toApp(now); moved = true; Log.i(TAG, "audio lock " + on + ", level " + now); }
    /** Locked: the level set here. Otherwise the app's own. */
    static int level() {
        if (locked()) return number(get("audioLevel", "100"), 0, 100, 100);
        try { ISettingManager m = Iq.manager(); if (m != null) return number(m.getSettingValueFromKey(LEVEL_KEY), 0, 100, 100); } catch (Throwable t) { Log.w(TAG, "audio level", t); }
        return 100;
    }
    static void level(int v) { put("audioLevel", "" + v); if (!locked()) toApp(v); moved = true; }
    private static void toApp(int v) { try { ISettingManager m = Iq.manager(); if (m != null) m.changeSetting(LEVEL_KEY, "" + v); } catch (Throwable t) { Log.w(TAG, "audio level", t); } }

    /** The app sends a level to the phone. */
    public static int send(int v) { int s = locked() ? level() : v; Log.i(TAG, "audio level " + s + (locked() ? " (locked)" : "")); return s; }
    /** The bar was touched and shows its level for some seconds. */
    public static void show(AudioLevelView v) { try { if (locked() || moved) { moved = false; v.setCurrentVolume(level()); } } catch (Throwable t) { Log.w(TAG, "audio bar", t); } }
    /** A finger moves on the bar. True: ignore it. */
    public static boolean fixed() { return locked(); }

    // wind and EQ
    static boolean wind() { return !"0".equals(get("wind", "1")); }
    static void wind(boolean on) { put("wind", on ? "1" : "0"); write(); }
    static boolean eq() { return "1".equals(get("eqOn", "0")); }
    static void eq(boolean on) { put("eqOn", on ? "1" : "0"); write(); }
    static int[] gains() {
        int[] g = new int[BANDS]; String[] s = get("eq", "").split(",");
        for (int i = 0; i < BANDS && i < s.length; i++) g[i] = number(s[i], -MAX, MAX, 0);
        return g;
    }
    static void gains(int[] g) { StringBuilder b = new StringBuilder(); for (int v : g) b.append(b.length() == 0 ? "" : ",").append(v); put("eq", b.toString()); write(); }

    /**
     * The frequency to write into the file. A shelf there is a first-order filter that always has its pole at the given frequency, so a boost would reach much
     * further than a cut. Shifted by half the gain, both have half their effect at FREQ.
     */
    private static double file(int i, int g) { return TYPE[i] == 3 ? FREQ[i] : FREQ[i] * Math.pow(10, (TYPE[i] == 4 ? -g : g) / 40.0); }

    /** What the EQ does at a frequency, in dB: the filters of the phone's recording software at 48 kHz, compared with recordings (WORKLOG, Audio page). */
    static double curve(int[] g, double hz) {
        double sum = 0;
        for (int i = 0; i < BANDS; i++) {
            if (g[i] == 0) continue;
            double a = Math.pow(10, g[i] / 40.0), x = Math.tan(Math.PI * hz / 48000) / Math.tan(Math.PI * file(i, g[i]) / 48000), y = x * x, v = a * a * a * a, n, d;
            if (TYPE[i] == 4) { n = y + v; d = y + 1; }
            else if (TYPE[i] == 5) { n = 1 + v * y; d = 1 + y; }
            else { double e = (1 - y) * (1 - y); n = e + y * a * a / (Q * Q); d = e + y / (a * a * Q * Q); }
            sum += 10 * Math.log10(n / d);
        }
        return sum;
    }

    /** How many dB the total volume goes down: the highest point of the curve, rounded up. Nothing gets louder than without EQ, so the EQ alone cannot cause clipping. */
    static int cut(int[] g) {
        double top = 0;
        for (int i = 0; i <= 300; i++) top = Math.max(top, curve(g, 20 * Math.pow(1000, i / 300.0)));
        return (int) Math.ceil(top - 0.05);
    }

    /** The lines that replace those in the phone's file. Empty: everything as on stock. */
    static String params(boolean wind, boolean eq, int[] g) {
        StringBuilder b = new StringBuilder();
        if (!wind) b.append("LVAC_LVAC_WNS_OperatingMode 0\n");
        if (!eq) return b.toString();
        for (int i = 0; i < BANDS; i++) {
            String n = "LVAC_LVEQNB_BandDefinition_LVEQNB_BAND_" + SLOT[i] + "_";
            b.append(n).append("OperatingMode 1\n").append(n).append("FilterType ").append(TYPE[i]).append('\n').append(n).append("Gain ").append(g[i] * 512).append('\n')
                .append(n).append("Frequency ").append(Math.round(file(i, g[i]))).append('\n').append(n).append("QFactor ").append(Math.round(200 * Q)).append('\n');
        }
        return b.append("LVAC_LVAC_OutputGain_Gain ").append(STOCK_GAIN - cut(g)).append('\n').toString();
    }

    /**
     * The recording software keeps its values as long as its mode stays the same, also over several recordings. Another mode for a moment makes the next
     * recording read the file again: the app itself sends mode 7 (Pro video) when a recording starts.
     */
    private static void reload() {
        new Thread(() -> {
            try {
                AudioManager a = (AudioManager) ActivityThread.currentApplication().getSystemService("audio");
                a.setParameters("nxplvfs_record_type=4"); a.setParameters("nxplvfs_record_type=-1");
            } catch (Throwable t) { Log.w(TAG, "audio reload", t); }
        }).start();
    }
    /** The first Pro video session since the app started: write the values again (the mod may be newer than the file) and make the phone read them. */
    static void session(boolean pro) { if (pro && !loaded) { loaded = true; new Thread(Audio::write).start(); } }

    private static synchronized void write() {
        try {
            File d = new File(ActivityThread.currentApplication().getFilesDir(), "x200u_audio"), t = new File(d, "params.new");
            d.mkdirs();
            try (FileOutputStream o = new FileOutputStream(t)) { o.write(params(wind(), eq(), gains()).getBytes("US-ASCII")); }
            if (!t.renameTo(new File(d, "params"))) Log.i(TAG, "audio: rename failed");
            reload();
            Log.i(TAG, "audio wind " + wind() + ", eq " + eq() + " " + get("eq", "") + ", cut " + cut(gains()));
        } catch (Throwable t) { Log.w(TAG, "audio write", t); }
    }

    /** "Restore defaults" in the camera settings. */
    static void reset() { put("audioLock", "0"); moved = true; put("wind", "1"); put("eqOn", "0"); put("eq", ""); write(); }

    /** A row that opens a page was tapped. True: it was ours. */
    public static boolean click(b0 row, View v) {
        if (row == null || row.e() != null || !TITLE.equals(row.g())) return false;
        try { AudioPage.open(v.getContext()); } catch (Throwable t) { Log.w(TAG, "audio page", t); }
        return true;
    }
}
