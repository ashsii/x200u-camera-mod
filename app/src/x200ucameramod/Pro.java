package x200ucameramod;

import android.graphics.Rect;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CaptureResult;
import android.hardware.camera2.params.BlackLevelPattern;
import android.util.Log;
import android.util.Size;
import com.android.camera.setting.api.ISettingManager;
import com.android.camera.setting.preference.UIListPreference;
import com.android.camera.storage_ext.photo.bundle.RawPhotoStorageBundle;
import com.android.camera.utils.SizeUtil;
import com.android.vcamera.backend.util.CameraNativeMetaUtil;
import com.android.vcamera.core.vif.vcf.util.ReflectUtil;
import java.lang.ref.WeakReference;
import java.lang.reflect.Method;

/** x200u-camera-mod: Pro mode reads the sensors at 4:3, the rear ones in 14-bit DCG. Called from small hooks that app/build.py inserts. */
public final class Pro {
    private static final String TAG = "x200u-camera-mod";
    private static final int BLACK = 1024, WHITE = 16368; // LYT-818 clips at 16368, HP9 at 16382

    /** Pro video at 1080p ("6") or 4K ("8"), up to 60 fps, front camera up to 30 fps. The sensors have no 4:3 mode for more. */
    private static boolean video(ISettingManager m) {
        try {
            if (app.get() != m) app = new WeakReference<>(m);
            if (!"video_advanced".equals(m.getCurrentModuleId().getModuleId())) return false;
            String q = m.getSettingValueFromKey("pref_video_advanced_quality_key");
            String f = m.getSettingValueFromKey("pref_video_advanced_frame_rate");
            return ("6".equals(q) || "8".equals(q)) && Integer.parseInt(f) <= (m.getCurrentCameraId().isFront() ? 30 : 60);
        } catch (Throwable t) { Log.w(TAG, "video", t); return false; }
    }

    /** The same for places in the app that have no settings at hand (Gate.java). The app asks for the sizes below before it shows a picture, so the settings are known by then. */
    private static volatile WeakReference<ISettingManager> app = new WeakReference<>(null);
    static boolean gate() { ISettingManager m = app.get(); return m != null && video(m); }

    /** 4:3 recording size, or null to keep the stock size. */
    public static Size videoSize(ISettingManager m) {
        if (!video(m)) return null;
        return "6".equals(m.getSettingValueFromKey("pref_video_advanced_quality_key")) ? new Size(1920, 1440) : new Size(4080, 3072);
    }
    public static Size previewSize(ISettingManager m) { return video(m) ? new Size(1440, 1080) : null; }
    public static Rect previewArea(ISettingManager m) { return video(m) ? SizeUtil.getPreviewArea(0) : null; }

    /** DNG levels: 10-bit data never exceeds 1023, 14-bit data has its black level at 1024. */
    public static CameraCharacteristics dng(RawPhotoStorageBundle raw, CameraCharacteristics c, CaptureResult r) {
        gain(r);
        try {
            byte[] d = raw.J();
            int max = 0;
            for (int i = 1; i < d.length; i += 2 * 97) max = Math.max(max, (d[i] & 255) << 8 | d[i - 1] & 255);
            Log.i(TAG, "dng sampled max " + max);
            if (max <= 1023) return c;
            CameraCharacteristics n = CameraNativeMetaUtil.createCameraCharacteristics(c);
            if (n == null) return c;
            Class<?> meta = Class.forName("android.hardware.camera2.impl.CameraMetadataNative");
            Object cn = ReflectUtil.getField("android.hardware.camera2.CameraCharacteristics", n, "mProperties");
            Method cs = ReflectUtil.getPublicMethod(meta, "set", CameraCharacteristics.Key.class, Object.class);
            cs.invoke(cn, CameraCharacteristics.SENSOR_INFO_WHITE_LEVEL, WHITE);
            cs.invoke(cn, CameraCharacteristics.SENSOR_BLACK_LEVEL_PATTERN, new BlackLevelPattern(new int[] {BLACK, BLACK, BLACK, BLACK}));
            Object rn = ReflectUtil.getField("android.hardware.camera2.CaptureResult", r, "mResults");
            Method rs = ReflectUtil.getPublicMethod(meta, "set", CaptureResult.Key.class, Object.class);
            rs.invoke(rn, CaptureResult.SENSOR_DYNAMIC_WHITE_LEVEL, WHITE);
            rs.invoke(rn, CaptureResult.SENSOR_DYNAMIC_BLACK_LEVEL, new float[] {BLACK, BLACK, BLACK, BLACK});
            return n;
        } catch (Throwable t) { Log.w(TAG, "dng", t); return c; }
    }

    /**
     * Android writes the DNG's BaselineExposure as log2(boost / 100) and one of its two ISO fields from vivo's own tag. For 50 MP frames of the front
     * camera (High Resolution, and the summed 12.5 MP photo) the driver reports a boost of 0, and with manual ISO also 0 in that tag. The DNG then had
     * -21474836 stops, and Lightroom showed it black. The boost is the gain above what the sensor does, which is ISO 3225 on the front
     * (read from the 12.5 MP photos, where the driver reports it).
     */
    private static final int FRONT_MAX = 3225;
    private static final CaptureResult.Key<Integer> PRO_ISO = new CaptureResult.Key<>("vivo.feedback.proModeSensitivity", Integer.class);   // declared as an integer, holds the bits of a float
    private static void gain(CaptureResult r) {
        try {
            Integer boost = r.get(CaptureResult.CONTROL_POST_RAW_SENSITIVITY_BOOST), iso = r.get(CaptureResult.SENSOR_SENSITIVITY);
            Integer pro = null; try { pro = r.get(PRO_ISO); } catch (Throwable t) { Log.w(TAG, "dng iso", t); }
            int b = boost != null && boost > 0 ? boost : Math.max(100, iso == null ? 100 : Math.round(iso * 100f / FRONT_MAX));
            Log.i(TAG, "dng boost " + boost + " to " + b + ", ISO " + iso + ", pro ISO " + (pro == null ? "none" : Float.intBitsToFloat(pro)));
            Object n = ReflectUtil.getField("android.hardware.camera2.CaptureResult", r, "mResults");
            Method set = ReflectUtil.getPublicMethod(Class.forName("android.hardware.camera2.impl.CameraMetadataNative"), "set", CaptureResult.Key.class, Object.class);
            if (boost == null || boost != b) set.invoke(n, CaptureResult.CONTROL_POST_RAW_SENSITIVITY_BOOST, b);
            if (pro != null && Float.intBitsToFloat(pro) < 1 && iso != null) set.invoke(n, PRO_ISO, Float.floatToIntBits(iso));
        } catch (Throwable t) { Log.w(TAG, "dng gain", t); }
    }

    public static void rawMenu(UIListPreference p) {
        try { Raw.menu(p); } catch (Throwable t) { Log.w(TAG, "rawMenu", t); }
    }
}
