package x200ucameramod;

import android.app.Dialog;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.drawable.GradientDrawable;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** x200u-camera-mod: the page "Audio" (Settings, Pro features). Drawn here, in the look of the app's own settings pages. The values are in Audio.java. */
final class AudioPage extends Dialog {
    private static final int BLACK_FULLSCREEN = 0x0103000a, CARD = 0xff1f1f1f, LINE = 0xff333333, TEXT = 0xffffffff, SOFT = 0xffa0a0a0, YELLOW = 0xffffd85c, OFF = 0xff8c8c8c;
    private static final int FILL = -1, WRAP = -2, CENTER_V = 16, CENTER = 17, RIGHT = 5;
    private static AudioPage shown;
    private final Context c;
    private final float dp;
    private final int[] g = Audio.gains();
    private Slider level;
    private Curve curve;
    private TextView total;
    private final Slider[] bands = new Slider[Audio.BANDS];

    static void open(Context c) { close(); shown = new AudioPage(c); shown.show(); }
    /** The app goes to the background. */
    static void close() { AudioPage p = shown; shown = null; if (p != null && p.isShowing()) p.dismiss(); }

    private AudioPage(Context c) {
        super(c, BLACK_FULLSCREEN);
        this.c = c; dp = c.getResources().getDisplayMetrics().density;
        LinearLayout page = column();
        page.setBackgroundColor(0xff000000); 
        LinearLayout head = new LinearLayout(c);
        head.setGravity(CENTER_V); head.setPadding(0, px(30), 0, 0);
        View back = new Back(c); back.setContentDescription("Back"); back.setOnClickListener(v -> dismiss());
        head.addView(back, new LinearLayout.LayoutParams(px(55), FILL));
        TextView title = text(Audio.TITLE, 16, TEXT); title.setTypeface(null, 1); head.addView(title, new LinearLayout.LayoutParams(WRAP, WRAP));
        page.addView(head, new LinearLayout.LayoutParams(FILL, px(87)));               // the title sits where the app's pages have it, below the status bar
        LinearLayout body = column();
        body.setPadding(px(24), 0, px(24), px(40));
        ScrollView scroll = new ScrollView(c); scroll.addView(body, new ViewGroup.LayoutParams(FILL, WRAP));
        page.addView(scroll, new LinearLayout.LayoutParams(FILL, 0, 1));

        body.addView(label("Level"));
        LinearLayout a = card(body);
        a.addView(toggle("Lock audio level", "Pro video always records at the level below. The bar in the viewfinder only shows the sound and cannot be moved", Audio.locked(), on -> { Audio.lock(on); level.set(Audio.level()); }));
        a.addView(line());
        TextView value = text("", 14, TEXT); value.setGravity(RIGHT);
        LinearLayout row = new LinearLayout(c); row.setPadding(px(14), px(14), px(14), 0);
        row.addView(text("Recording level", 15, TEXT), new LinearLayout.LayoutParams(0, WRAP, 1)); row.addView(value, new LinearLayout.LayoutParams(WRAP, WRAP));
        a.addView(row);
        level = new Slider(c, false, 0, 100, "Recording level", v -> value.setText("" + v), Audio::level);
        level.set(Audio.level());
        a.addView(level, new LinearLayout.LayoutParams(FILL, px(56)));

        body.addView(label("Processing"));
        LinearLayout w = card(body);
        w.addView(toggle("Wind noise reduction", "If this is off, the low rumble of wind stays in the recording", Audio.wind(), Audio::wind));

        body.addView(label("Equalizer"));
        LinearLayout e = card(body);
        e.addView(toggle("Equalizer", "Changes the recorded sound, not only the playback", Audio.eq(), on -> { Audio.eq(on); enable(on); }));
        e.addView(line());
        curve = new Curve(c); e.addView(curve, new LinearLayout.LayoutParams(FILL, px(110)));
        LinearLayout five = new LinearLayout(c); five.setPadding(px(6), 0, px(6), 0);
        for (int i = 0; i < Audio.BANDS; i++) {
            final int n = i;
            LinearLayout one = column();
            TextView db = text("", 13, TEXT); db.setGravity(CENTER); one.addView(db);
            bands[i] = new Slider(c, true, -Audio.MAX, Audio.MAX, Audio.NAMES[i], v -> { db.setText((v > 0 ? "+" : "") + v + " dB"); g[n] = v; changed(); }, v -> Audio.gains(g));
            one.addView(bands[i], new LinearLayout.LayoutParams(FILL, px(170)));
            TextView name = text(Audio.NAMES[i], 12, TEXT); name.setGravity(CENTER); one.addView(name);
            int f = Audio.FREQ[i]; TextView hz = text((i == 0 ? "below " : i == Audio.BANDS - 1 ? "above " : "") + (f < 1000 ? f + " Hz" : (f % 1000 == 0 ? "" + f / 1000 : "" + f / 1000.0) + " kHz"), 11, SOFT); hz.setGravity(CENTER); one.addView(hz);
            five.addView(one, new LinearLayout.LayoutParams(0, WRAP, 1));
        }
        e.addView(five);
        total = text("", 12, SOFT); total.setPadding(px(14), px(16), px(14), px(6)); e.addView(total);
        e.addView(line());
        TextView flat = text("Reset equalizer", 15, YELLOW); flat.setPadding(px(14), px(16), px(14), px(16));
        flat.setOnClickListener(v -> { for (Slider s : bands) s.set(0); Audio.gains(g); });
        e.addView(flat);
        int[] saved = g.clone(); for (int i = 0; i < Audio.BANDS; i++) bands[i].set(saved[i]);
        enable(Audio.eq());
        WindowManager.LayoutParams p = getWindow().getAttributes(); p.layoutInDisplayCutoutMode = 1; getWindow().setAttributes(p);   // use the area beside the front camera
        setContentView(page);
    }

