from pathlib import Path

source = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MinecraftGLSurface.java")
text = source.read_text()

old = """        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (isMetaQuest) {
            useSurfaceView = false;
            Log.i(TAG, "Meta Quest detected; using TextureView for spatial-panel rendering");
        }"""
new = """        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (isMetaQuest) {
            // Keep the native EGL window surface as a SurfaceView on Quest.
            // TextureView can leave the Minecraft EGL output black on Horizon OS
            // while ordinary Android overlay controls continue to render.
            useSurfaceView = true;
            Log.i(TAG, "Meta Quest detected; using native SurfaceView for Minecraft EGL output");
        }"""
if text.count(old) != 1:
    raise SystemExit("Expected previous Quest TextureView override exactly once")
text = text.replace(old, new, 1)

# Explicitly keep the game SurfaceView below the Android control overlay.
old = """            SurfaceView surfaceView = new SurfaceView(getContext());
            mSurface = surfaceView;"""
new = """            SurfaceView surfaceView = new SurfaceView(getContext());
            surfaceView.setZOrderOnTop(false);
            surfaceView.setZOrderMediaOverlay(false);
            mSurface = surfaceView;"""
if text.count(old) != 1:
    raise SystemExit("Expected SurfaceView creation anchor exactly once")
text = text.replace(old, new, 1)
source.write_text(text)

activity = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MainActivity.java")
main = activity.read_text()
old_bg = """        // Quest is forced to TextureView in MinecraftGLSurface.start().
        // Do not leave the SurfaceView preference's transparent window background
        // enabled for that TextureView path; it can produce a blank render panel.
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (PREF_USE_ALTERNATE_SURFACE && !isMetaQuest) getWindow().setBackgroundDrawable(null);
        else getWindow().setBackgroundDrawable(new ColorDrawable(Color.BLACK));"""
new_bg = """        // SurfaceView is used for Minecraft's EGL output on Meta Quest.
        // Keep the activity window transparent behind that independently
        // composed native surface, while retaining the original phone behavior.
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (PREF_USE_ALTERNATE_SURFACE || isMetaQuest) getWindow().setBackgroundDrawable(null);
        else getWindow().setBackgroundDrawable(new ColorDrawable(Color.BLACK));"""
if main.count(old_bg) != 1:
    raise SystemExit("Expected previous Quest window-background override exactly once")
activity.write_text(main.replace(old_bg, new_bg, 1))

print("Applied Quest native SurfaceView EGL output and transparent activity window")
