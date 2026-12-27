from pathlib import Path
import re

root = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
if not root.is_dir():
    raise SystemExit("Amethyst Android runtime source directory is missing")

# Shared controller tuning used by both the touch/gamepad bridge and GLFW direct input.
tuning_file = root / "customcontrols/gamepad/ControllerTuning.java"
tuning_file.write_text(r'''package net.kdt.pojavlaunch.customcontrols.gamepad;

import android.content.SharedPreferences;
import android.view.InputDevice;
import android.view.MotionEvent;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

/** Shared per-controller stick calibration and radial dead-zone processing. */
public final class ControllerTuning {
    private static volatile String profile = "default";
    private static float leftX, leftY, rightX, rightY;
    private ControllerTuning() {}

    private static SharedPreferences prefs() {
        return LauncherPreferences.DEFAULT_PREF;
    }

    public static void selectDevice(InputDevice device) {
        if (device == null) return;
        profile = device.getVendorId() + "_" + device.getProductId();
    }

    private static String key(String stick, String axis) {
        return "plt_controller_" + profile + "_" + stick + "_" + axis;
    }

    public static void saveCenters(float lx, float ly, float rx, float ry) {
        prefs().edit()
            .putFloat(key("left", "center_x"), clamp(lx, -0.75f, 0.75f))
            .putFloat(key("left", "center_y"), clamp(ly, -0.75f, 0.75f))
            .putFloat(key("right", "center_x"), clamp(rx, -0.75f, 0.75f))
            .putFloat(key("right", "center_y"), clamp(ry, -0.75f, 0.75f))
            .apply();
        leftX = leftY = rightX = rightY = 0f;
    }

    public static void resetCenters() {
        prefs().edit()
            .remove(key("left", "center_x")).remove(key("left", "center_y"))
            .remove(key("right", "center_x")).remove(key("right", "center_y"))
            .apply();
        leftX = leftY = rightX = rightY = 0f;
    }

    public static float[] filterPair(float rawX, float rawY, boolean left) {
        String stick = left ? "left" : "right";
        SharedPreferences p = prefs();
        float cx = p.getFloat(key(stick, "center_x"), 0f);
        float cy = p.getFloat(key(stick, "center_y"), 0f);
        float x = clamp(rawX - cx, -1f, 1f);
        float y = clamp(rawY - cy, -1f, 1f);
        int configured = p.getInt(left ? "plt_controller_left_deadzone" : "plt_controller_right_deadzone", 18);
        float deadzone = clamp(configured / 100f, 0.05f, 0.60f);
        float magnitude = (float)Math.sqrt(x * x + y * y);
        if (magnitude <= deadzone || magnitude < 0.0001f) return new float[]{0f, 0f};
        float scaledMagnitude = clamp((magnitude - deadzone) / (1f - deadzone), 0f, 1f);
        float curve = clamp(p.getInt("plt_controller_response_curve", 100) / 100f, 0.5f, 2f);
        float scale = (float)Math.pow(scaledMagnitude, curve) / magnitude;
        return new float[]{clamp(x * scale, -1f, 1f), clamp(y * scale, -1f, 1f)};
    }

    /** Filter one axis while retaining the latest paired value for radial processing. */
    public static synchronized float filterAxis(int axis, float value) {
        boolean left;
        boolean horizontal;
        if (axis == MotionEvent.AXIS_X) { left = true; horizontal = true; leftX = value; }
        else if (axis == MotionEvent.AXIS_Y) { left = true; horizontal = false; leftY = value; }
        else if (axis == MotionEvent.AXIS_Z || axis == MotionEvent.AXIS_RX) { left = false; horizontal = true; rightX = value; }
        else if (axis == MotionEvent.AXIS_RZ || axis == MotionEvent.AXIS_RY) { left = false; horizontal = false; rightY = value; }
        else return value;
        float[] pair = filterPair(left ? leftX : rightX, left ? leftY : rightY, left);
        return horizontal ? pair[0] : pair[1];
    }

    private static float clamp(float value, float min, float max) {
        return Math.max(min, Math.min(max, value));
    }
}
''')

