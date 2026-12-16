from pathlib import Path

root = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
activity_file = root / "MainActivity.java"
source = activity_file.read_text()

# Quest runs Android apps in a spatial window. Keep Minecraft's Android render
# surface edge-to-edge and hide Android chrome while the game activity is active.
helper = r"""
    private boolean pltIsMetaQuest() {
        String manufacturer = android.os.Build.MANUFACTURER == null ? "" : android.os.Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        String brand = android.os.Build.BRAND == null ? "" : android.os.Build.BRAND.toLowerCase(java.util.Locale.ROOT);
        String model = android.os.Build.MODEL == null ? "" : android.os.Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String device = android.os.Build.DEVICE == null ? "" : android.os.Build.DEVICE.toLowerCase(java.util.Locale.ROOT);
        return manufacturer.contains("meta") || manufacturer.contains("oculus")
                || brand.contains("meta") || brand.contains("oculus")
                || model.contains("quest") || model.contains("oculus")
                || device.contains("quest") || device.equals("hollywood");
    }

    private void pltApplyQuestFullscreen() {
        if (!pltIsMetaQuest()) return;
        final int flags = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN
                | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        final View decor = getWindow().getDecorView();
        decor.setFitsSystemWindows(false);
        decor.setSystemUiVisibility(flags);
        decor.setOnSystemUiVisibilityChangeListener(visibility -> {
            if ((visibility & View.SYSTEM_UI_FLAG_FULLSCREEN) == 0
                    || (visibility & View.SYSTEM_UI_FLAG_HIDE_NAVIGATION) == 0) {
                decor.setSystemUiVisibility(flags);
            }
        });
        if (contentFrame != null) contentFrame.setFitsSystemWindows(false);
        if (minecraftGLView != null) {
            minecraftGLView.setFitsSystemWindows(false);
            minecraftGLView.requestLayout();
            minecraftGLView.post(() -> {
                minecraftGLView.refreshSize(true);
                if (touchControllerInputView != null) {
                    touchControllerInputView.setSize(minecraftGLView.getWidth(), minecraftGLView.getHeight());
                }
            });
        }
        if (mControlLayout != null) {
            mControlLayout.setFitsSystemWindows(false);
            mControlLayout.requestLayout();
        }
    }

"""
if "private boolean pltIsMetaQuest()" not in source:
    marker = "    @Nullable\n    private RectF inputAreaRect;"
    if source.count(marker) != 1:
        raise SystemExit("Quest fullscreen patch: MainActivity field anchor missing")
    source = source.replace(marker, helper + marker, 1)

# Apply after the render hierarchy exists, then again whenever Android restores focus.
if "pltApplyQuestFullscreen();" not in source:
    marker = "        initLayout(R.layout.activity_basemain);"
    if source.count(marker) != 1:
        raise SystemExit("Quest fullscreen patch: activity layout anchor missing")
    source = source.replace(marker, marker + "\n        pltApplyQuestFullscreen();", 1)

resume = """    public void onResume() {
        super.onResume();
        if(PREF_ENABLE_GYRO) mGyroControl.enable();"""
resume_new = """    public void onResume() {
        super.onResume();
        pltApplyQuestFullscreen();
        if(PREF_ENABLE_GYRO) mGyroControl.enable();"""
if resume in source:
    source = source.replace(resume, resume_new, 1)
elif "pltApplyQuestFullscreen();" not in source[source.find("public void onResume()"):source.find("protected void onPause()")]:
    raise SystemExit("Quest fullscreen patch: onResume anchor missing")

focus_old = """        if (hasFocus) {
            Tools.setFullscreen(this, setFullscreen());
        }"""
focus_new = """        if (hasFocus) {
            Tools.setFullscreen(this, setFullscreen());
            pltApplyQuestFullscreen();
        }"""
if focus_old in source:
    source = source.replace(focus_old, focus_new, 1)
elif "pltApplyQuestFullscreen();" not in source[source.find("public void onWindowFocusChanged"):]:
    raise SystemExit("Quest fullscreen patch: window-focus anchor missing")

# Keep the actual OpenGL surface measured from the visible game view, not the
# headset's physical panel dimensions; this prevents a stretched/cropped frame.
surface_file = root / "MinecraftGLSurface.java"
surface = surface_file.read_text()
if "Quest surface uses its measured content bounds" not in surface:
    marker = """        newWidth = Tools.getDisplayFriendlyRes(getWidth(), LauncherPreferences.PREF_SCALE_FACTOR);
        newHeight = Tools.getDisplayFriendlyRes(getHeight(), LauncherPreferences.PREF_SCALE_FACTOR);"""
    replacement = """        // Quest may host this Android activity in a spatial panel. Use the
        // actual game surface bounds (not the headset's physical display size).
        // This keeps Minecraft's framebuffer matched to the visible panel.
        // Quest surface uses its measured content bounds.
        newWidth = Tools.getDisplayFriendlyRes(getWidth(), LauncherPreferences.PREF_SCALE_FACTOR);
        newHeight = Tools.getDisplayFriendlyRes(getHeight(), LauncherPreferences.PREF_SCALE_FACTOR);"""
    if surface.count(marker) != 1:
        raise SystemExit("Quest fullscreen patch: surface-size anchor missing")
    surface = surface.replace(marker, replacement, 1)
    surface_file.write_text(surface)

activity_file.write_text(source)
print("Quest fullscreen and render-surface sizing patch applied")
