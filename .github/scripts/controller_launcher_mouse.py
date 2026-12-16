from pathlib import Path

ROOT = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")

# The game runtime cursor must exist even if the upstream "show cursor" option
# was disabled. Plt-JAVA exposes its own explicit in-game cursor preference.
gamepad_file = ROOT / "customcontrols/gamepad/Gamepad.java"
gamepad = gamepad_file.read_text()
old = """        if(showCursor) {
            ((ViewGroup)contextView.getParent()).addView(mPointerImageView);
        }"""
new = """        boolean pltShowGameCursor = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF
                .getBoolean("controller_cursor_ingame", true);
        if(showCursor || pltShowGameCursor) {
            ViewGroup pointerHost = (ViewGroup) contextView.getParent();
            if (mPointerImageView.getParent() == null) pointerHost.addView(mPointerImageView);
            mPointerImageView.setVisibility(View.VISIBLE);
            mPointerImageView.setElevation(10000f);
        }"""
if old in gamepad:
    gamepad = gamepad.replace(old, new, 1)
elif "boolean pltShowGameCursor" not in gamepad:
    raise SystemExit("Could not locate Gamepad cursor attachment point")

old = """            if(!isGrabbing){
                CallbackBridge.mouseX = MathUtils.clamp(CallbackBridge.mouseX, 0, CallbackBridge.windowWidth);
                CallbackBridge.mouseY = MathUtils.clamp(CallbackBridge.mouseY, 0, CallbackBridge.windowHeight);
                placePointerView((int) (CallbackBridge.mouseX / PREF_SCALE_FACTOR), (int) (CallbackBridge.mouseY/ PREF_SCALE_FACTOR));
            }"""
new = """            CallbackBridge.mouseX = MathUtils.clamp(CallbackBridge.mouseX, 0, CallbackBridge.windowWidth);
            CallbackBridge.mouseY = MathUtils.clamp(CallbackBridge.mouseY, 0, CallbackBridge.windowHeight);
            if (mPointerImageView.getParent() != null) {
                placePointerView((int) (CallbackBridge.mouseX / PREF_SCALE_FACTOR),
                        (int) (CallbackBridge.mouseY / PREF_SCALE_FACTOR));
            }"""
if old in gamepad:
    gamepad = gamepad.replace(old, new, 1)
elif "if (mPointerImageView.getParent() != null)" not in gamepad:
    raise SystemExit("Could not synchronize the in-game cursor with joystick mouse coordinates")

old = """            mPointerImageView.setVisibility(View.INVISIBLE);
            mMouseSensitivity = 18;"""
new = """            boolean showCursor = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF
                    .getBoolean("controller_cursor_ingame", true);
            mPointerImageView.setVisibility(showCursor ? View.VISIBLE : View.INVISIBLE);
            mMouseSensitivity = 18;"""
if old in gamepad:
    gamepad = gamepad.replace(old, new, 1)
elif 'getBoolean("controller_cursor_ingame", true)' not in gamepad:
    raise SystemExit("Could not enable the cursor while Minecraft captures mouse input")
gamepad_file.write_text(gamepad)

