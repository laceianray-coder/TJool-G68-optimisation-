package com.joolace.t5jool;

import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.text.InputType;
import android.view.MotionEvent;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.util.Locale;

/**
 * Touch & Custom Buttons Layout Editor (synced with src/t5/t5_touch.cpp).
 * File format: <T5Jool>/home/t5jool/touch_layout_<mode>.txt
 *   idx x y scale       (0..10 core, 11 stick, 12..20 extras, 21..26 custom slots 1..6)
 *   h idx 1             (optional per-button hide flag)
 *   c idx action label  (custom button slot action & label)
 */
final class TouchLayoutView extends View {
    interface Listener {
        void onDone();
        void onCancel();
    }

    private static final float[][] BUTTONS = {
        { 150, 165, 76, 0 }, { 292, 150, 48, 0 }, { 252, 268, 40, 0 }, { 150, 318, 44, 0 }, { 52, 268, 38, 0 },
        { 270, 52, 34, 0 }, { 405, 240, 36, 0 }, { 418, 128, 36, 0 }, { 395, 42, 30, 0 }, { 52, 48, 28, 1 },
        { -52, 48, 28, 1 },
        { 0, 0, 0, 0 },   // 11 = stick
        { -120, 400, 52, 0 }, { -140, 112, 24, 1 }, { -140, 204, 24, 1 }, { -94, 158, 24, 1 }, { -186, 158, 24, 1 },
        { 330, 380, 40, 0 }, // 17 = AIM+FIRE
        { -250, 470, 30, 0 }, { 500, 230, 30, 0 }, { 150, 420, 34, 0 }, // 18=L3, 19=R3, 20=PRONE
        // 21..26 = Custom Slots 1..6
        { 440, 360, 34, 0 }, { -240, 360, 34, 0 }, { 540, 360, 32, 0 },
        { 540, 460, 32, 0 }, { -340, 360, 32, 0 }, { -340, 460, 32, 0 },
    };
    private static final String[] LABELS = {
        "FIRE", "AIM", "RELOAD", "JUMP", "CROUCH", "SWITCH", "KNIFE", "LETHAL",
        "TACTICAL", "PAUSE", "SCORE", "MOVE", "FIRE 2", "UP", "DOWN", "LEFT", "RIGHT",
        "AIM+FIRE", "L3", "R3", "PRONE",
        "DROP", "DIVE", "C3", "C4", "C5", "C6"
    };
    private static final int STICK = 11, CUSTOM_START = 21, CUSTOM_COUNT = 6, COUNT = 27;
    private static final int ACCENT = Color.rgb(222, 52, 40);
    private static final String[] TOOLS = { "Grid", "-", "+", "Custom+", "Hide", "Profile", "Reset", "Cancel", "Done" };

    private static final String[] ACTION_DESCS = {
        "Hidden (Off)",
        "Drop-Shot (Prone + Fire)",
        "Dolphin Dive (Sprint + Prone)",
        "Auto-Sprint Toggle",
        "ADS + Fire",
        "Quick Y-Y Swap",
        "Panic Knife",
        "Open Jool Menu",
        "Custom Command 1",
        "Custom Command 2"
    };
    private static final String[] ACTION_SHORTS = {
        "OFF", "DROP", "DIVE", "RUN", "ADS+F", "Y-Y", "KNIFE", "JOOL", "CMD1", "CMD2"
    };

    private final float mTouchScale;
    private final File mFile;
    private final File mSharedFile;
    private final Listener mListener;
    private final boolean[] mMoved = new boolean[COUNT];
    private final boolean[] mHidden = new boolean[COUNT];
    private final float[] mNx = new float[COUNT], mNy = new float[COUNT], mScale = new float[COUNT];
    private final int[] mCustomAction = { 1, 2, 0, 0, 0, 0 };
    private final String[] mCustomLabel = { "DROP", "DIVE", "C3", "C4", "C5", "C6" };
    private int mSelected = -1, mActiveProfile = 0;
    private boolean mGridSnapping = true;
    private int mDragId = -1, mPinchId = -1;
    private float mOffX, mOffY, mPinchDist0, mPinchScale0, mDragX, mDragY;
    private final Paint mPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF[] mToolRects = new RectF[TOOLS.length];

