package x200ucameramod;

import android.util.Log;
import android.util.Pair;
import com.android.camera.globalclass.IntentParser;
import java.util.HashMap;
import java.util.List;

/**
 * Only Pro mode (Pro photo and Pro video). All other modes are off and the mode bar is hidden. The front camera is Front.java.
 * When another app asks the camera for a photo or video, the stock modes stay, because that app waits for the picture and stock offers no Pro mode there.
 */
public final class Modes {
    private static final String TAG = "x200u-camera-mod", MODE = "pref_camera_mode_key", PHOTO = "advanced", VIDEO = "video_advanced";

    private static boolean only() {
        try { IntentParser p = IntentParser.getInstance(); return !p.isCaptureIntent() && !p.isVideoIntent(); }
        catch (Throwable t) { Log.w(TAG, "modes", t); return false; }
    }
    static boolean pro(String id) { return PHOTO.equals(id) || VIDEO.equals(id); }
    private static boolean other(String key, String value) { return MODE.equals(key) && !pro(value); }

    /** The app wants to change a setting. True: it is a change to another mode, ignore it. */
    public static boolean ignore(String key, String value) {
        if (!other(key, value) || !only()) return false;
        Log.i(TAG, "ignored " + key + " " + value); return true;
    }
    public static boolean ignore(List<Pair<String, String>> l) {
        if (l != null) for (Pair<String, String> p : l) if (p != null && ignore(p.first, p.second)) return true;
        return false;
    }

    /** The mode the app starts in or goes to. */
    public static String id(String id) {
        if (id == null || pro(id) || !only()) return id;
        String to = id.contains("video") || id.equals("movie_effect") || id.equals("mini_vlog") ? VIDEO : PHOTO;
        Log.i(TAG, "mode " + id + " -> " + to); return to;
    }

    /** Modes in the mode bar and on the page "More": only Pro stays. */
    public static void lists(List<HashMap<String, Object>> bar, List<HashMap<String, Object>> more) {
        try {
            HashMap<String, Object> pro = find(bar); if (pro == null) pro = find(more);
            if (pro == null || !only()) return;
            bar.clear(); bar.add(pro); more.clear();
        } catch (Throwable t) { Log.w(TAG, "modes list", t); }
    }
    private static HashMap<String, Object> find(List<HashMap<String, Object>> l) {
        for (HashMap<String, Object> m : l) if (PHOTO.equals(m.get("item_value"))) return m;
        return null;
    }

    /** Visibility of the mode bar: visible (0) becomes invisible (4), so the rest of the screen stays in place. */
    public static int bar(int visibility) { return visibility == 0 && only() ? 4 : visibility; }
    public static boolean hidden() { return only(); }
}
