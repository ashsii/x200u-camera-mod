package x200ucameramod;

import android.app.Activity;
import android.content.Context;
import android.content.ContextWrapper;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.ColorMatrixColorFilter;
import android.graphics.Paint;
import android.graphics.PorterDuff;
import android.graphics.Rect;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.ImageView;
import android.widget.RelativeLayout;
import com.android.camera.setting.api.CameraPreference;
import com.android.camera.setting.api.ISettingManager;
import com.android.camera.setting.preference.ListPreference;
import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;

/**
 * x200u-camera-mod: Flash mode of the front camera in Pro photo and Pro video. The screen is the lamp: see-through white over the picture, the same tone
 * around it, and full brightness. Only the strip with Android's status bar stays dark, because a screen protector leads light from there into the lens.
 * The app's flash button switches it. The app's own front flash is not used.
 * The white layer lies under all controls. The controls are drawn with light and dark swapped, colours stay as they are.
 *
 * For all cameras: every switch between photo and video or between front and rear turns the flash off (switched()).
 * Rear cameras: a switch on the Pro features page decides if the flash also goes off every time the camera is left or started (pause()).
 * A switch on the Pro features page decides what the flash button does in Pro photo on the rear cameras: the app's menu, or always on / off with one tap (oneTap()).
 */
public final class Flash {
    private static final String TAG = "x200u-camera-mod", NAME = "x200u-camera-mod flash", STRIP = "x200u-camera-mod strip", ONE_TAP = "one_tap_flash", OFF_FIRST = "rear_flash_off_first", UI = "commonui_layout", MENU = "camera_top_1_5";
    private static final String[] DARK = {"zoom_layout", "middle_bar", "shutter_button", "shutter_button_signature", "advanced_switch_mode", "top_side_layout", "manual_3a_root",
        "camera_topBar_root", MENU, "video_time_indicator_advanced", "audio_level_view"};
    private static final int AROUND = 0xffd8d8d8, OVER_PICTURE = 0xbfffffff, YELLOW = 0xffffd663, ICON_ON = 0x7f0811df, ICON_OFF = 0x7f0811dc, HARDWARE = 2, NONE = 0;
    /** Swaps light and dark and turns the hue back, so red stays red and yellow becomes a dark yellow. */
    private static final float[] SWAP = {.574f, -1.43f, -.144f, 0, 255, -.426f, -.43f, -.144f, 0, 255, -.426f, -1.43f, .856f, 0, 255, 0, 0, 0, 1, 0};
    private static Paint swap;
    private static Rect picture;
    private static float brightness;
    private static WeakReference<Window> bright;       // the window at full brightness
    private static volatile boolean lamp;
    private static volatile String last;

    private static String mode() { return Front.on() && Modes.pro(Front.module()) ? Front.module() : null; }
    static boolean on() { return lamp && mode() != null; }
    static void reset() { lamp = false; saveOneTap(false); saveOffFirst(true); }

    // ---- off at every switch

    /** The app's flash settings for photo and video. Values: 0 off, 1 on, 2 automatic, 3 always on. The app stores them separately for front and rear. */
    private static final String PHOTO = "pref_camera_flashmode_key", VIDEO = "pref_camera_video_flashmode_key", OFF = "0", ALWAYS = "3";
    private static final int PER_FACING = 200;

    /** The app has changed mode or lens and is about to read its settings again. local: the settings that are stored separately for front and rear. */
    public static void switched(List<ListPreference> local) {
        try {
            settings = local;
            String m = Front.module(), now = m + (Front.on() ? ", front" : ", rear"), before = last;
            if (m == null || now.equals(before)) return;                // another lens
            last = now;
            if (before == null && !offFirst()) return;                   // the app has just started
            lamp = false;
            for (ListPreference p : local) {
                String k = p.getKey(); if (!PHOTO.equals(k) && !VIDEO.equals(k)) continue;
                for (boolean front : before == null ? new boolean[] {false} : new boolean[] {false, true}) p.mSharePerference.setPersistentValue(k, OFF, PER_FACING, front, true, null, m);
                p.reloadValues();
            }
            Log.i(TAG, "flash off, " + (before == null ? "start" : before) + " to " + now);
        } catch (Throwable t) { Log.w(TAG, "flash switch", t); }
    }

    // ---- rear: off every time the camera is left

    private static volatile List<ListPreference> settings;
    static boolean offFirst() { try { return !"0".equals(Iq.store().getString(OFF_FIRST, "1")); } catch (Throwable t) { Log.w(TAG, "off first", t); return true; } }
    static void saveOffFirst(boolean b) { try { Iq.store().edit().putString(OFF_FIRST, b ? "1" : "0").apply(); } catch (Throwable t) { Log.w(TAG, "off first save", t); } }
    /**
     * The camera's window is left: another app, the gallery, the screen goes off. Writes off for the rear cameras, in the app's storage and in the value it holds.
     * Not with reloadValues(): that would also drop a value the app forces at the moment, for example off on the telephoto lens.
     */
    static void pause() {
        try {
            List<ListPreference> l = settings; String m = Front.module();
            if (l == null || m == null || !offFirst()) return;
            for (ListPreference p : new ArrayList<>(l)) {
                String k = p.getKey(); if (!PHOTO.equals(k) && !VIDEO.equals(k)) continue;
                p.mSharePerference.setPersistentValue(k, OFF, PER_FACING, false, true, null, m);
                if (Front.on()) continue;                               // it holds the front camera's value now
                Field f = CameraPreference.class.getDeclaredField("mValue"); f.setAccessible(true); f.set(p, OFF);
            }
            Log.i(TAG, "rear flash off, camera left");
        } catch (Throwable t) { Log.w(TAG, "flash pause", t); }
    }

    // ---- one tap in Pro photo

