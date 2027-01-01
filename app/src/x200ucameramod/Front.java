package x200ucameramod;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.hardware.camera2.CaptureRequest;
import android.util.Log;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import com.android.camera.constant.common.StateType;
import com.android.camera.setting.CameraIdInfo;
import com.android.camera.setting.CameraModuleIdInfo;
import com.android.camera.setting.SettingSharePreference;
import com.android.camera.setting.api.BaseFunctionSettingController;
import com.android.camera.setting.config.ConfigurableListPreference;
import com.android.camera.ui.commonui.zoomui.widget.circlegroup.a;
import com.android.vcamera.core.VCameraInfo;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;

/**
 * x200u-camera-mod: the front camera in Pro photo and Pro video. Stock offers Pro only on the rear cameras.
 * - supports() and modes() open the two places that decide which modes a camera has.
 * - lens(): it has only one lens.
 * - key(), group(), save() give the front camera its own values for the settings that stock keeps once per mode (EV, shutter, ISO, focus, WB, LOG).
 * - ev(), iso(), shown(): LOG on the front sensor runs with 2 stops less exposure, to leave room for highlights.
 * - defaultKey() to top(): the front camera's own "Default video quality" and its resolutions.
 * - The rest draws the button in the zoom bar. "a" is the app's ZoomCircleGroupManager.
 */
public final class Front {
    private static final String TAG = "x200u-camera-mod", FACING = "pref_camera_id_key", MINE = "_x200u_front";
    private static final int PER_MODE = 400, VISIBLE = 0, GONE = 8, PILL = 0x7f082081, WHITE = 0xffffffff, YELLOW = 0xffffd663;
    private static final String[] LENSES = {"0.6", "1.5", "3.7"};
    private static volatile boolean on;
    private static volatile String module;
    private static StateType state;
    private static int lens = -1;

    /** Is the front camera in use? */
    static boolean on() { return on; }
    static String module() { return module; }

    // ---- which modes the front camera has

    public static boolean supports(boolean front, String id) { return front && Modes.pro(id); }

    /** The camera library's list of modes for one camera type. */
    public static List<String> modes(VCameraInfo c, String type, List<String> l) {
        try {
            if (l == null || !"Master".equals(type) || !c.N() || l.contains("Advance")) return l;
            List<String> n = new ArrayList<>(l); n.add("Advance"); n.add("VideoAdvanced"); return n;
        } catch (Throwable t) { Log.w(TAG, "front modes", t); return l; }
    }

    /** Which list of settings the camera library uses for a mode: true = front, false = rear. */
    public static boolean list(String mode, boolean front) { return front && !"Advance".equals(mode) && !"VideoAdvanced".equals(mode); }

    /** The app looks up a camera by facing, lens and mode. The front camera has one lens. At a start in Pro video with LOG on, stock asks for its ultrawide without looking at the facing, and then crashes. */
    public static String lens(Object facing, String lens, String mode) {
        if (lens == null || "Master".equals(lens) || !"FACING_FRONT".equals(String.valueOf(facing)) || !"Advance".equals(mode) && !"VideoAdvanced".equals(mode)) return lens;
        Log.i(TAG, "front lens instead of " + lens); return "Master";
    }

    /** The app's list of usable lenses has no entry for the front camera in Pro. Without it every zoom value is refused with "Failed to open camera". */
    public static List<String> lenses(boolean front, String id) { return supports(front, id) ? new ArrayList<>(Collections.singletonList("Master")) : null; }

    // ---- own settings

    public static void camera(CameraIdInfo c) { on = c != null && c.isFront(); }
    public static void module(CameraModuleIdInfo m) { module = m == null ? null : m.getModuleId(); }

    private static boolean own(int scope, boolean front, String module) { return scope == PER_MODE && front && Modes.pro(module); }
    /** The name under which the app stores the values of a mode. */
    public static String key(int scope, boolean front, String module) { return own(scope, front, module) ? module + MINE : module; }
    public static String key(int scope, String module) { return key(scope, on, module); }
    /** The modes for which a value is stored at all, or null for every mode. */
    public static String group(int scope, boolean front, String group, String module) { return group != null && own(scope, front, module) && group.contains(module) ? null : group; }
    /** The app's method for the current mode does not take a mode name. True: the value was stored here. */
    public static boolean save(SettingSharePreference p, String key, String value, int scope, boolean front, boolean store, String group) {
        String m = module;
        if (key == null || value == null || !own(scope, front, m)) return false;
        p.setPersistentValue(key, value, scope, true, store, group, m); return true;
    }

    // ---- LOG. The curve is read 2 stops lower (driver/loglut_patcher.py), so the picture is as bright as the rear cameras' at the same ISO.