    TouchLayoutView(Context ctx, float touchScale, String mode, Listener l) {
        super(ctx);
        mTouchScale = touchScale;
        mListener = l;
        mFile = new File(T5Settings.root(), "home/t5jool/touch_layout_" + mode + ".txt");
        mSharedFile = new File(T5Settings.root(), "home/t5jool/touch_layout.txt");
        reset();
        load();
        setBackgroundColor(Color.rgb(16, 14, 15));
        for (int i = 0; i < TOOLS.length; ++i)
            mToolRects[i] = new RectF();
    }

    private void cycleProfile() {
        mActiveProfile = (mActiveProfile + 1) % 4;
        reset();
        if (mActiveProfile == 1) {
            mMoved[0]=true;mNx[0]=0.88f;mNy[0]=0.72f;mScale[0]=1.25f;
            mMoved[1]=true;mNx[1]=0.76f;mNy[1]=0.76f;mScale[1]=1.15f;
            mMoved[17]=true;mNx[17]=0.84f;mNy[17]=0.48f;mScale[17]=1.10f;
        } else if (mActiveProfile == 2) {
            mMoved[3]=true;mNx[3]=0.90f;mNy[3]=0.22f;mScale[3]=1.20f;
            mMoved[0]=true;mNx[0]=0.90f;mNy[0]=0.65f;mScale[0]=1.30f;
            mMoved[1]=true;mNx[1]=0.78f;mNy[1]=0.68f;mScale[1]=1.10f;
            mMoved[12]=true;mNx[12]=0.12f;mNy[12]=0.25f;mScale[12]=1.35f;
        } else if (mActiveProfile == 3) {
            mMoved[12]=true;mNx[12]=0.12f;mNy[12]=0.22f;mScale[12]=1.40f;
            mMoved[1]=true;mNx[1]=0.88f;mNy[1]=0.20f;mScale[1]=1.35f;
            mMoved[17]=true;mNx[17]=0.82f;mNy[17]=0.58f;mScale[17]=1.25f;
            mMoved[3]=true;mNx[3]=0.93f;mNy[3]=0.42f;mScale[3]=1.25f;
            mMoved[4]=true;mNx[4]=0.93f;mNy[4]=0.75f;mScale[4]=1.25f;
            mMoved[20]=true;mNx[20]=0.84f;mNy[20]=0.82f;mScale[20]=1.15f;
            mMoved[2]=true;mNx[2]=0.78f;mNy[2]=0.22f;mScale[2]=1.15f;
            mMoved[5]=true;mNx[5]=0.74f;mNy[5]=0.85f;mScale[5]=1.15f;
            mMoved[6]=true;mNx[6]=0.93f;mNy[6]=0.60f;mScale[6]=1.15f;
        }
    }

    private void reset() {
        for (int i = 0; i < COUNT; ++i) {
            mMoved[i] = false;
            mHidden[i] = false;
            mScale[i] = 1.0f;
        }
        int[] defAct = { 1, 2, 0, 0, 0, 0 };
        String[] defLbl = { "DROP", "DIVE", "C3", "C4", "C5", "C6" };
        for (int k = 0; k < CUSTOM_COUNT; ++k) {
            mCustomAction[k] = defAct[k];
            mCustomLabel[k] = defLbl[k];
        }
    }

