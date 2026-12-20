package com.home.tvlauncher;

import android.content.res.TypedArray;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Handler;
import android.os.Looper;
import android.service.dreams.DreamService;
import android.util.TypedValue;
import android.view.Gravity;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextClock;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Seoul slideshow screensaver for the Mi TV build: free photos and Lumen's neon pictures,
 * slow zoom and cross-fade, a neon-pink clock and the photo's credit in a corner.
 * The pictures and their credits are listed in res/values/screensaver.xml.
 * Low-RAM friendly: pictures are decoded at screen size and only two are kept at a time.
 */
public class KpopDream extends DreamService {
    @Override
    protected void attachBaseContext(android.content.Context base) {
        super.attachBaseContext(Lang.wrap(base));
    }

    private static final long SHOW_MS = 20_000, FADE_MS = 1_500;
    private static final int PINK = 0xFFFF4FA3;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final List<Integer> order = new ArrayList<>();
    private int[] pictures;
    private String[] credits;
    private int next;
    private FrameLayout root;
    private ImageView front, back;
    private TextView credit;
    private LinearLayout clock;

    private final Runnable step = new Runnable() {
        @Override public void run() {
            showNext();
            handler.postDelayed(this, SHOW_MS);
        }
    };

    @Override
    public void onAttachedToWindow() {
        super.onAttachedToWindow();
        setInteractive(false);
        setFullscreen(true);
        setScreenBright(true);

        TypedArray a = getResources().obtainTypedArray(R.array.ss_photos);
        pictures = new int[a.length()];
        for (int i = 0; i < pictures.length; i++) pictures[i] = a.getResourceId(i, 0);
        a.recycle();
        credits = getResources().getStringArray(R.array.ss_credits);
        for (int i = 0; i < pictures.length; i++) order.add(i);
        Collections.shuffle(order);

        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        back = picture();
        front = picture();
        root.addView(back, new FrameLayout.LayoutParams(-1, -1));
        root.addView(front, new FrameLayout.LayoutParams(-1, -1));

        // Darker corners so the clock and the credit stay readable on bright photos.
        android.view.View shade = new android.view.View(this);
        shade.setBackground(new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{0x00000000, 0x00000000, 0x99000000}));
        root.addView(shade, new FrameLayout.LayoutParams(-1, -1));

        clock = new LinearLayout(this);
        clock.setOrientation(LinearLayout.VERTICAL);
        clock.setGravity(Gravity.END);
        TextClock time = new TextClock(this);
        time.setFormat12Hour("h:mm");
        time.setFormat24Hour("HH:mm");
        time.setTextColor(Color.WHITE);
        time.setTextSize(TypedValue.COMPLEX_UNIT_SP, 64);
        time.setTypeface(Typeface.create("sans-serif-light", Typeface.NORMAL));
        time.setShadowLayer(dp(16), 0, 0, 0xE6FF4FA3);
        clock.addView(time);
        TextView hello = new TextView(this);
        hello.setText(R.string.kr_day);              // 안녕하세요
        hello.setTextColor(0xFFFF7CC0);
        hello.setTextSize(TypedValue.COMPLEX_UNIT_SP, 22);
        hello.setShadowLayer(dp(10), 0, 0, PINK);
        clock.addView(hello);
        FrameLayout.LayoutParams cl = new FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM | Gravity.END);
        cl.setMargins(0, 0, dp(48), dp(40));
        root.addView(clock, cl);

        credit = new TextView(this);
        credit.setTextColor(0x99FFFFFF);
        credit.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
        credit.setShadowLayer(dp(4), 0, dp(1), 0xCC000000);
        FrameLayout.LayoutParams crl = new FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM | Gravity.START);
        crl.setMargins(dp(48), 0, 0, dp(24));
        root.addView(credit, crl);

        setContentView(root);
    }

    private ImageView picture() {
        ImageView v = new ImageView(this);
        v.setScaleType(ImageView.ScaleType.CENTER_CROP);
        v.setAlpha(0f);
        return v;
    }

    @Override
    public void onDreamingStarted() {
        super.onDreamingStarted();
        root.post(step);
    }

    @Override
    public void onDreamingStopped() {
        handler.removeCallbacks(step);
        super.onDreamingStopped();
    }

    @Override
    public void onDetachedFromWindow() {
        handler.removeCallbacks(step);
        release(front);
        release(back);
        super.onDetachedFromWindow();
    }

    private void showNext() {
        if (pictures.length == 0) return;
        int i = order.get(next % order.size());
        next++;
        Bitmap bm = decode(pictures[i]);
        if (bm == null) return;

        // The old front becomes the back; the new picture fades in over it, slowly zooming.
        ImageView old = front;
        front = back;
        back = old;
        release(front);
        front.setImageBitmap(bm);
        front.bringToFront();
        clock.bringToFront();
        credit.bringToFront();
        front.setScaleX(1f);
        front.setScaleY(1f);
        front.setAlpha(0f);
        // One ViewPropertyAnimator per view: fade with it, zoom with a separate ObjectAnimator
        // (two animate() calls in a row would merge and share one duration).
        front.animate().alpha(1f).setStartDelay(0).setDuration(FADE_MS).start();
        android.animation.ObjectAnimator zoom = android.animation.ObjectAnimator.ofPropertyValuesHolder(front,
                android.animation.PropertyValuesHolder.ofFloat(android.view.View.SCALE_X, 1f, 1.08f),
                android.animation.PropertyValuesHolder.ofFloat(android.view.View.SCALE_Y, 1f, 1.08f));
        zoom.setDuration(SHOW_MS + FADE_MS);
        zoom.setInterpolator(new android.view.animation.LinearInterpolator());
        zoom.start();
        front.setTag(zoom);
        back.animate().alpha(0f).setStartDelay(FADE_MS).setDuration(FADE_MS).start();
        credit.setText(i < credits.length ? credits[i] : "");
    }

    /** Decoded at about screen size: a 4000-pixel photo would not fit in the Mi TV's memory. */
    private Bitmap decode(int res) {
        android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
        int sw = Math.max(dm.widthPixels, dm.heightPixels), sh = Math.min(dm.widthPixels, dm.heightPixels);
        BitmapFactory.Options b = new BitmapFactory.Options();
        b.inJustDecodeBounds = true;
        b.inScaled = false;
        BitmapFactory.decodeResource(getResources(), res, b);
        int sample = 1;
        while (b.outWidth / (sample * 2) >= sw && b.outHeight / (sample * 2) >= sh) sample *= 2;
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inScaled = false;
        o.inSampleSize = sample;
        try {
            return BitmapFactory.decodeResource(getResources(), res, o);
        } catch (OutOfMemoryError e) {
            return null;
        }
    }

    private static void release(ImageView v) {
        v.animate().cancel();
        if (v.getTag() instanceof android.animation.Animator) ((android.animation.Animator) v.getTag()).cancel();
        v.setTag(null);
        android.graphics.drawable.Drawable d = v.getDrawable();
        v.setImageDrawable(null);
        if (d instanceof android.graphics.drawable.BitmapDrawable) {
            Bitmap bm = ((android.graphics.drawable.BitmapDrawable) d).getBitmap();
            if (bm != null && !bm.isRecycled()) bm.recycle();
        }
    }

    private int dp(float v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