    static boolean oneTap() { try { return "1".equals(Iq.store().getString(ONE_TAP, "0")); } catch (Throwable t) { Log.w(TAG, "one tap", t); return false; } }
    static void saveOneTap(boolean b) { try { Iq.store().edit().putString(ONE_TAP, b ? "1" : "0").apply(); } catch (Throwable t) { Log.w(TAG, "one tap save", t); } }
    /** The app is about to open its flash menu. It has already checked that the flash may be used. True: switched here instead. */
    public static boolean oneTap(ISettingManager m, CameraPreference p) {
        try {
            if (!"advanced".equals(Front.module()) || Front.on() || !PHOTO.equals(p.getKey()) || !oneTap()) return false;
            String v = OFF.equals(p.getValue()) ? ALWAYS : OFF;
            m.changeSetting(PHOTO, v); Log.i(TAG, "flash one tap " + v); return true;
        } catch (Throwable t) { Log.w(TAG, "one tap", t); return false; }
    }

    // ---- the white screen

    private static final class White extends View {
        private final Paint p = new Paint(0);
        private final int bar;
        White(Context c) { super(c); bar = bar(this); }
        @Override protected void onDraw(Canvas c) {
            int w = getWidth(), h = getHeight(), top = bar, end = bar;
            if (picture != null) { top = Math.max(bar, picture.top); end = Math.max(top, Math.min(h, picture.bottom)); }
            p.setColor(AROUND); c.drawRect(0, bar, w, top, p); c.drawRect(0, end, w, h, p);
            p.setColor(OVER_PICTURE); c.drawRect(0, top, w, end, p);
        }
    }

    /** Where the white starts: a few pixels below the status bar and the lens. */
    private static int bar(View v) {
        int i = v.getResources().getIdentifier("status_bar_height", "dimen", "android");
        return (i != 0 ? v.getResources().getDimensionPixelSize(i) : 92) + 8;
    }
    private static int id(View v, String name) { return v.getResources().getIdentifier(name, "id", "com.android.camera"); }

    /** Shows or hides the white screen. v: any view of the camera's window. Main thread. */
    static void show(View v) {
        try {
            View root = v.getRootView(); ViewGroup ui = root.findViewById(id(v, UI)); boolean want = on();
            if (ui == null) return;
            View white = ui.findViewWithTag(NAME);
            if (white == null) {
                if (!want) return;
                white = new White(ui.getContext()); white.setTag(NAME); ui.addView(white, 0, new RelativeLayout.LayoutParams(-1, -1));
                View strip = new View(ui.getContext()); strip.setTag(STRIP); strip.setBackgroundColor(0xff000000);   // the top bar gets a background while a menu is open
                ui.addView(strip, -1, new RelativeLayout.LayoutParams(-1, bar(ui)));
                int menu = id(v, MENU);                                 // the app creates it when it is opened for the first time
                ui.getViewTreeObserver().addOnGlobalLayoutListener(() -> {
                    View m = on() ? root.findViewById(menu) : null;
                    if (m != null && m.getLayerType() != HARDWARE) m.setLayerType(HARDWARE, swap);
                });
            } else if (!want && white.getVisibility() != View.VISIBLE) return;
            white.setVisibility(want ? View.VISIBLE : View.GONE); white.invalidate();
            ui.findViewWithTag(STRIP).setVisibility(want ? View.VISIBLE : View.GONE);
            if (swap == null) { swap = new Paint(0); swap.setColorFilter(new ColorMatrixColorFilter(SWAP)); }
            for (String s : DARK) { View d = root.findViewById(id(v, s)); if (d != null) d.setLayerType(want ? HARDWARE : NONE, want ? swap : null); }
            light(ui.getContext(), want);
        } catch (Throwable t) { Log.w(TAG, "flash", t); }
    }

    private static void light(Context c, boolean want) {
        while (!(c instanceof Activity)) { if (!(c instanceof ContextWrapper)) return; c = ((ContextWrapper) c).getBaseContext(); }
        Window w = ((Activity) c).getWindow();
        WindowManager.LayoutParams p = w.getAttributes(); boolean lit = bright != null && bright.get() == w;
        if (want ? lit && p.screenBrightness == 1 : !lit) return;       // the app sets its own value back when the user leaves it
        if (want) { if (!lit || p.screenBrightness != 1) brightness = p.screenBrightness; p.screenBrightness = 1; } else p.screenBrightness = brightness;
        bright = want ? new WeakReference<>(w) : null; w.setAttributes(p); Log.i(TAG, "flash " + want + ", " + Front.module());
    }

    /** The picture's place on the screen. */
    static void area(Rect r) { if (r != null) picture = new Rect(r); }

    /** The app sets up its flash button (FlashPresenter). Runs after that, and takes the button over while the front camera is in use. */
    public static void button(View b) {
        if (b instanceof ImageView) new Handler(Looper.getMainLooper()).post(() -> {
            try {
                if (mode() == null) { if (b.getTag(ICON_ON) != null) { b.setTag(ICON_ON, null); ((ImageView) b).setColorFilter((ColorFilter) null); } return; }
                boolean on = on(); ImageView i = (ImageView) b;
                b.setTag(ICON_ON, NAME); b.setEnabled(true); b.setOnClickListener(Flash::tap);
                i.setImageResource(on ? ICON_ON : ICON_OFF);
                if (on) i.setColorFilter(YELLOW, PorterDuff.Mode.SRC_ATOP); else i.setColorFilter((ColorFilter) null);
                b.setContentDescription("Flash," + (on ? "On" : "Off"));
            } catch (Throwable t) { Log.w(TAG, "flash button", t); }
        });
    }
    private static void tap(View b) {
        if (mode() == null) return;
        lamp = !lamp; show(b); button(b);
    }
}
