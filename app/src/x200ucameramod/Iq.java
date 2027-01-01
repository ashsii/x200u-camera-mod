package x200ucameramod;

import android.app.ActivityThread;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemProperties;
import android.util.Log;
import android.util.Pair;
import androidx.recyclerview.widget.RecyclerView;
import com.android.camera.cameradevice.api.param.SessionParam;
import com.android.camera.event.EventTypeSettings;
import com.android.camera.setting.SettingManager;
import com.android.camera.setting.api.CameraPreference;
import com.android.camera.setting.api.ISettingManager;
import com.android.camera.setting.api.PreferenceList;
import com.android.camera.ui.settingsui.b0;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Set;

/**
 * x200u-camera-mod: one settings switch per image processing step in Pro video LOG.
 * The patched driver files (driver/iq_patcher.py) read system property debug.x200u-camera-mod.iq: one digit per step, 1 = step off.
 * Steps 0-5 act only in the driver's LOG pipeline. Step 6 has no such check there, so it is set only while Pro video LOG runs.
 *
 * Also separates optical from digital stabilization in Pro video. The app's own setting EIS stays the digital switch; optical() replaces
 * it where the app decides about the lens stabilizer. Digital needs optical: optical off turns digital off, digital on turns optical on.
 */
public final class Iq {
    private static final String TAG = "x200u-camera-mod", PROP = "debug.x200u-camera-mod.iq", RAW50 = "debug.x200u-camera-mod.raw50", FRONT = "debug.x200u-camera-mod.front", FRONTLOG = "debug.x200u-camera-mod.frontlog", KEY = "x200u_camera_mod_iq_", STOCK = "0000000";
    private static final int TITLE = 3, PAGE = 6, SWITCH = 8, DISTORTION = 6, OPTICAL = 7, BORDER = 8, ONE_TAP = 9, OFF_FIRST = 10;
    private static final String EIS = "pref_video_advanced_eis", AUDIO_LEVEL = "pref_audio_level_key";
    private static final String[][] ROWS = {
        {"RAW noise filter", "First noise filter, before the LOG curve"},
        {"Noise reduction within frames", "Smooths noise inside each frame"},
        {"Noise reduction across frames", "Averages noise over several frames. If only this is off, the filter within frames gets stronger"},
        {"Extra noise reduction", "A last, weaker pass"},
        {"Sharpening", null},
        {"Vignette correction", "Brightens the corners"},
        {"Distortion correction", "Only used when Digital stabilization is on"},
        {"Optical stabilization", "Moves the lens, without cropping. Turning it off also turns off Digital stabilization"},
        {"Red border while recording", "Around the picture, not in the video"},
        {"One-tap flash in photo mode", "The flash button switches between always on and off. If this is off, it opens the menu"},
        {"Back camera flash always starts off", "Also turns off when you leave or close the camera. If this is off, it only turns off when you switch between photo and video or front and rear"},
    };
    private static volatile String off, photo;
    private static volatile boolean front, summed;
    private static volatile boolean changed, opticalChanged, logSession, proSession;
    private static volatile WeakReference<ISettingManager> manager;

    static SharedPreferences store() { return ActivityThread.currentApplication().getSharedPreferences("x200u_camera_mod_iq", 0); }

    private static String off() {
        if (off == null) try {
            String s = store().getString("off", STOCK);
            off = s.matches("[01]{7}") ? s : STOCK;
        } catch (Throwable t) { Log.w(TAG, "iq load", t); return STOCK; }
        return off;
    }

    private static void write(String s) {
        try { if (!s.equals(SystemProperties.get(PROP))) { SystemProperties.set(PROP, s); Log.i(TAG, "iq " + s); } }
        catch (Throwable t) { Log.w(TAG, "iq write", t); }
    }

    /**
     * A Pro photo session starts. With RAW, High Resolution takes one real 50 MP frame at every ISO (driver/vas_patcher.py).
     * Front camera, RAW, default resolution: also ask for a 50 MP frame, but only up to ISO 500 (value 2). driver/front/copy.c sums it to 12.5 MP with
     * 12 bits. Above ISO 500 the sensor's own 12.5 MP readout has less noise.
     */
    public static void photo(ISettingManager m) { photo = id(m); front = m.getCurrentCameraId().isFront(); }
    public static void raw50(SessionParam p) {
        boolean full = p.previewAdvanceFullSize == 1;
        summed = front && p.needRaw && !full;
        flag(FRONT, front); prop(RAW50, summed ? "2" : p.needRaw ? "1" : "0");
        if (front && p.needRaw) p.previewAdvanceFullSize = 1;
        Log.i(TAG, photo + (front ? " front" : "") + " raw " + p.needRaw + ", high resolution " + full + ", " + p.pictureSize);
    }
    /** The session has one RAW buffer of 12.5 MP that a 50 MP frame may be summed into. */
    public static boolean summed() { return summed; }
    private static String id(ISettingManager m) { return m.getCurrentModuleId().getModuleId(); }
    private static void flag(String name, boolean on) { prop(name, on ? "1" : "0"); }
    private static void prop(String name, String v) {
        try { if (!v.equals(SystemProperties.get(name))) { SystemProperties.set(name, v); Log.i(TAG, name + " " + v); } }
        catch (Throwable t) { Log.w(TAG, name, t); }
    }