# Make the normal gamepad cursor / keyboard-emulation path use the same radial filter.
joystick_file = root / "customcontrols/gamepad/GamepadJoystick.java"
joystick = joystick_file.read_text()
if "ControllerTuning.filterPair" not in joystick:
    joystick = joystick.replace(
        "    public double getMagnitude(){\n        float x = Math.abs(mHorizontalAxisValue);\n        float y = Math.abs(mVerticalAxisValue);\n\n        return MathUtils.dist(0,0, x, y);\n    }",
        """    private float[] getFilteredPair() {
        return ControllerTuning.filterPair(mHorizontalAxisValue, mVerticalAxisValue,
                mHorizontalAxis == MotionEvent.AXIS_X);
    }

    public double getMagnitude(){
        float[] pair = getFilteredPair();
        return Math.sqrt(pair[0] * pair[0] + pair[1] * pair[1]);
    }"""
    )
    joystick = joystick.replace(
        "    public float getVerticalAxis(){\n        return mVerticalAxisValue;\n    }\n\n    public float getHorizontalAxis(){\n        return mHorizontalAxisValue;\n    }",
        """    public float getVerticalAxis(){
        return getFilteredPair()[1];
    }

    public float getHorizontalAxis(){
        return getFilteredPair()[0];
    }"""
    )
    if "ControllerTuning.filterPair" not in joystick:
        raise SystemExit("Could not attach radial calibration to GamepadJoystick")
    joystick_file.write_text(joystick)

# Select the active physical device for per-controller calibration profiles.
gamepad_file = root / "customcontrols/gamepad/Gamepad.java"
gamepad = gamepad_file.read_text()
if "ControllerTuning.selectDevice(inputDevice)" not in gamepad:
    anchor = "    public Gamepad(View contextView, InputDevice inputDevice, GamepadDataProvider mapProvider, boolean showCursor){"
    if gamepad.count(anchor) != 1:
        raise SystemExit("Could not find Gamepad constructor for device profile selection")
    gamepad = gamepad.replace(anchor, anchor + "\n        ControllerTuning.selectDevice(inputDevice);", 1)

# Handle the RX/RY right-stick layout in the cursor/keyboard path too.
for old, new in (
    ("            case AXIS_Z:\n                mRightJoystick.setXAxisValue(value);",
     "            case AXIS_Z:\n            case MotionEvent.AXIS_RX:\n                mRightJoystick.setXAxisValue(value);"),
    ("            case AXIS_RZ:\n                mRightJoystick.setYAxisValue(value);",
     "            case AXIS_RZ:\n            case MotionEvent.AXIS_RY:\n                mRightJoystick.setYAxisValue(value);")
):
    if old in gamepad:
        gamepad = gamepad.replace(old, new, 1)
    elif new not in gamepad:
        raise SystemExit("Could not add RX/RY right-stick events to Gamepad")
gamepad_file.write_text(gamepad)

# Apply the same calibrated radial curve to the GLFW/SDL direct-input path.
direct_file = root / "customcontrols/gamepad/direct/DirectGamepad.java"
direct = direct_file.read_text()
if "ControllerTuning.filterAxis(keycode, value)" not in direct:
    old = """        if(gAxis != -1) {
            sGamepadAxisBuffer.put(gAxis, value);
        }"""
    new = """        if(gAxis != -1) {
            sGamepadAxisBuffer.put(gAxis, ControllerTuning.filterAxis(keycode, value));
        }"""
    if old not in direct:
        raise SystemExit("Could not find DirectGamepad GLFW axis write")
    direct = direct.replace(old, new, 1)
direct_file.write_text(direct)

# Add a complete controller calibration + 3D visualizer panel to the existing remapper.
mapper_file = root / "fragments/GamepadMapperFragment.java"
mapper = mapper_file.read_text()
required_imports = [
    ("import android.app.Activity;", "import android.app.Activity;\nimport android.app.AlertDialog;\nimport android.content.Intent;\nimport android.net.Uri;\nimport android.content.SharedPreferences;"),
    ("import android.widget.Spinner;", "import android.widget.Spinner;\nimport android.widget.Button;\nimport android.widget.LinearLayout;\nimport android.webkit.WebView;\nimport android.webkit.WebViewClient;"),
    ("import androidx.fragment.app.Fragment;", "import androidx.fragment.app.Fragment;\nimport androidx.constraintlayout.widget.ConstraintLayout;\nimport androidx.preference.PreferenceManager;"),
    ("import net.kdt.pojavlaunch.customcontrols.gamepad.Gamepad;", "import net.kdt.pojavlaunch.customcontrols.gamepad.Gamepad;\nimport net.kdt.pojavlaunch.customcontrols.gamepad.ControllerTuning;")
]
for old, new in required_imports:
    if new.splitlines()[-1] not in mapper:
        if old not in mapper: raise SystemExit("Missing import anchor in GamepadMapperFragment: " + old)
        mapper = mapper.replace(old, new, 1)