    private static final int EV_2 = 20, EV_MIN = -40;      // in 1/10 stop
    private static volatile boolean log;
    private static volatile int ev;
    /** A camera session starts. Returns true for LOG on the front camera. */
    static boolean session(boolean logOn) { ev = 0; return log = on && logOn; }
    public static Integer ev(Object v) { if (v != null) ev = (Integer) v; return v == null ? null : log ? Integer.valueOf(Math.max(EV_MIN, ev - EV_2)) : (Integer) v; }
    /** 0 is automatic. The app does not send EV in every session, so it is set here too. */
    public static Integer iso(zl.i request, Object v) {
        if (!log || v == null) return (Integer) v;
        request.i(CaptureRequest.CONTROL_AE_EXPOSURE_COMPENSATION, ev(ev));
        int iso = (Integer) v; return iso <= 0 ? iso : Math.max(50, Math.round(iso / 4f));
    }
    /** The ISO for the screen. */
    public static Integer shown(Integer v) { return log && v != null ? v * 4 : v; }

    // ---- video resolution and frame rate

    /** Stock setting of a mode that is off, now the default for the front camera in Pro video. */
    private static final String DEFAULT = "pref_multi_video_front_quality_fps_default_value", REAR = "pref_video_advance_quality_fps_default_value", FIRST = "8,30";
    public static String defaultKey(String module, boolean front) { return front && "video_advanced".equals(module) ? DEFAULT : null; }
    /** Both defaults set the same two settings, which the app stores separately for front and rear. */
    public static String rearKey(String key) { return DEFAULT.equals(key) ? REAR : key; }
    public static void defaults(BaseFunctionSettingController c) {
        try {
            ConfigurableListPreference f = c.findConfigurableListPreference(DEFAULT), r = c.findConfigurableListPreference(REAR);
            List<HashMap<String, Object>> l = new ArrayList<>();
            for (String q : new String[] {"6", "8"}) for (String s : new String[] {"24", "25", "30", "50", "60"}) {
                HashMap<String, Object> i = r.getDataItemByValue(q + "," + s); if (i != null) l.add(i);
            }
            if (l.isEmpty()) return;
            f.setDefaultValue(FIRST); f.setLocalData(l);
            Log.i(TAG, "front default quality " + f.getPersistentValue() + " of " + l.size());
        } catch (Throwable t) { Log.w(TAG, "front defaults", t); }
    }
    /** The front sensor ends at 4K and 60 fps. */
    public static int fps(int max) { return on ? Math.min(max, 60) : max; }
    public static int top(int max) { return on ? Math.min(max, 8) : max; }

    // ---- button in the zoom bar