    private void changed() {
        if (curve == null || total == null) return;
        curve.invalidate(); int n = Audio.cut(g);
        total.setText(n == 0 ? "Total volume unchanged. No band is raised" : "Total volume -" + n + " dB, set automatically, so that raised bands cannot clip");
    }
    private void enable(boolean on) { for (Slider s : bands) s.setAlpha(on ? 1 : 0.4f); curve.setAlpha(on ? 1 : 0.4f); total.setAlpha(on ? 1 : 0.4f); }

    private int px(float d) { return Math.round(d * dp); }
    private LinearLayout column() { LinearLayout l = new LinearLayout(c); l.setOrientation(1); return l; }
    private TextView text(String s, float size, int color) { TextView t = new TextView(c); t.setText(s); t.setTextSize(size); t.setTextColor(color); return t; }
    private TextView label(String s) { TextView t = text(s, 12, SOFT); t.setPadding(px(3), px(18), 0, px(10)); return t; }
    private View line() { View v = new View(c); v.setBackgroundColor(LINE); LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(FILL, 1); p.leftMargin = px(14); v.setLayoutParams(p); return v; }
    private LinearLayout card(LinearLayout to) {
        LinearLayout l = column(); GradientDrawable b = new GradientDrawable(); b.setColor(CARD); b.setCornerRadius(px(16)); l.setBackground(b);
        to.addView(l, new LinearLayout.LayoutParams(FILL, WRAP)); return l;
    }
    private interface Yes { void set(boolean on); }
    private interface Num { void set(int v); }

    private View toggle(String title, String hint, boolean on, Yes to) {
        LinearLayout r = new LinearLayout(c); r.setGravity(CENTER_V); r.setPadding(px(14), px(14), px(10), px(14));
        LinearLayout t = column(); t.addView(text(title, 15, TEXT));
        TextView h = text(hint, 11.5f, SOFT); h.setPadding(0, px(3), px(12), 0); t.addView(h);
        r.addView(t, new LinearLayout.LayoutParams(0, WRAP, 1));
        Knob k = new Knob(c, title, on); r.addView(k, new LinearLayout.LayoutParams(px(38), px(28)));
        r.setOnClickListener(v -> { k.turn(!k.on); to.set(k.on); });
        return r;
    }

