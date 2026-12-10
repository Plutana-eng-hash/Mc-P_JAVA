from pathlib import Path

p = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MainActivity.java")
s = p.read_text()

field_anchor = "    private FrameLayout contentFrame;"
if field_anchor not in s:
    raise SystemExit("MainActivity contentFrame field not found")

helper = """
    private PltBatteryDrawable pltBatteryDrawable;

    private static final class PltBatteryDrawable extends android.graphics.drawable.Drawable
            implements Runnable {
        private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.os.Handler handler = new android.os.Handler(android.os.Looper.getMainLooper());
        private int bars;
        private boolean charging;
        private boolean blink = true;
        private int activeBar;
        private final float density;

        PltBatteryDrawable(android.content.Context context) {
            density = context.getResources().getDisplayMetrics().density;
            paint.setStrokeWidth(1.35f * density);
            setBattery(0f, false);
        }

        void setBattery(float capacity, boolean isCharging) {
            bars = Math.max(0, Math.min(5, (int) Math.ceil(capacity * 5f)));
            charging = isCharging;
            activeBar = 0;
            blink = true;
            handler.removeCallbacks(this);
            invalidateSelf();
            if (charging && bars > 0) handler.postDelayed(this, 220L);
        }

        @Override public void run() {
            if (!charging || bars <= 0) return;
            blink = !blink;
            if (blink) activeBar = (activeBar + 1) % bars;
            invalidateSelf();
            handler.postDelayed(this, 220L);
        }

        @Override public void draw(android.graphics.Canvas canvas) {
            android.graphics.Rect b = getBounds();
            if (b.isEmpty()) return;
            canvas.save();
            canvas.translate(b.left, b.top);
            float sx = b.width() / 24f, sy = b.height() / 14f;
            canvas.scale(sx, sy);
            paint.setColor(android.graphics.Color.WHITE);
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            canvas.drawRoundRect(1f, 2f, 20f, 12f, 1.5f, 1.5f, paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
            canvas.drawRoundRect(20.8f, 5f, 23f, 9f, 0.7f, 0.7f, paint);
            for (int i = 0; i < bars; i++) {
                if (charging && i == activeBar && !blink) continue;
                float left = 3f + i * 3.25f;
                canvas.drawRoundRect(left, 4f, left + 2.15f, 10f, 0.45f, 0.45f, paint);
            }
            canvas.restore();
        }

        @Override public void setAlpha(int alpha) { paint.setAlpha(alpha); invalidateSelf(); }
        @Override public void setColorFilter(android.graphics.ColorFilter filter) { paint.setColorFilter(filter); invalidateSelf(); }
        @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
        @Override public int getIntrinsicWidth() { return Math.round(24f * density); }
        @Override public int getIntrinsicHeight() { return Math.round(14f * density); }
    }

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
                if (Float.isNaN(capacity) || capacity < 0f || capacity > 1f) continue;
                int percent = Math.max(0, Math.min(100, Math.round(capacity * 100f)));
                boolean charging = false;
                try {
                    Object status = state.getClass().getMethod("getStatus").invoke(state);
                    String statusName = String.valueOf(status).toLowerCase(java.util.Locale.ROOT);
                    charging = statusName.contains("charg") && !statusName.contains("not_charging");
                } catch (Throwable ignoredStatus) {
                    // Some Android input drivers expose capacity but not charging state.
                }
                if (pltBatteryDrawable == null) pltBatteryDrawable = new PltBatteryDrawable(this);
                pltBatteryDrawable.setBattery(capacity, charging);
                return "BAT " + percent + "%";
            } catch (Throwable ignored) {
                // The controller or Android input driver does not expose battery telemetry.
            }
        }
        if (pltBatteryDrawable != null) pltBatteryDrawable.setBattery(0f, false);
        return "";
    }

"""
if "private static final class PltBatteryDrawable" not in s:
    s = s.replace(field_anchor, field_anchor + helper, 1)

old = 'pltFpsView.setText(fps + " FPS");'
new = 'String batteryLabel = pltConnectedControllerBatteryLabel();\n                       pltFpsView.setText(batteryLabel.isEmpty() ? (fps + " FPS") : (batteryLabel + "  |  " + fps + " FPS"));\n                       pltFpsView.setCompoundDrawablesRelativeWithIntrinsicBounds(batteryLabel.isEmpty() ? null : pltBatteryDrawable, null, null, null);'
if old in s:
    s = s.replace(old, new, 1)
elif "pltConnectedControllerBatteryLabel()" in s and "setCompoundDrawablesRelativeWithIntrinsicBounds" not in s:
    raise SystemExit("FPS ticker text line not found; refusing to make a partial patch")
elif "setCompoundDrawablesRelativeWithIntrinsicBounds" not in s:
    raise SystemExit("Battery overlay ticker hook not found")

# Remove the previous standalone controller widget if an earlier patch left it in place.
start_marker = '        android.content.SharedPreferences op=androidx.preference.PreferenceManager.getDefaultSharedPreferences(this);'
if start_marker in s:
    start = s.index(start_marker)
    end_marker = '        }});'
    end = s.index(end_marker, start) + len(end_marker)
    s = s[:start] + s[end:]

p.write_text(s)
print("Controller battery overlay now includes a compact animated five-bar icon beside BAT xx%; charging blinks the active bar. The indicator remains inside the existing FPS TextView.")