    /** The front camera's button, or a rear lens in the bar that the front camera shows. */
    private static final class Cell extends View {
        private final Paint p = new Paint(1);
        private final String label;
        boolean selected;
        Cell(Context c, String label) { super(c); this.label = label; }
        private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
        @Override protected void onDraw(Canvas c) {
            float x = getWidth() / 2f, y = getHeight() / 2f;
            p.setColor(selected ? YELLOW : WHITE);
            if (label != null) {
                p.setTextAlign(Paint.Align.CENTER); p.setTextSize(dp(10));
                c.drawText(label, x, y - (p.ascent() + p.descent()) / 2, p); return;
            }
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(1.2f));       // head and shoulders
            c.drawCircle(x, y - dp(2.8f), dp(2.7f), p);
            c.drawArc(x - dp(5), y + dp(1.4f), x + dp(5), y + dp(11.4f), 180, 180, false, p);
        }
    }

    private static Cell cell(Context c, String label, Object tag) { Cell v = new Cell(c, label); v.setTag(tag); return v; }
    private static LinearLayout.LayoutParams size(View v, int width) { return new LinearLayout.LayoutParams(Math.round(width * v.getResources().getDisplayMetrics().density), -1); }

    /** Builds the button and the front camera's bar, and shows the right one. Called whenever the app fills its zoom bar. */
    public static void bar(a z) {
        try {
            if (z.x == null || z.B == null) return;
            Context c = z.x.getContext();
            View b = z.B.findViewWithTag("front");
            if (b == null) { b = cell(c, null, "front"); b.setContentDescription("Front camera"); z.B.addView(b, 0, size(b, 28)); b.getLayoutParams().height = Math.round(48 * c.getResources().getDisplayMetrics().density); }      // 48 dp = the app's buttons. In 8K these are hidden, and without a height of its own the button filled the screen
            LinearLayout f = z.x.findViewWithTag("frontbar");
            if (f == null) {
                f = new LinearLayout(c); f.setTag("frontbar"); f.setBackground(c.getResources().getDrawable(PILL, null));
                Cell me = cell(c, null, "front"); me.selected = true; f.addView(me, size(me, 32));
                for (int i = 0; i < LENSES.length; i++) { Cell l = cell(c, LENSES[i], i); f.addView(l, size(l, 32)); }
                FrameLayout.LayoutParams p = new FrameLayout.LayoutParams(-2, Math.round(28 * c.getResources().getDisplayMetrics().density), 17);
                int gap = Math.round(10 * c.getResources().getDisplayMetrics().density);
                p.topMargin = p.bottomMargin = gap;                              // as high as the app's bar, 48 dp, so that it sits in the same place
                z.x.addView(f, p);
                z.x.getViewTreeObserver().addOnPreDrawListener(() -> { rotate(z); return true; });
            }
            boolean pro = Modes.pro(module), rec = recording();
            b.setVisibility(pro && !on && !rec ? VISIBLE : GONE);
            f.setVisibility(pro && on && !rec ? VISIBLE : GONE);
            Flash.show(z.x);
            Log.i(TAG, "front bar: front " + on + ", " + module + ", " + state + ", shown " + z.x.isShown());
        } catch (Throwable t) { Log.w(TAG, "front bar", t); }
    }
    private static boolean recording() { return state != null && state.name().contains("Record") && !state.name().contains("Stopping"); }

    /** Width of the app's pill, with room for the button. With a single lens the app measures the pill itself. */
    public static int width(a z, int w) {
        try {
            if (w == 0 || z.K0.size() < 2) return w;
            View b = z.B.findViewWithTag("front");
            return b == null || b.getVisibility() != VISIBLE ? w : w + b.getLayoutParams().width;
        } catch (Throwable t) { Log.w(TAG, "front width", t); return w; }
    }

    /**
     * Before each frame: the button and the lenses stand like the app's own first lens button, also while that one turns. Their angle is not stored here:
     * the app does not report it when the camera opens upright, and a stored one from the last time then stayed 90 degrees off.
     */
    private static void rotate(a z) {
        try {
            View own = z.r[0].p0; if (own == null) return;
            float r = own.getRotation();
            for (ViewGroup g : new ViewGroup[] {z.B, z.x.findViewWithTag("frontbar")})
                if (g != null) for (int i = 0; i < g.getChildCount(); i++) { View v = g.getChildAt(i); if (v instanceof Cell && v.getRotation() != r) v.setRotation(r); }
        } catch (Throwable t) { Log.w(TAG, "front rotate", t); }
    }

    private static View down;
    private static boolean in(View v, MotionEvent e) {
        if (v == null || !v.isShown()) return false;
        int[] at = new int[2]; ((View) v.getParent()).getLocationOnScreen(at);    // the bar itself never turns
        float x = e.getX() - at[0] - v.getLeft(), y = e.getY() - at[1] - v.getTop();
        return x >= 0 && x < v.getWidth() && Math.abs(y - v.getHeight() / 2f) < v.getHeight();
    }
    /** A touch on the zoom bar (screen coordinates). True: it was for the front camera's part. */
    public static boolean touch(a z, MotionEvent e) {
        try {
            int what = e.getActionMasked();
            if (what == 0) {
                down = null;
                if (on) { ViewGroup f = z.x.findViewWithTag("frontbar"); if (f != null) for (int i = 0; i < f.getChildCount(); i++) if (in(f.getChildAt(i), e)) down = f.getChildAt(i); }
                else { View b = z.B.findViewWithTag("front"); if (in(b, e)) down = b; }
            }
            View v = down;
            if (v == null) return on;                      // the app's own buttons are not there on the front camera
            if (what == 1 || what == 3) down = null;
            if (what == 1 && in(v, e)) tap(z, v);
            return true;
        } catch (Throwable t) { Log.w(TAG, "front touch", t); return false; }
    }
    private static void tap(a z, View v) {
        if (!(v instanceof Cell) || state != StateType.StatePreviewing) { Log.i(TAG, "front tap ignored, " + state); return; }
        String label = ((Cell) v).label;
        if (!on && label == null) { lens = -1; Log.i(TAG, "to front"); z.o.changeSetting(FACING, "1"); return; }
        for (int i = 0; on && i < LENSES.length; i++) if (LENSES[i].equals(label)) { lens = i; Log.i(TAG, "to rear " + label); z.o.changeSetting(FACING, "0"); return; }
    }

    public static void state(a z, StateType s) {
        state = s;
        bar(z);
        if (s != StateType.StatePreviewing || on || lens < 0) return;
        int i = lens; lens = -1;
        try { z.n0(i); } catch (Throwable t) { Log.w(TAG, "front lens", t); }
    }
}
