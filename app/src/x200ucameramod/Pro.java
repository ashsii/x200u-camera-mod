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
import java.lang.reflect.Method;
import java.util.Arrays;

/** x200u-camera-mod: Pro mode reads the rear sensors in 14-bit DCG at 4:3. Called from small hooks that app/build.py inserts. */
public final class Pro {
    private static final String TAG = "x200u-camera-mod";
    private static final int BLACK = 1024, WHITE = 16368; // LYT-818 clips at 16368, HP9 at 16382

    /** Rear Pro video at 1080p ("6") or 4K ("8"), up to 60 fps. 8K, 120 and 240 fps have no 14-bit sensor mode. */
    private static boolean video(ISettingManager m) {
        try {
            if (!"video_advanced".equals(m.getCurrentModuleId().getModuleId()) || m.getCurrentCameraId().isFront()) return false;
            String q = m.getSettingValueFromKey("pref_video_advanced_quality_key");
            String f = m.getSettingValueFromKey("pref_video_advanced_frame_rate");
            return ("6".equals(q) || "8".equals(q)) && Integer.parseInt(f) <= 60;
        } catch (Throwable t) { Log.w(TAG, "video", t); return false; }
    }

    /** 4:3 recording size, or null to keep the stock size. */
    public static Size videoSize(ISettingManager m) {
        if (!video(m)) return null;
        return "6".equals(m.getSettingValueFromKey("pref_video_advanced_quality_key")) ? new Size(1920, 1440) : new Size(4080, 3072);
    }
    public static Size previewSize(ISettingManager m) { return video(m) ? new Size(1440, 1080) : null; }
    public static Rect previewArea(ISettingManager m) { return video(m) ? SizeUtil.getPreviewArea(0) : null; }

    /** DNG levels: 10-bit data never exceeds 1023, 14-bit data has its black level at 1024. */
    public static CameraCharacteristics dng(RawPhotoStorageBundle raw, CameraCharacteristics c, CaptureResult r) {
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

    /** RAW menu keeps "RAW" and "JPG", drops "SuperRAW". Runs each time the app rebuilds that menu. */
    public static void rawMenu(UIListPreference p) {
        try { p.filterUnSupportValues(Arrays.asList("0", "1")); } catch (Throwable t) { Log.w(TAG, "rawMenu", t); }
    }
}