if "mCalibrationActive" not in mapper:
    marker = "    private Gamepad mGamepad;"
    fields = """    private Gamepad mGamepad;
    private boolean mCalibrationActive;
    private int mCalibrationSamples;
    private float mLeftMinX, mLeftMaxX, mLeftMinY, mLeftMaxY;
    private float mRightMinX, mRightMaxX, mRightMinY, mRightMaxY;
    private final Handler mCalibrationHandler = new Handler(Looper.getMainLooper());
    private TextView mControllerStatus;
    private InputManager mInputDeviceManager;
    private int mActiveControllerId = -1;
    private Runnable mFinishCalibration;
"""
    if mapper.count(marker) != 1: raise SystemExit("Missing mapper fields anchor")
    mapper = mapper.replace(marker, fields, 1)

# Reuse existing hotplug detection patch where present; add per-device profile selection.
if "ControllerTuning.selectDevice(device)" not in mapper:
    mapper = mapper.replace(
        "                  mActiveControllerId = device.getId();",
        "                  mActiveControllerId = device.getId();\n                  ControllerTuning.selectDevice(device);",
        1
    )

# Add compact actions and move the recycler below them.
if "plt_controller_tools" not in mapper:
    marker = "        buttonRecyclerView.setOnGenericMotionListener(this);"
    setup = """        buttonRecyclerView.setOnGenericMotionListener(this);
        addControllerTools(view, buttonRecyclerView);"""
    if mapper.count(marker) != 1: raise SystemExit("Missing mapper view setup anchor")
    mapper = mapper.replace(marker, setup, 1)

