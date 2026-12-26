package x200ucameramod;

import android.graphics.Rect;
import android.graphics.drawable.GradientDrawable;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.widget.RelativeLayout;
import com.android.camera.constant.common.StateType;
import com.android.camera.ui.commonui.coverui.f;

/**
 * x200u-camera-mod: a red border around the preview while a video is recording, with a switch on the Pro features page.
 * f is the app's CameraPreviewCover, which draws the grid lines. It hears about every recording state in every mode and about the preview's
 * place on the screen. The border is a view beside the grid, so it is never part of the video. It is hidden while a recording is paused.
 */
public final class Border {
    private static final String TAG = "x200u-camera-mod", NAME = "x200u-camera-mod border", STORE = "border";
    private static final int FOCUS = 0x7f090569, RED = 0xffff2020, WIDTH_DP = 4, ALIGN_PARENT_LEFT = 9, ALIGN_PARENT_TOP = 10, VISIBLE = 0, GONE = 8;
    private static Boolean on;

    static boolean on() {
        if (on == null) {
            try { on = !"0".equals(Iq.store().getString(STORE, "1")); } catch (Throwable t) { Log.w(TAG, "border", t); return true; }
        }
        return on;
    }
    static void save(boolean b) {
        on = b;
        try { Iq.store().edit().putString(STORE, b ? "1" : "0").apply(); } catch (Throwable t) { Log.w(TAG, "border save", t); }
    }

    /** The camera's state changed (main thread). */
    public static void state(f cover, StateType s) {
        try {
            Flash.area(cover.A.getPreviewArea());
            boolean show = (s == StateType.StateRecording || s == StateType.StateRecordingResume || s == StateType.StateHitchcockRecording
                || s == StateType.StateRecordingCapturing || s == StateType.StateRecordingCapturingFromPreview) && on();
            View v = cover.r.findViewWithTag(NAME);
            if (v == null) { if (!show || (v = create(cover)) == null) return; }
            if (show) place(v, cover.A.getPreviewArea());
            if ((v.getVisibility() == VISIBLE) == show) return;
            v.setVisibility(show ? VISIBLE : GONE);
            Log.i(TAG, "border " + (show ? "on" : "off") + ", " + s);
        } catch (Throwable t) { Log.w(TAG, "border", t); }
    }

    /** The preview moved or changed its size. */
    public static void area(f cover, Rect area) {
        try { Flash.area(area); View v = cover.r.findViewWithTag(NAME); if (v != null) place(v, area); } catch (Throwable t) { Log.w(TAG, "border area", t); }
    }

    private static View create(f cover) {
        if (!(cover.r instanceof RelativeLayout)) { Log.w(TAG, "border: no place for it", null); return null; }
        View v = new View(cover.A.getContext());
        GradientDrawable frame = new GradientDrawable();
        frame.setStroke(Math.round(WIDTH_DP * v.getResources().getDisplayMetrics().density), RED);
        v.setBackground(frame); v.setTag(NAME); v.setVisibility(GONE);
        RelativeLayout.LayoutParams p = new RelativeLayout.LayoutParams(0, 0);
        p.addRule(ALIGN_PARENT_LEFT); p.addRule(ALIGN_PARENT_TOP);
        cover.r.addView(v, cover.r.indexOfChild(cover.r.findViewById(FOCUS)), p);   // above the picture, below the focus frame and all buttons
        return v;
    }

    private static void place(View v, Rect a) {
        if (a == null) return;
        ViewGroup.MarginLayoutParams p = (ViewGroup.MarginLayoutParams) v.getLayoutParams();
        if (p.leftMargin == a.left && p.topMargin == a.top && p.width == a.width() && p.height == a.height()) return;
        p.leftMargin = a.left; p.topMargin = a.top; p.width = a.width(); p.height = a.height();
        v.setLayoutParams(p);
    }
}
