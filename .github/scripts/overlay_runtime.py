from pathlib import Path

p = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MainActivity.java")
s = p.read_text()

# Battery is part of the existing FPS TextView, not a second overlay.
field_anchor = "    private FrameLayout contentFrame;"
if field_anchor not in s:
    raise SystemExit("MainActivity contentFrame field not found")

helper = """
    private String pltConnectedControllerBatteryLabel() {
        if (android.os.Build.VERSION.SDK_INT < 31) return "";
        for (int deviceId : android.view.InputDevice.getDeviceIds()) {
            android.view.InputDevice device = android.view.InputDevice.getDevice(deviceId);
            if (device == null || device.isVirtual() || (device.getSources() &
                    (android.view.InputDevice.SOURCE_GAMEPAD | android.view.InputDevice.SOURCE_JOYSTICK)) == 0) {
                continue;
            }
            try {
                android.hardware.BatteryState state = device.getBatteryState();
                if (state == null || !state.isPresent()) continue;
                float capacity = state.getCapacity();
                // NaN and negative values mean Android cannot read the controller battery.
                // Do not turn those invalid values into a misleading 0%.
                if (Float.isNaN(capacity) || capacity < 0f || capacity > 1f) continue;
                int percent = Math.max(0, Math.min(100, Math.round(capacity * 100f)));
                return "BAT " + percent + "%";
            } catch (Throwable ignored) {
                // The controller or Android input driver does not expose battery telemetry.
            }
        }
        return "";
    }

"""
if "pltConnectedControllerBatteryLabel()" not in s:
    s = s.replace(field_anchor, field_anchor + helper, 1)

old = 'pltFpsView.setText(fps + " FPS");'
new = 'String batteryLabel = pltConnectedControllerBatteryLabel();\n                       pltFpsView.setText(batteryLabel.isEmpty() ? (fps + " FPS") : (batteryLabel + "  |  " + fps + " FPS"));'
if old not in s:
    raise SystemExit("FPS ticker text line not found; refusing to make a partial patch")
s = s.replace(old, new, 1)

# Remove the previous standalone controller widget if an earlier patch left it in place.
start_marker = '        android.content.SharedPreferences op=androidx.preference.PreferenceManager.getDefaultSharedPreferences(this);'
if start_marker in s:
    start = s.index(start_marker)
    end_marker = '        }});'
    end = s.index(end_marker, start) + len(end_marker)
    s = s[:start] + s[end:]

p.write_text(s)
print("Controller battery now shares the FPS overlay and appears as BAT xx% only when a connected controller reports a battery percentage.")