# Launcher screens are outside the Minecraft Gamepad overlay. Add a real
# right-stick mouse cursor and synthesize Android touch clicks in LauncherActivity.
helper_file = ROOT / "LauncherControllerMouse.java"
helper = r'''package net.kdt.pojavlaunch;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Color;
import android.os.SystemClock;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Gravity;
import android.view.ViewConfiguration;
import android.widget.FrameLayout;

public final class LauncherControllerMouse {
    private final ViewGroup mRoot;
    private final CursorView mCursor;
    private final float mStep;
    private float mX;
    private float mY;
    private boolean mHasPosition;

    public LauncherControllerMouse(Activity activity) {
        mRoot = activity.findViewById(android.R.id.content);
        float density = activity.getResources().getDisplayMetrics().density;
        mStep = 13f * density;
        mCursor = new CursorView(activity);
        mCursor.setVisibility(View.INVISIBLE);
        mCursor.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        mCursor.setClickable(false);
        mCursor.setFocusable(false);
        mCursor.setElevation(10000f);
        FrameLayout.LayoutParams params = new FrameLayout.LayoutParams(
                Math.round(30f * density), Math.round(40f * density),
                Gravity.TOP | Gravity.LEFT);
        mRoot.addView(mCursor, params);
        mRoot.post(() -> {
            mX = mRoot.getWidth() * 0.5f;
            mY = mRoot.getHeight() * 0.5f;
            mHasPosition = true;
            updateCursor();
        });
    }

    private static boolean isController(MotionEvent event) {
        int source = event.getSource();
        return (source & InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK
                || (source & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD;
    }

    private static boolean isController(KeyEvent event) {
        if ((event.getSource() & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD) return true;
        InputDevice device = event.getDevice();
        return device != null
                && ((device.getSources() & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD);
    }

    public boolean onGenericMotionEvent(MotionEvent event) {
        if (!isController(event) || event.getAction() != MotionEvent.ACTION_MOVE) return false;
        float axisX = event.getAxisValue(MotionEvent.AXIS_Z);
        float axisY = event.getAxisValue(MotionEvent.AXIS_RZ);
        if (Math.abs(axisX) < 0.08f && Math.abs(axisY) < 0.08f) {
            axisX = event.getAxisValue(MotionEvent.AXIS_RX);
            axisY = event.getAxisValue(MotionEvent.AXIS_RY);
        }
        if (Math.abs(axisX) < 0.08f && Math.abs(axisY) < 0.08f) return false;
        if (!mHasPosition) {
            mX = mRoot.getWidth() * 0.5f;
            mY = mRoot.getHeight() * 0.5f;
            mHasPosition = true;
        }
        mX = Math.max(0f, Math.min(mRoot.getWidth() - 1f, mX + axisX * mStep));
        mY = Math.max(0f, Math.min(mRoot.getHeight() - 1f, mY + axisY * mStep));
        updateCursor();
        return true;
    }

    public boolean onKeyEvent(KeyEvent event) {
        if (!isController(event)) return false;
        int key = event.getKeyCode();
        if (key != KeyEvent.KEYCODE_BUTTON_A && key != KeyEvent.KEYCODE_BUTTON_X) return false;
        if (event.getAction() == KeyEvent.ACTION_DOWN) {
            if (event.getRepeatCount() == 0) clickAtCursor();
            return true;
        }
        return event.getAction() == KeyEvent.ACTION_UP;
    }

    private void updateCursor() {
        mCursor.setX(mX);
        mCursor.setY(mY);
        mCursor.setVisibility(View.VISIBLE);
        mCursor.invalidate();
    }

    private void clickAtCursor() {
        if (!mHasPosition || mRoot.getWidth() <= 0 || mRoot.getHeight() <= 0) return;
        // Hide the overlay during dispatch so it can never become the hit target.
        mCursor.setVisibility(View.INVISIBLE);
        long now = SystemClock.uptimeMillis();
        MotionEvent down = MotionEvent.obtain(now, now, MotionEvent.ACTION_DOWN, mX, mY, 0);
        down.setSource(InputDevice.SOURCE_TOUCHSCREEN);
        mRoot.dispatchTouchEvent(down);
        down.recycle();
        MotionEvent up = MotionEvent.obtain(now, SystemClock.uptimeMillis(),
                MotionEvent.ACTION_UP, mX, mY, 0);
        up.setSource(InputDevice.SOURCE_TOUCHSCREEN);
        mRoot.dispatchTouchEvent(up);
        up.recycle();
        mCursor.setVisibility(View.VISIBLE);
        updateCursor();
    }

    private static final class CursorView extends View {
        private final Paint mFill = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint mOutline = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Path mArrow = new Path();

        CursorView(Activity activity) {
            super(activity);
            mFill.setColor(Color.WHITE);
            mFill.setStyle(Paint.Style.FILL);
            mOutline.setColor(Color.BLACK);
            mOutline.setStyle(Paint.Style.STROKE);
            mOutline.setStrokeWidth(2.5f * activity.getResources().getDisplayMetrics().density);
            mOutline.setStrokeJoin(Paint.Join.ROUND);
            mArrow.moveTo(2f, 2f);
            mArrow.lineTo(2f, 31f);
            mArrow.lineTo(10f, 23f);
            mArrow.lineTo(16f, 37f);
            mArrow.lineTo(22f, 34f);
            mArrow.lineTo(16f, 21f);
            mArrow.lineTo(29f, 21f);
            mArrow.close();
        }

        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            canvas.drawPath(mArrow, mFill);
            canvas.drawPath(mArrow, mOutline);
        }
    }
}
'''
helper_file.write_text(helper)

launcher_file = ROOT / "LauncherActivity.java"
launcher = launcher_file.read_text()
if "private LauncherControllerMouse mLauncherControllerMouse;" not in launcher:
    anchor = "public class LauncherActivity extends BaseActivity {"
    if anchor not in launcher:
        raise SystemExit("Could not locate LauncherActivity class declaration")
    launcher = launcher.replace(anchor, anchor + "\n    private LauncherControllerMouse mLauncherControllerMouse;", 1)

for imp in ["import android.view.MotionEvent;", "import android.view.KeyEvent;"]:
    if imp not in launcher:
        launcher = launcher.replace("package net.kdt.pojavlaunch;\n", "package net.kdt.pojavlaunch;\n\n" + imp + "\n", 1)

anchor = "        setContentView(R.layout.activity_pojav_launcher);"
if "mLauncherControllerMouse = new LauncherControllerMouse(this);" not in launcher:
    if anchor not in launcher:
        raise SystemExit("Could not locate LauncherActivity content setup")
    launcher = launcher.replace(anchor, anchor + "\n        mLauncherControllerMouse = new LauncherControllerMouse(this);", 1)

if "public boolean dispatchGenericMotionEvent(MotionEvent event)" not in launcher:
    anchor = "    @Override\n    protected void onCreate(Bundle savedInstanceState) {"
    methods = """    @Override
    public boolean dispatchGenericMotionEvent(MotionEvent event) {
        if (mLauncherControllerMouse != null && mLauncherControllerMouse.onGenericMotionEvent(event)) return true;
        return super.dispatchGenericMotionEvent(event);
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        if (mLauncherControllerMouse != null && mLauncherControllerMouse.onKeyEvent(event)) return true;
        return super.dispatchKeyEvent(event);
    }

"""
    if anchor not in launcher:
        raise SystemExit("Could not locate LauncherActivity lifecycle insertion point")
    launcher = launcher.replace(anchor, methods + anchor, 1)

launcher_file.write_text(launcher)
print("Installed launcher joystick mouse cursor, Android UI click injection, and visible in-game cursor.")