# Insert controller utility methods before createGamepad.
if "private void addControllerTools(" not in mapper:
    marker = "    private void createGamepad(View mainView, InputDevice inputDevice) {"
    methods = r'''    private int dp(float value) {
        return (int)(value * requireContext().getResources().getDisplayMetrics().density + 0.5f);
    }

    private void addControllerTools(View view, RecyclerView list) {
        ConstraintLayout root = (ConstraintLayout)view;
        LinearLayout tools = new LinearLayout(requireContext());
        tools.setId(View.generateViewId());
        tools.setTag("plt_controller_tools");
        tools.setOrientation(LinearLayout.HORIZONTAL);
        tools.setPadding(dp(8), dp(4), dp(8), dp(4));
        tools.setGravity(android.view.Gravity.CENTER_VERTICAL);
        String[] labels = {"CALIBRATE STICKS", "RESET CENTER", "3D VIEW"};
        for (int i = 0; i < labels.length; i++) {
            final int action = i;
            Button button = new Button(requireContext());
            button.setText(labels[i]);
            button.setTextSize(10f);
            button.setAllCaps(false);
            LinearLayout.LayoutParams item = new LinearLayout.LayoutParams(0, dp(44), 1f);
            item.setMargins(dp(2), 0, dp(2), 0);
            tools.addView(button, item);
            button.setOnClickListener(v -> {
                if (action == 0) startStickCalibration();
                else if (action == 1) {
                    ControllerTuning.resetCenters();
                    if (mControllerStatus != null) mControllerStatus.setText("CENTER CALIBRATION RESET • " + activeControllerName());
                } else showController3DViewer();
            });
        }
        ConstraintLayout.LayoutParams p = new ConstraintLayout.LayoutParams(
                ConstraintLayout.LayoutParams.MATCH_PARENT, ConstraintLayout.LayoutParams.WRAP_CONTENT);
        p.topToBottom = R.id.gamepad_remapper_mode_container;
        p.startToStart = ConstraintLayout.LayoutParams.PARENT_ID;
        p.endToEnd = ConstraintLayout.LayoutParams.PARENT_ID;
        root.addView(tools, p);
        ConstraintLayout.LayoutParams listParams = (ConstraintLayout.LayoutParams)list.getLayoutParams();
        listParams.topToBottom = tools.getId();
        listParams.topMargin = dp(4);
        list.setLayoutParams(listParams);
    }

    private String activeControllerName() {
        InputDevice d = mActiveControllerId == -1 ? null : InputDevice.getDevice(mActiveControllerId);
        return d == null ? "controller" : d.getName();
    }

    private void startStickCalibration() {
        if (mActiveControllerId == -1) {
            if (mControllerStatus != null) mControllerStatus.setText("CONNECT A CONTROLLER BEFORE CALIBRATING.");
            return;
        }
        mCalibrationActive = true;
        mCalibrationSamples = 0;
        mLeftMinX = mLeftMinY = mRightMinX = mRightMinY = 1f;
        mLeftMaxX = mLeftMaxY = mRightMaxX = mRightMaxY = -1f;
        if (mControllerStatus != null) mControllerStatus.setText(
                "CALIBRATING " + activeControllerName() + "\nRotate both sticks around their full edge, then release them. Keep moving until the timer ends.");
        mFinishCalibration = () -> {
            mCalibrationActive = false;
            if (mCalibrationSamples < 4) {
                if (mControllerStatus != null) mControllerStatus.setText("CALIBRATION FAILED • Move both sticks and try again.");
                return;
            }
            float lx = (mLeftMinX + mLeftMaxX) * 0.5f;
            float ly = (mLeftMinY + mLeftMaxY) * 0.5f;
            float rx = (mRightMinX + mRightMaxX) * 0.5f;
            float ry = (mRightMinY + mRightMaxY) * 0.5f;
            ControllerTuning.saveCenters(lx, ly, rx, ry);
            if (mControllerStatus != null) mControllerStatus.setText(
                    "CALIBRATION SAVED • " + activeControllerName() + "\nLeft " +
                    String.format(java.util.Locale.ROOT, "%.3f, %.3f", lx, ly) + " • Right " +
                    String.format(java.util.Locale.ROOT, "%.3f, %.3f", rx, ry));
        };
        mCalibrationHandler.postDelayed(mFinishCalibration, 5000L);
    }

    private void captureCalibration(MotionEvent event) {
        if (!mCalibrationActive || event.getActionMasked() != MotionEvent.ACTION_MOVE) return;
        float lx = event.getAxisValue(MotionEvent.AXIS_X);
        float ly = event.getAxisValue(MotionEvent.AXIS_Y);
        int rightX = event.getDevice() != null &&
                event.getDevice().getMotionRange(MotionEvent.AXIS_RX, InputDevice.SOURCE_JOYSTICK) != null
                ? MotionEvent.AXIS_RX : MotionEvent.AXIS_Z;
        int rightY = rightX == MotionEvent.AXIS_RX ? MotionEvent.AXIS_RY : MotionEvent.AXIS_RZ;
        float rx = event.getAxisValue(rightX);
        float ry = event.getAxisValue(rightY);
        mLeftMinX = Math.min(mLeftMinX, lx); mLeftMaxX = Math.max(mLeftMaxX, lx);
        mLeftMinY = Math.min(mLeftMinY, ly); mLeftMaxY = Math.max(mLeftMaxY, ly);
        mRightMinX = Math.min(mRightMinX, rx); mRightMaxX = Math.max(mRightMaxX, rx);
        mRightMinY = Math.min(mRightMinY, ry); mRightMaxY = Math.max(mRightMaxY, ry);
        mCalibrationSamples++;
    }

    private void showController3DViewer() {
        LinearLayout panel = new LinearLayout(requireContext());
        panel.setOrientation(LinearLayout.VERTICAL);
        TextView hint = new TextView(requireContext());
        hint.setText("Connect your Xbox, PlayStation, or generic gamepad. Drag to rotate the model and scroll or pinch to zoom.");
        hint.setPadding(dp(12), dp(8), dp(12), dp(8));
        panel.addView(hint);
        WebView web = new WebView(requireContext());
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.setWebViewClient(new WebViewClient());
        panel.addView(web, new LinearLayout.LayoutParams(-1, dp(360)));
        web.loadUrl("https://online-controller-tester.vercel.app/");
        AlertDialog dialog = new AlertDialog.Builder(requireContext())
                .setTitle("LIVE 3D CONTROLLER")
                .setView(panel)
                .setPositiveButton("OPEN IN BROWSER", (d, which) -> {
                    startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://online-controller-tester.vercel.app/")));
                })
                .setNegativeButton("CLOSE", null)
                .create();
        dialog.setOnDismissListener(d -> web.destroy());
        dialog.show();
        if (dialog.getWindow() != null) {
            dialog.getWindow().setLayout(
                    (int)(requireContext().getResources().getDisplayMetrics().widthPixels * 0.94f),
                    (int)(requireContext().getResources().getDisplayMetrics().heightPixels * 0.82f));
        }
    }

'''
    if mapper.count(marker) != 1: raise SystemExit("Missing mapper methods insertion anchor")
    mapper = mapper.replace(marker, methods + marker, 1)