    // setNightMode(0), as in the app's own switches: else the phone lightens the black parts
    private final class Knob extends View {
        private final Paint p = new Paint(1); private final String name; boolean on;
        Knob(Context c, String name, boolean on) { super(c); this.name = name; setNightMode(0); turn(on); }
        void turn(boolean b) { on = b; setContentDescription(name + (b ? " on" : " off")); invalidate(); }
        @Override protected void onDraw(Canvas k) {
            float w = getWidth(), m = getHeight() / 2f, r = px(7.5f), x = on ? w - r - px(3) : r + px(3);
            p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.ROUND);
            if (on) { p.setColor(0xff5c4f27); p.setStrokeWidth(px(10)); k.drawLine(px(8), m, w - px(8), m, p); }
            else { p.setColor(OFF); p.setStrokeWidth(px(17)); k.drawLine(px(11), m, w - px(11), m, p); p.setColor(CARD); p.setStrokeWidth(px(13)); k.drawLine(px(11), m, w - px(11), m, p); }
            p.setStyle(Paint.Style.FILL); p.setColor(0xff000000); k.drawCircle(x, m, r, p);
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(px(2.5f)); p.setColor(on ? YELLOW : OFF); k.drawCircle(x, m, r, p);
        }
    }

    private final class Back extends View {
        private final Paint p = new Paint(1);
        Back(Context c) { super(c); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(px(1.8f)); p.setStrokeCap(Paint.Cap.ROUND); p.setColor(TEXT); }
        @Override protected void onDraw(Canvas k) { float x = px(25.5f), m = getHeight() / 2f, d = px(7); k.drawLine(x, m, x + d, m - d, p); k.drawLine(x, m, x + d, m + d, p); }
    }

    /** see: while the finger moves. save: when it lifts. */
    private final class Slider extends View {
        private final Paint p = new Paint(1); private final boolean tall; private final int lo, hi; private final String name; private final Num see, save; private int v; private float from; private int was;
        Slider(Context c, boolean tall, int lo, int hi, String name, Num see, Num save) { super(c); setNightMode(0); this.tall = tall; this.lo = lo; this.hi = hi; this.name = name; this.see = see; this.save = save; }
        void set(int n) { v = Math.max(lo, Math.min(hi, n)); setContentDescription(name + " " + v); see.set(v); invalidate(); }
        private float length() { return tall ? getHeight() - px(36) : getWidth() - px(44); }
        private float at(int n) { float f = (n - lo) / (float) (hi - lo); return tall ? px(18) + (1 - f) * length() : px(22) + f * length(); }
        /** The band sliders move by the distance of the finger, so touching one does not change it. The level jumps to the finger. */
        @Override public boolean onTouchEvent(MotionEvent e) {
            int a = e.getActionMasked(); float f = tall ? -e.getY() : e.getX();
            if (a == 0) { getParent().requestDisallowInterceptTouchEvent(true); from = f; was = v; }
            if (a == 0 || a == 2) { int n = tall ? was + Math.round((f - from) / length() * (hi - lo)) : lo + Math.round((f - px(22)) / length() * (hi - lo)); n = Math.max(lo, Math.min(hi, n)); if (n != v) set(n); }
            if (a == 1 || a == 3) save.set(v);
            return true;
        }
        private void bar(Canvas k, float a, float b, int color) { p.setColor(color); float m = (tall ? getWidth() : getHeight()) / 2f; if (tall) k.drawLine(m, a, m, b, p); else k.drawLine(a, m, b, m, p); }
        @Override protected void onDraw(Canvas k) {
            p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeWidth(px(4));
            float x = at(v), m = (tall ? getWidth() : getHeight()) / 2f;
            bar(k, at(lo), at(hi), 0xff454545); bar(k, at(tall ? 0 : lo), x, YELLOW);
            p.setStyle(Paint.Style.FILL); p.setColor(0xff000000); k.drawCircle(tall ? m : x, tall ? x : m, px(9), p);
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(px(3)); p.setColor(YELLOW); k.drawCircle(tall ? m : x, tall ? x : m, px(9), p);
        }
    }

    /** The five bands together, 20 Hz to 20 kHz. Bright: what is recorded, with the automatic total volume. Dark: the bands alone. */
    private final class Curve extends View {
        private final Paint p = new Paint(1);
        Curve(Context c) { super(c); setNightMode(0); }
        private float y(double db) { float h = getHeight() / 2f; return (float) (h - Math.max(-1, Math.min(1, db / 24)) * (h - px(8))); }
        private void draw(Canvas k, double shift, int color, float width) {
            Path q = new Path(); float x0 = px(14), w = getWidth() - px(28);
            for (int i = 0; i <= 120; i++) { float x = x0 + w * i / 120, y = y(Audio.curve(g, 20 * Math.pow(1000, i / 120.0)) + shift); if (i == 0) q.moveTo(x, y); else q.lineTo(x, y); }
            p.setColor(color); p.setStrokeWidth(px(width)); k.drawPath(q, p);
        }
        @Override protected void onDraw(Canvas k) {
            p.setStyle(Paint.Style.STROKE); p.setColor(LINE); p.setStrokeWidth(1);
            for (int d = -12; d <= 12; d += 12) k.drawLine(px(14), y(d), getWidth() - px(14), y(d), p);
            int n = Audio.cut(g); if (n > 0) draw(k, 0, 0xff6b5f38, 1.2f);
            draw(k, -n, YELLOW, 2);
        }
    }
}
