package x200ucameramod;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.View;
import android.widget.ImageView;
import com.android.camera.addition.thumbnail.ThumbnailAddition;
import com.android.camera.advanced.ui.commonui.topui.presenters.RawPresenter;
import com.android.camera.module.photobase.k;
import com.android.camera.setting.api.CameraPreference;
import com.android.camera.setting.api.PreferenceList;
import com.android.camera.setting.preference.UIListPreference;
import com.android.camera.storage_ext.model.StorageCompleteModel;
import com.android.camera.storage_ext.photo.bundle.PhotoStorageBundle;
import com.android.camera.storage_ext.photo.request.d;
import com.android.camera.storage_ext.photo.request.e;
import com.android.camera.storage_ext.photo.request.f;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * x200u-camera-mod: Pro photo has three formats: RAW+JPG (the app's own "RAW", which writes a DNG and a JPG), RAW (only the DNG) and JPG.
 *
 * The app's setting stays "1" for both RAW formats, so all of its rules, and the stock app after a reboot, see plain RAW. Which of the two is
 * meant is kept in the mod's own settings (rawonly).
 *
 * Per photo the app runs three save requests: f = temporary JPG for the gallery button, e = DNG, SnapShotPhotoSavingRequest = final JPG. The JPG
 * requests share a capture id. The DNG request has none (0), but is created right before the final JPG with the same time stamp. For a RAW photo the two JPG requests run as usual but write nothing: no MediaStore entry, no file. They still report "done", because the
 * app counts them (gallery button, CPU lock). The gallery button gets the DNG. It counts as pending until the DNG is saved: a tap then waits (up to 3 s).
 */
public final class Raw {
    private static final String TAG = "x200u-camera-mod", KEY = "pref_new_raw_format_key", RAW = "1", ONLY = "3", STORE = "rawonly", VALUE = "item_value";

    // ---- the setting ----
    private static volatile Boolean only;
    private static volatile WeakReference<UIListPreference> menu;
    private static volatile WeakReference<RawPresenter> button;

    static boolean only() {
        Boolean b = only;
        if (b == null) {
            try { only = b = "1".equals(Iq.store().getString(STORE, "0")); } catch (Throwable t) { Log.w(TAG, "raw only", t); return false; }
        }
        return b;
    }
    private static void save(boolean on) {
        if (on == only()) return;
        only = on; Log.i(TAG, "raw only " + on);
        try { Iq.store().edit().putString(STORE, on ? "1" : "0").apply(); } catch (Throwable t) { Log.w(TAG, "raw only save", t); }
    }
    /** "Restore defaults" in the camera settings. */
    static void reset() { save(false); }

    private static HashMap<String, Object> item(HashMap<String, Object> from, String value, String title) {
        HashMap<String, Object> m = new HashMap<>(from);
        m.put(VALUE, value); m.put("item_title", title); m.put("item_title_resid", 0); // with an id the app would load the old title again
        return m;
    }

    /** RAW menu: RAW+JPG, RAW, JPG. No SuperRAW. Runs each time the app rebuilds that menu. */
    static void menu(UIListPreference p) {
        p.filterUnSupportValues(Arrays.asList("0", RAW));
        List<HashMap<String, Object>> l = new ArrayList<>();
        for (HashMap<String, Object> m : p.getDataItems()) {
            if (RAW.equals(m.get(VALUE))) { l.add(item(m, RAW, "RAW+JPG")); l.add(item(m, ONLY, "RAW")); } else l.add(m);
        }
        p.setLocalData(l); menu = new WeakReference<>(p);
    }

    /** The selected menu entry. null: the app looks it up itself. */
    public static HashMap<String, Object> item(UIListPreference p) {
        try {
            if (!KEY.equals(p.getKey()) || !only() || !RAW.equals(p.getValue())) return null;
            for (HashMap<String, Object> m : p.getDataItems()) if (ONLY.equals(m.get(VALUE))) return m;
        } catch (Throwable t) { Log.w(TAG, "raw item", t); }
        return null;
    }

    /** A menu entry was tapped. Returns the value the app stores. */
    public static String pick(CameraPreference p, String value) {
        try {
            if (!KEY.equals(p.getKey()) || !RAW.equals(value) && !ONLY.equals(value)) return value;
            boolean was = only(), same = RAW.equals(p.getValue());
            save(ONLY.equals(value));
            RawPresenter b = button == null ? null : button.get();
            if (same && was != only() && b != null) {                      // nothing changes for the app, so it does not redraw the button
                PreferenceList l = new PreferenceList(); l.put(KEY, p); b.onSettingChanged(l);
            }
        } catch (Throwable t) { Log.w(TAG, "raw pick", t); }
        return ONLY.equals(value) ? RAW : value;
    }

    /** The button in the top bar was redrawn. The app has no RAW+JPG icon, so draw one in the colour of its RAW icon. */
    public static void button(View v, RawPresenter b) {
        try {
            button = new WeakReference<>(b);
            UIListPreference p = menu == null ? null : menu.get();
            Drawable stock = v instanceof ImageView ? ((ImageView) v).getDrawable() : null;
            if (stock == null || p == null || only() || !RAW.equals(p.getValue())) return;
            int w = stock.getIntrinsicWidth(), h = stock.getIntrinsicHeight(), color = 0, s = h * 7 / 5;
            if (w <= 0 || h <= 0) return;
            Bitmap pic = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); pic.setDensity(0);
            int[] px = new int[w * h];
            stock.setBounds(0, 0, w, h); stock.draw(new Canvas(pic)); pic.getPixels(px, 0, w, 0, 0, w, h);
            for (int x : px) if (x >>> 24 > color >>> 24) color = x;
            pic = Bitmap.createBitmap(s, s, Bitmap.Config.ARGB_8888); pic.setDensity(0); Canvas c = new Canvas(pic);   // two lines need more room than the icon
            Paint t = new Paint(1); t.setTextAlign(Paint.Align.CENTER); t.setColor(color | 0xff000000); t.setTypeface(Typeface.create(Typeface.DEFAULT, 600, false)); t.setTextSize(h * 0.41f);
            c.drawText("RAW", s / 2f, s / 2f - h * 0.055f, t); c.drawText("+JPG", s / 2f, s / 2f + h * 0.345f, t);
            ((ImageView) v).setImageDrawable(new BitmapDrawable(v.getResources(), pic));
        } catch (Throwable t) { Log.w(TAG, "raw button", t); }
    }

    // ---- saving ----
    private static final class Shot { Uri uri; String path; ThumbnailAddition pending; }
    private static final Map<Long, Shot> shots = new LinkedHashMap<Long, Shot>() {
        @Override protected boolean removeEldestEntry(Map.Entry<Long, Shot> o) { return size() > 200; }
    };

    private static boolean active() {
        UIListPreference p = menu == null ? null : menu.get();
        return only() && p != null && RAW.equals(p.getValue()) && "advanced".equals(Iq.module());
    }

    private static d lastDng;

    /** A save request was created. The first one of a photo decides for all of them. */
    public static void made(d r) {
        try {
            PhotoStorageBundle b = r.mPhotoStorageBundle; long id = b.F(); Shot s; d raw;
            synchronized (shots) {
                if (r instanceof e) { lastDng = r; return; }
                if (!shots.containsKey(id)) shots.put(id, active() ? new Shot() : null);
                s = shots.get(id);
                if (r instanceof f) raw = null; else { raw = lastDng; lastDng = null; }
            }
            if (s == null) return;
            r.x200uShot = s;
            if (raw != null && raw.mPhotoStorageBundle.a0() == b.a0()) { s.path = raw.mPhotoStorageBundle.d(); raw.x200uShot = s; hold(raw, s); }
            else if (!(r instanceof f)) { r.x200uShot = null; Log.w(TAG, "raw only: no DNG for photo " + id + ", keeping the JPG", null); }   // e.g. switched to JPG right after the shutter
        } catch (Throwable t) { Log.w(TAG, "raw made", t); }
    }

    /** true for the JPG requests of a RAW photo: they write nothing. */
    public static boolean skip(d r) { return r.x200uShot != null && !(r instanceof e); }
    /** The result of a DNG request was filled in. The DNG of a RAW photo goes to the gallery button. Stock: only onto the lock screen's list. */
    public static void dng(d r, StorageCompleteModel m) { if (r.x200uShot != null) { m.M(true); m.N(false); } }

    private static void hold(d r, Shot s) {
        if (!(r.mCallback instanceof k)) return;
        Handler h = new Handler(Looper.getMainLooper());
        h.post(() -> { s.pending = ((k) r.mCallback).mThumbnailAddition; if (s.pending != null) s.pending.increasePendingCount(); });
        h.postDelayed(() -> release(s), 60000);                             // in case the DNG never comes
    }
    private static void release(Shot s) {
        if (s.pending != null) s.pending.decreasePendingCount();
        s.pending = null;
    }

    /** File the photo ends up in, reported to the gallery app when the exposure starts. */
    public static String path(PhotoStorageBundle b) {
        Shot s; synchronized (shots) { s = shots.get(b.F()); }
        return s != null && s.path != null ? s.path : b.d();
    }

    /** A request reports its result (main thread). Returns true if this was done here. */
    public static boolean done(d r) {
        if (!skip(r)) return false;
        report(r, (Shot) r.x200uShot);
        return true;
    }

    /** The DNG request has reported its result (main thread). */
    public static void saved(d r) {
        Shot s = (Shot) r.x200uShot;
        if (s == null) return;
        s.uri = r.storageCompleteModel.k(); release(s);
        Log.i(TAG, "raw only: " + s.path + " " + s.uri);
    }
    private static void report(d r, Shot s) {
        try {
            StorageCompleteModel m = r.storageCompleteModel;
            r.fillStorageCompleteModelData(m);
            m.T(s.uri); if (s.path != null) m.P(s.path);
            if (!(r instanceof f)) m.M(false);
            r.mCallback.onStoreCompleted(m);
        } catch (Throwable t) { Log.w(TAG, "raw report", t); }
    }
}