# Capture raw stick samples before the remapper consumes the event.
motion_anchor = "        if(!Gamepad.isGamepadEvent(motionEvent) || mainView == null) return false;"
if motion_anchor in mapper:
    mapper = mapper.replace(motion_anchor, motion_anchor + "\n        showActiveController(motionEvent.getDevice());\n        captureCalibration(motionEvent);", 1)
elif "captureCalibration(motionEvent)" not in mapper:
    raise SystemExit("Could not hook calibration samples into controller motion events")

# Keep selected device profile current on button events as well.
key_anchor = "        if(!Gamepad.isGamepadEvent(keyEvent) || mainView == null) return false;"
if key_anchor in mapper:
    mapper = mapper.replace(key_anchor, key_anchor + "\n        showActiveController(keyEvent.getDevice());", 1)

# Release controller emulation and calibration callbacks when leaving the mapper.
pause_old = """    public void onPause() {
        if (mInputDeviceManager != null) mInputDeviceManager.unregisterInputDeviceListener(this);
        super.onPause();
    }"""
pause_new = """    public void onPause() {
        mCalibrationActive = false;
        if (mFinishCalibration != null) mCalibrationHandler.removeCallbacks(mFinishCalibration);
        if (mGamepad != null) { mGamepad.removeSelf(); mGamepad = null; }
        if (mInputDeviceManager != null) mInputDeviceManager.unregisterInputDeviceListener(this);
        super.onPause();
    }"""
if pause_old in mapper:
    mapper = mapper.replace(pause_old, pause_new, 1)
elif "mGamepad.removeSelf()" not in mapper:
    raise SystemExit("Could not add controller cleanup to mapper lifecycle")

mapper_file.write_text(mapper)

# Add persistent, independent stick dead-zones and response curve to the controller settings.
prefs_file = root.parents[3] / "res/xml/pref_control.xml"
prefs = prefs_file.read_text()
if "plt_controller_left_deadzone" not in prefs:
    marker = 'android:key="gamepad_deadzone_scale"'
    pos = prefs.find(marker)
    if pos < 0: raise SystemExit("Could not find existing controller dead-zone preference")
    end = prefs.find("/>", pos)
    if end < 0: raise SystemExit("Could not find end of existing controller dead-zone preference")
    end += 2
    extra = """
        <net.kdt.pojavlaunch.prefs.CustomSeekBarPreference
            android:key="plt_controller_left_deadzone"
            android:defaultValue="18"
            android:title="Left-stick dead-zone"
            android:summary="Radial dead-zone for movement. Higher values reduce drift."
            app2:showSeekBarValue="true"
            app2:min="5"
            android:max="60"
            app2:seekBarIncrement="1" />
        <net.kdt.pojavlaunch.prefs.CustomSeekBarPreference
            android:key="plt_controller_right_deadzone"
            android:defaultValue="18"
            android:title="Right-stick dead-zone"
            android:summary="Radial dead-zone for camera look. Higher values reduce drift."
            app2:showSeekBarValue="true"
            app2:min="5"
            android:max="60"
            app2:seekBarIncrement="1" />
        <net.kdt.pojavlaunch.prefs.CustomSeekBarPreference
            android:key="plt_controller_response_curve"
            android:defaultValue="100"
            android:title="Stick response curve"
            android:summary="Adjust how quickly each stick responds near its center."
            app2:showSeekBarValue="true"
            app2:min="50"
            android:max="200"
            app2:seekBarIncrement="5" />
"""
    prefs = prefs[:end] + extra + prefs[end:]
    prefs_file.write_text(prefs)

print("PLT controller module integrated: per-device center profiles, radial left/right dead-zones, response curve, RX/RY fallback, mapper calibration, lifecycle cleanup and live 3D viewer.")