    private static int index(String key) { return key != null && key.startsWith(KEY) ? Integer.parseInt(key.substring(KEY.length())) : -1; }

    /** A camera session starts. */
    public static void session(ISettingManager m) {
        boolean pro = false, log = false;
        try { String id = id(m); if (id == null || !id.equals(photo)) { flag(RAW50, false); flag(FRONT, false); }       // raw50 ran before this if it is Pro photo
            pro = "video_advanced".equals(id); log = pro && "1".equals(m.getSettingValueFromKey("pref_video_advanced_log_mode")); }
        catch (Throwable t) { Log.w(TAG, "iq session", t); }
        manager = new WeakReference<>(m); proSession = pro; logSession = log; flag(FRONTLOG, Front.session(log)); changed = opticalChanged = false; Audio.session(pro);
        if (log) write(off()); else idle();
    }

    /** The settings page closes. The camera kept running behind it, so a changed switch needs a new session, as for a new resolution. */
    public static void closed() {
        try {
            ISettingManager m = manager == null ? null : manager.get();
            if (!(changed && logSession || opticalChanged && proSession) || m == null) return;
            changed = opticalChanged = false;
            Log.i(TAG, "new session");
            ((SettingManager) m).sendEvent(r5.a.l(EventTypeSettings.EVENT_SETTING_NOTIFY_CHANGE_CAMERA_SESSION, new ArrayList<Integer>(), new PreferenceList()));
        } catch (Throwable t) { Log.w(TAG, "iq closed", t); }
    }

    /** No Pro video LOG session: distortion correction back to stock. */
    public static void idle() { write(off().substring(0, DISTORTION) + '0'); }
    public static void pause(boolean paused) { if (paused) { idle(); AudioPage.close(); Flash.pause(); } }

    private static boolean digital(ISettingManager m) {
        try { return m != null && Boolean.TRUE.equals(m.getSettingValueFromKey(EIS, Boolean.class)); }
        catch (Throwable t) { Log.w(TAG, "digital", t); return false; }
    }

    /** Is the lens stabilizer wanted in Pro video? Called instead of reading EIS. */
    public static Boolean optical(ISettingManager m) {
        try { return digital(m) || !"0".equals(store().getString("optical", "1")); }
        catch (Throwable t) { Log.w(TAG, "optical", t); return digital(m); }
    }

    private static void saveOptical(boolean on) {
        try { store().edit().putString("optical", on ? "1" : "0").apply(); opticalChanged = true; } catch (Throwable t) { Log.w(TAG, "optical save", t); }
    }

    static ISettingManager manager() { return manager == null ? null : manager.get(); }
    static String module() { ISettingManager m = manager(); return m == null ? null : id(m); }

    /** The other stabilization switch may have changed too: redraw the page after the tapped switch has finished moving. */
    private static void redraw(RecyclerView.Adapter a) {
        new Handler(Looper.getMainLooper()).postDelayed(() -> { try { a.notifyDataSetChanged(); } catch (Throwable t) { Log.w(TAG, "redraw", t); } }, 300);
    }

    private static void tapOptical(boolean on) {
        saveOptical(on);
        ISettingManager m = manager();
        if (on || !digital(m)) return;
        m.changeSetting(EIS, "0");
        if (digital(m)) saveOptical(true); // the app refuses changes while the camera restarts
    }

