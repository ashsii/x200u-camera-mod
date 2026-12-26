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
import com.android.camera.utils.SizeUtil;
import java.lang.ref.WeakReference;
import java.util.List;

/**
 * x200u-camera-mod: Flash mode of the front camera in Pro photo and Pro video. The screen is the lamp: white around the picture, see-through white over it,
 * and full brightness. The app's top bar stays dark, because a screen protector leads light from there into the lens.
 * The app's flash button switches it. The app's own front flash is not used.
 * The white layer lies under all controls. The controls are drawn with light and dark swapped, colours stay as they are.
 *
 * For all cameras: every switch between photo and video or between front and rear turns the flash off (switched()).
 * A switch on the Pro features page decides what the flash button does in Pro photo on the rear cameras: the app's menu, or always on / off with one tap (oneTap()).
 */
public final class Flash {
    private static final String TAG = "x200u-camera-mod", NAME = "x200u-camera-mod flash", ONE_TAP = "one_tap_flash", UI = "commonui_layout", SIDE = "top_side_layout";
    private static final String[] DARK = {"zoom_layout", "middle_bar", "shutter_button", "shutter_button_signature", "advanced_switch_mode", SIDE, "manual_3a_root"};
    private static final int WHITE = 0xffffffff, OVER_PICTURE = 0xbfffffff, YELLOW = 0xffffd663, ICON_ON = 0x7f0811df, ICON_OFF = 0x7f0811dc, HARDWARE = 2, NONE = 0;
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
    static void reset() { lamp = false; saveOneTap(false); }

    // ---- off at every switch

    /** The app's flash settings for photo and video. Values: 0 off, 1 on, 2 automatic, 3 always on. The app stores them separately for front and rear. */
    private static final String PHOTO = "pref_camera_flashmode_key", VIDEO = "pref_camera_video_flashmode_key", OFF = "0", ALWAYS = "3";
    private static final int PER_FACING = 200;

    /** The app has changed mode or lens and is about to read its settings again. local: the settings that are stored separately for front and rear. */
    public static void switched(List<ListPreference> local) {
        try {
            String m = Front.module(), now = m + (Front.on() ? ", front" : ", rear"), before = last;
            if (m == null || now.equals(before)) return;                // another lens
            last = now;
            if (before == null) return;                                 // the app has just started
            lamp = false;
            for (ListPreference p : local) {
                String k = p.getKey(); if (!PHOTO.equals(k) && !VIDEO.equals(k)) continue;
                for (boolean front : new boolean[] {false, true}) p.mSharePerference.setPersistentValue(k, OFF, PER_FACING, front, true, null, m);
                p.reloadValues();
            }
            Log.i(TAG, "flash off, " + before + " to " + now);
        } catch (Throwable t) { Log.w(TAG, "flash switch", t); }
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
        private final int bar = SizeUtil.getPreviewArea(0).top;        // lower edge of the top bar, where a 4:3 picture starts
        White(Context c) { super(c); }
        @Override protected void onDraw(Canvas c) {
            int w = getWidth(), h = getHeight(), top = bar, end = bar;
            if (picture != null) { top = Math.max(bar, picture.top); end = Math.max(top, Math.min(h, picture.bottom)); }
            p.setColor(WHITE); c.drawRect(0, bar, w, top, p); c.drawRect(0, end, w, h, p);
            p.setColor(OVER_PICTURE); c.drawRect(0, top, w, end, p);
        }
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
            } else if (!want && white.getVisibility() != View.VISIBLE) return;
            white.setVisibility(want ? View.VISIBLE : View.GONE); white.invalidate();
            if (swap == null) { swap = new Paint(0); swap.setColorFilter(new ColorMatrixColorFilter(SWAP)); }
            for (String s : DARK) { View d = root.findViewById(id(v, s)); if (d != null) d.setLayerType(want ? HARDWARE : NONE, want ? swap : null); }
            View side = root.findViewById(id(v, SIDE));                 // its first button is half in the top bar
            if (side != null) side.setTranslationY(want ? 24 * v.getResources().getDisplayMetrics().density : 0);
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