    private void load() {
        File src = mFile.isFile() ? mFile : mSharedFile;
        if (!src.isFile())
            return;
        try (BufferedReader r = new BufferedReader(new FileReader(src))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] p = line.trim().split("\\s+");
                if (p.length == 0 || p[0].isEmpty())
                    continue;
                if ("c".equals(p[0]) && p.length >= 3) {
                    int idx = Integer.parseInt(p[1]);
                    int slot = idx - CUSTOM_START;
                    if (slot >= 0 && slot < CUSTOM_COUNT) {
                        int act = Integer.parseInt(p[2]);
                        mCustomAction[slot] = (act >= 0 && act < ACTION_DESCS.length) ? act : 0;
                        mCustomLabel[slot] = p.length >= 4 && !p[3].isEmpty()
                            ? p[3] : ACTION_SHORTS[mCustomAction[slot]];
                    }
                } else if ("h".equals(p[0]) && p.length >= 3) {
                    int idx = Integer.parseInt(p[1]);
                    if (idx >= 0 && idx < COUNT && idx != STICK)
                        mHidden[idx] = Integer.parseInt(p[2]) != 0;
                } else if (p.length >= 4) {
                    int i = Integer.parseInt(p[0]);
                    if (i < 0 || i >= COUNT)
                        continue;
                    float x = Float.parseFloat(p[1]), y = Float.parseFloat(p[2]), sc = Float.parseFloat(p[3]);
                    mMoved[i] = x >= 0;
                    mNx[i] = x;
                    mNy[i] = y;
                    mScale[i] = sc > 0.3f && sc < 3.0f ? sc : 1.0f;
                }
            }
        } catch (Exception ignored) {
        }
    }

    void save() {
        File parent = mFile.getParentFile();
        if (parent != null)
            parent.mkdirs();
        try (FileWriter w = new FileWriter(mFile)) {
            for (int i = 0; i < COUNT; ++i)
                if (mMoved[i] || mScale[i] != 1.0f)
                    w.write(String.format(Locale.US, "%d %.4f %.4f %.3f\n", i, mMoved[i] ? mNx[i] : -1.0f, mNy[i], mScale[i]));
            for (int i = 0; i < COUNT; ++i)
                if (i != STICK && mHidden[i])
                    w.write(String.format(Locale.US, "h %d 1\n", i));
            for (int k = 0; k < CUSTOM_COUNT; ++k) {
                String lbl = mCustomLabel[k] != null && !mCustomLabel[k].isEmpty()
                    ? mCustomLabel[k].replaceAll("\\s+", "_") : ACTION_SHORTS[mCustomAction[k]];
                w.write(String.format(Locale.US, "c %d %d %s\n", CUSTOM_START + k, mCustomAction[k], lbl));
            }
        } catch (Exception ignored) {
        }
    }

    private boolean isShown(int i) {
        if (i < 0 || i >= COUNT) return false;
        if (i != STICK && mHidden[i]) return false;
        if (i >= CUSTOM_START) return mCustomAction[i - CUSTOM_START] != 0;
        return true;
    }

    private String labelFor(int i) {
        if (i >= CUSTOM_START)
            return mCustomLabel[i - CUSTOM_START];
        return LABELS[i];
    }

    private float u() {
        return getHeight() / 720.0f * mTouchScale;
    }

    private float[] item(int i) {
        float W = getWidth(), H = getHeight(), u = u();
        float x, y, r;
        if (i == STICK) {
            x = 210 * u;
            y = H - 200 * u;
            r = 110 * u;
        } else {
            float[] b = BUTTONS[i];
            x = b[0] >= 0 ? W - b[0] * u : -b[0] * u;
            y = b[3] != 0 ? b[1] * u : H - b[1] * u;
            r = b[2] * u;
        }
        if (mMoved[i]) {
            x = mNx[i] * W;
            y = mNy[i] * H;
        }
        return new float[] { x, y, r * mScale[i] };
    }

    private int itemAt(float x, float y) {
        for (int i = COUNT - 1; i >= 0; --i) {
            if (!isShown(i)) continue;
            float[] c = item(i);
            float rr = c[2] * 1.15f;
            if ((x - c[0]) * (x - c[0]) + (y - c[1]) * (y - c[1]) <= rr * rr)
                return i;
        }
        return -1;
    }

    private void layoutTools() {
        float s = getHeight() / 720.0f;
        float[] widths = { 76, 52, 52, 114, 78, 118, 86, 92, 92 };
        float gap = 10 * s;
        float total = -gap;
        for (float w : widths)
            total += w * s + gap;
        float x = (getWidth() - total) / 2;
        for (int i = 0; i < TOOLS.length; ++i) {
            mToolRects[i].set(x, 18 * s, x + widths[i] * s, 72 * s);
            x += widths[i] * s + gap;
        }
    }

    private void rescale(int i, float f) {
        if (i < 0)
            return;
        mScale[i] = Math.max(0.5f, Math.min(2.5f, mScale[i] * f));
    }

    private void openCustomDialog() {
        String[] rows = new String[CUSTOM_COUNT + 3];
        for (int k = 0; k < CUSTOM_COUNT; ++k) {
            rows[k] = "Custom Slot " + (k + 1) + ": " + ACTION_DESCS[mCustomAction[k]] + " [" + mCustomLabel[k] + "]";
        }
        rows[CUSTOM_COUNT] = (mHidden[17] ? "Show" : "Hide") + " AIM+FIRE Button";
        rows[CUSTOM_COUNT + 1] = (mHidden[20] ? "Show" : "Hide") + " Dedicated PRONE Button";
        rows[CUSTOM_COUNT + 2] = (mHidden[18] || mHidden[19] ? "Show" : "Hide") + " L3 / R3 Buttons";
        new AlertDialog.Builder(getContext())
            .setTitle("Custom Buttons & Visibility")
            .setItems(rows, (d, which) -> {
                if (which < CUSTOM_COUNT) {
                    editCustomSlot(which);
                } else if (which == CUSTOM_COUNT) {
                    mHidden[17] = !mHidden[17];
                } else if (which == CUSTOM_COUNT + 1) {
                    mHidden[20] = !mHidden[20];
                } else {
                    boolean hide = !(mHidden[18] || mHidden[19]);
                    mHidden[18] = hide;
                    mHidden[19] = hide;
                }
                invalidate();
            })
            .setNegativeButton("Close", null)
            .show();
    }

    private void editCustomSlot(int slot) {
        new AlertDialog.Builder(getContext())
            .setTitle("Custom Slot " + (slot + 1) + " Action")
            .setSingleChoiceItems(ACTION_DESCS, mCustomAction[slot], (d, act) -> {
                mCustomAction[slot] = act;
                mCustomLabel[slot] = ACTION_SHORTS[act];
                mHidden[CUSTOM_START + slot] = false;
                if (act != 0)
                    mSelected = CUSTOM_START + slot;
                d.dismiss();
                if (act != 0)
                    promptSlotLabel(slot);
                else
                    invalidate();
            })
            .setNegativeButton("Cancel", null)
            .show();
    }

    private void promptSlotLabel(int slot) {
        final EditText input = new EditText(getContext());
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS);
        input.setText(mCustomLabel[slot]);
        input.setSingleLine(true);
        LinearLayout box = new LinearLayout(getContext());
        int pad = Math.round(16 * getResources().getDisplayMetrics().density);
        box.setPadding(pad, pad / 2, pad, 0);
        box.addView(input, new LinearLayout.LayoutParams(-1, -2));
        new AlertDialog.Builder(getContext())
            .setTitle("Button Label (max 6 chars)")
            .setView(box)
            .setPositiveButton("OK", (d, w) -> {
                String txt = input.getText().toString().trim().replaceAll("\\s+", "_");
                if (!txt.isEmpty())
                    mCustomLabel[slot] = txt.length() > 6 ? txt.substring(0, 6) : txt;
                invalidate();
            })
            .setNegativeButton("Keep Default", (d, w) -> invalidate())
            .show();
    }

    @Override
    protected void onDraw(Canvas c) {
        float s = getHeight() / 720.0f;
        layoutTools();
        mPaint.setTextAlign(Paint.Align.CENTER);
        for (int i = 0; i < COUNT; ++i) {
            if (!isShown(i)) continue;
            float[] it = item(i);
            boolean sel = i == mSelected;
            boolean isCustom = i >= CUSTOM_START;
            if (sel) {
                mPaint.setStyle(Paint.Style.FILL);
                mPaint.setColor(Color.argb(70, 255, 80, 60));
                c.drawCircle(it[0], it[1], it[2] * 1.4f, mPaint);
            }
            mPaint.setStyle(Paint.Style.FILL);
            mPaint.setColor(sel ? Color.argb(220, 222, 52, 40) : isCustom ? Color.argb(210, 32, 44, 62) : Color.argb(200, 20, 20, 24));
            c.drawCircle(it[0], it[1], it[2], mPaint);
            mPaint.setStyle(Paint.Style.STROKE);
            mPaint.setStrokeWidth(3 * s);
            mPaint.setColor(sel ? Color.rgb(255, 120, 100) : isCustom ? Color.rgb(120, 195, 255) : Color.argb(200, 255, 255, 255));
            c.drawCircle(it[0], it[1], it[2], mPaint);
            if (i == STICK) {
                mPaint.setStyle(Paint.Style.FILL);
                mPaint.setColor(Color.argb(150, 255, 255, 255));
                c.drawCircle(it[0], it[1], it[2] * 0.42f, mPaint);
            }
            mPaint.setStyle(Paint.Style.FILL);
            mPaint.setColor(Color.WHITE);
            mPaint.setTextSize(Math.max(11 * s, Math.min(20 * s, it[2] * 0.36f)));
            mPaint.setFakeBoldText(true);
            c.drawText(labelFor(i), it[0], it[1] + mPaint.getTextSize() * 0.35f, mPaint);
        }
        String[] profs = { "Default", "2-Thumb", "3-Claw", "CODM 4F" };
        for (int t = 0; t < TOOLS.length; ++t) {
            boolean off = ((t == 1 || t == 2 || t == 4) && mSelected < 0) || (t == 4 && mSelected == STICK);
            mPaint.setStyle(Paint.Style.FILL);
            int bg = t == 8 ? ACCENT
                : (t == 0 && mGridSnapping) ? Color.rgb(30, 100, 180)
                : (t == 3) ? Color.rgb(34, 110, 82)
                : Color.rgb(40, 38, 40);
            mPaint.setColor(bg);
            mPaint.setAlpha(off ? 90 : 235);
            c.drawRoundRect(mToolRects[t], 10 * s, 10 * s, mPaint);
            mPaint.setColor(Color.WHITE);
            mPaint.setAlpha(off ? 100 : 255);
            mPaint.setTextSize(20 * s);
            c.drawText(t == 5 ? profs[mActiveProfile] : TOOLS[t], mToolRects[t].centerX(), mToolRects[t].centerY() + 7 * s, mPaint);
        }
        mPaint.setAlpha(255);
        mPaint.setColor(Color.argb(210, 255, 255, 255));
        mPaint.setFakeBoldText(false);
        mPaint.setTextSize(19 * s);
        c.drawText("Drag to move  -  pinch or -/+ to resize  -  Custom+ to add/edit buttons  -  Done to save", getWidth() / 2f, 104 * s, mPaint);
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
        int idx = e.getActionIndex();
        int id = e.getPointerId(idx);
        float x = e.getX(idx), y = e.getY(idx);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
            case MotionEvent.ACTION_POINTER_DOWN: {
                if (mDragId != -1 && mSelected >= 0 && mPinchId == -1) {
                    mPinchId = id;
                    mPinchDist0 = (float) Math.hypot(x - mDragX, y - mDragY);
                    mPinchScale0 = mScale[mSelected];
                    return true;
                }
                for (int t = 0; t < TOOLS.length; ++t) {
                    if (mToolRects[t].contains(x, y)) {
                        if (t == 0) mGridSnapping = !mGridSnapping;
                        else if (t == 1) rescale(mSelected, 1 / 1.1f);
                        else if (t == 2) rescale(mSelected, 1.1f);
                        else if (t == 3) openCustomDialog();
                        else if (t == 4) {
                            if (mSelected >= 0 && mSelected != STICK) {
                                if (mSelected >= CUSTOM_START)
                                    mCustomAction[mSelected - CUSTOM_START] = 0;
                                else
                                    mHidden[mSelected] = true;
                                mSelected = -1;
                            }
                        }
                        else if (t == 5) cycleProfile();
                        else if (t == 6) { reset(); mActiveProfile = 0; mSelected = -1; }
                        else if (t == 7) {
                            if (mListener != null) mListener.onCancel();
                        } else {
                            save();
                            if (mListener != null) mListener.onDone();
                        }
                        invalidate();
                        return true;
                    }
                }
                mSelected = itemAt(x, y);
                if (mSelected >= 0) {
                    float[] it = item(mSelected);
                    mDragId = id;
                    mOffX = it[0] - x;
                    mOffY = it[1] - y;
                    mDragX = x;
                    mDragY = y;
                }
                invalidate();
                return true;
            }
            case MotionEvent.ACTION_MOVE:
                for (int p = 0; p < e.getPointerCount(); ++p) {
                    int pid = e.getPointerId(p);
                    float px = e.getX(p), py = e.getY(p);
                    if (pid == mDragId) {
                        mDragX = px;
                        mDragY = py;
                    }
                    if (pid == mPinchId && mSelected >= 0 && mPinchDist0 > 1) {
                        float d = (float) Math.hypot(px - mDragX, py - mDragY);
                        mScale[mSelected] = mPinchScale0;
                        rescale(mSelected, d / mPinchDist0);
                    } else if (pid == mDragId && mSelected >= 0 && mPinchId == -1) {
                        mMoved[mSelected] = true;
                        float tx = px + mOffX, ty = py + mOffY, midX = getWidth() / 2f, midY = getHeight() / 2f;
                        if (mGridSnapping) {
                            if (Math.abs(tx - midX) < 18) tx = midX;
                            if (Math.abs(ty - midY) < 18) ty = midY;
                        }
                        mNx[mSelected] = Math.max(0.04f, Math.min(0.96f, tx / getWidth()));
                        mNy[mSelected] = Math.max(0.06f, Math.min(0.94f, ty / getHeight()));
                    }
                }
                invalidate();
                return true;
            case MotionEvent.ACTION_POINTER_UP:
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                if (id == mDragId || e.getActionMasked() != MotionEvent.ACTION_POINTER_UP) {
                    mDragId = -1;
                    mPinchId = -1;
                } else if (id == mPinchId)
                    mPinchId = -1;
                return true;
        }
        return super.onTouchEvent(e);
    }
}