    /** Adds the switches on the Pro settings page: the page "Audio", the border and the two flash switches below "Audio level", optical above the app's own (now digital) one, the LOG steps below "Video effects". */
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void rows(List list) {
        try {
            for (int i = 0; i < list.size(); i++) {
                CameraPreference p = list.get(i) == null ? null : ((b0) list.get(i)).e();
                if (p == null || !EIS.equals(p.getKey())) continue;
                p.setDisplayTitle("Digital stabilization");
                list.add(i, new b0(new Row(OPTICAL), SWITCH, "default_scope"));
                break;
            }
            int at = 0;
            for (int i = 0; i < list.size(); i++) {
                CameraPreference p = list.get(i) == null ? null : ((b0) list.get(i)).e();
                if (p != null && AUDIO_LEVEL.equals(p.getKey())) at = i + 1;
            }
            if (at == 0) at = list.size();
            b0 audio = new b0(null, PAGE, Audio.TITLE); audio.O(new ArrayList<>()); list.add(at++, audio);   // Audio.click opens it
            list.add(at, new b0(new Row(BORDER), SWITCH, "default_scope")); list.add(at + 1, new b0(new Row(ONE_TAP), SWITCH, "default_scope")); list.add(at + 2, new b0(new Row(OFF_FIRST), SWITCH, "default_scope"));
            list.add(new b0(null, TITLE, "LOG image processing"));
            for (int i = 0; i < OPTICAL; i++) list.add(new b0(new Row(i), SWITCH, "default_scope"));
        } catch (Throwable t) { Log.w(TAG, "iq rows", t); }
    }

    public static String summary(String key) { int i = index(key); return i < 0 ? null : ROWS[i][1]; }

    /** A switch was tapped. Returns false for the app's own settings, which the app then saves itself. */
    public static boolean set(RecyclerView.Adapter page, String key, String value) {
        if (EIS.equals(key) && !"0".equals(value)) { saveOptical(true); redraw(page); }
        int i = index(key);
        if (i < 0) return false;
        if (i == BORDER) { Border.save(!"0".equals(value)); return true; }
        if (i == ONE_TAP) { Flash.saveOneTap(!"0".equals(value)); return true; }
        if (i == OFF_FIRST) { Flash.saveOffFirst(!"0".equals(value)); return true; }
        if (i == OPTICAL) { tapOptical(!"0".equals(value)); redraw(page); return true; }
        save(off().substring(0, i) + ("0".equals(value) ? '1' : '0') + off().substring(i + 1));
        return true;
    }

    /** "Restore defaults" in the camera settings. */
    public static void reset() { save(STOCK); saveOptical(true); Raw.reset(); Border.save(true); Flash.reset(); Audio.reset(); }

    private static void save(String s) {
        changed |= !s.equals(off()); off = s;
        try { store().edit().putString("off", s).apply(); } catch (Throwable t) { Log.w(TAG, "iq save", t); }
        idle();
    }

    private static final class Row extends CameraPreference {
        private final int i;
        Row(int i) { this.i = i; mKey = KEY + i; mDefaultValue = i == ONE_TAP ? "0" : "1"; mDisplayTitle = ROWS[i][0]; }
        @Override public String getValue() { return (i == BORDER ? Border.on() : i == ONE_TAP ? Flash.oneTap() : i == OFF_FIRST ? Flash.offFirst() : i == OPTICAL ? optical(manager()) : off().charAt(i) == '0') ? "1" : "0"; }
        @Override @SuppressWarnings("unchecked") public <T> T getValue(Class... c) {
            String v = getValue(); Class<?> k = c == null || c.length == 0 ? String.class : c[0];
            return (T) (k == Boolean.class ? (Object) "1".equals(v) : k == Integer.class ? (Object) Integer.valueOf(v) : v);
        }
        @Override public String getPersistentValue() { return getValue(); }
        @Override public String getPersistentValue(String a, boolean b, String c) { return getValue(); }
        @Override public <T> T getCurrentData() { return null; }
        @Override public HashMap<String, Object> getCurrentItem() { return null; }
        @Override public <T> List<T> getPreferenceData() { return null; }
        @Override public <T> T getPreferenceDataByID(String s) { return null; }
        @Override public String getValueByTitle(String s) { return null; }
        @Override public boolean hasOverrideValue() { return false; }
        @Override public <T> List<T> initPreferenceData(List<String> l) { return null; }
        @Override public HashMap<String, Object> getDataItemByValue(String s) { return null; }
        @Override public Set<String> getOriginModuleLimits() { return null; }
        @Override public int getScopeGroup() { return 100; }
        @Override public void modifyModuleLimit(Pair<String, Set<String>> p) { }
        @Override public void setDisplayTitle(int id) { }
        @Override public void setNeedStorage(boolean b) { }
        @Override public void setNeedStorageGroup(String s) { }
        @Override public void setPreserveScope(String s) { }
        @Override public void setScopeGroup(int g) { }
        @Override public void setUIGroup(int g) { }
    }
}
