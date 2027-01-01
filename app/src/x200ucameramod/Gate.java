package x200ucameramod;

import android.util.Log;
import android.view.View;
import com.android.camera.res.utils.DimensUtils;

/**
 * x200u-camera-mod: layout of the modes with a 4:3 picture (Pro photo, Pro video in open gate). Stock leaves a gap between the top bar and the picture, and puts
 * the exposure settings, their dials and the zoom bar on the picture. Here the picture starts right below the top bar, like the 16:9 one, and these controls stand
 * in the black space between the picture and the shutter button. They stand there in every Pro mode, so nothing jumps when the picture changes its shape. The row with
 * the shutter button stands lower than stock, in space that was empty, so that the largest dial fits below the picture.
 *
 * The app computes all places once, from a few heights in DimensUtils. picture() changes these heights before that, controls() corrects the results after it.
 * Everything that belongs to the picture then follows by itself.
 */
public final class Gate {
    private static final String TAG = "x200u-camera-mod";
    private static final int METERING = 0x7f0901b6;
    /** How far the controls stand below their stock places, in dp: shutter button, exposure settings, dials, zoom bar. */
    private static final float SHUTTER = 60, ROW = 137, DIAL = 158, ZOOM = 114;
    /** How far the picture moved up, in px. 0 = stock layout (floating window of another app). */
    private static int moved;

    /** Height from the lower edge of the picture to the place where the app lets the row of the shutter button begin. */
    private static int bar() { return moved == 0 ? 0 : moved + px(SHUTTER); }
    private static int px(float dp) { return Math.round(dp * DimensUtils.DENSITY); }

    /** The app has set the heights of the bars. From here to controls() "height of the bottom bar" means everything below the picture. */
    public static void picture() {
        int top = DimensUtils.TOP_BAR_HEIGHT_16_9; moved = Math.max(0, DimensUtils.TOP_BAR_HEIGHT_4_3 - top);
        DimensUtils.TOP_BAR_HEIGHT_4_3 -= moved; DimensUtils.PREVIEW_4_3_BOTTOM -= moved; DimensUtils.BOTTOM_BAR_HEIGHT_4_3 += moved;
    }
    /** The app has computed its places. */
    public static void controls() {
        if (moved == 0) return;
        DimensUtils.BOTTOM_BAR_HEIGHT_4_3 -= bar(); DimensUtils.BOTTOM_BAR_CAPTURE_LAYOUT_MARGIN_TOP += bar(); DimensUtils.BOTTOM_BAR_CAPTURE_LAYOUT_CENTER_MARGIN_TOP += bar();
        DimensUtils.ADVANCED_3A_RADIO_GROUP_LAYOUT_MARGIN_BOTTOM -= moved + px(ROW); DimensUtils.ADVANCED_3A_WHEEL_GROUP_MARGIN_BOTTOM -= moved + px(DIAL);
        Log.i(TAG, "layout: picture " + DimensUtils.TOP_BAR_HEIGHT_4_3 + " to " + DimensUtils.PREVIEW_4_3_BOTTOM + ", moved up " + moved);
    }

    /** Places in the app that compute with the height of the bottom bar but mean the lower edge of the picture. */
    public static int below(int bar) { return bar + bar(); }

    private static boolean pro() { return moved != 0 && Modes.pro(Front.module()); }
    /** The zoom bar and its ruler: how far the app puts them higher in Pro than in other modes. */
    public static int zoom(int stock) { return pro() ? stock - moved - px(ZOOM) : stock; }
    /** Space that the app leaves for the zoom bar at the lower edge of the picture: no focusing there, and the button "Filters" stands above it. */
    public static int free(int stock) { return pro() ? 0 : stock; }
    /** How far the exposure settings and the zoom bar move down when a recording starts. The shutter button is right below them now. */
    public static float down(float stock) { return pro() ? 0 : stock; }
    public static int down(int stock) { return pro() ? 0 : stock; }

    /** The round zoom dial that opens when the zoom bar is dragged: its middle, and the line below which it is not drawn (stock: lower edge of the picture). */
    public static int dial(int stock) { return pro() ? stock + px(190) : stock; }
    public static int edge(int stock) { return pro() ? stock + px(164) : stock; }

    /**
     * Inside the group of dials. The two sliders for colour temperature and tone stand above the symbols for white balance. Smaller and closer together they fit
     * below the picture. The symbols for metering stand a little higher, away from the exposure settings.
     */
    public static void sliders(View dials, View both, View tone) {
        if (moved == 0) return;
        View metering = dials.findViewById(METERING); if (metering != null) metering.setScrollY(px(16));      // the app animates the translation
        both.setScaleX(0.85f); both.setScaleY(0.85f); both.setTranslationY(px(29)); tone.setTranslationY(-px(10.5f));
    }

    /** Recording time with the phone held sideways: the app adds this to the height of the top bar to get the middle of the 16:9 picture. */
    public static float middle(float stock) { return Pro.gate() ? DimensUtils.PREVIEW_4_3_HEIGHT / 2f : stock; }
}
