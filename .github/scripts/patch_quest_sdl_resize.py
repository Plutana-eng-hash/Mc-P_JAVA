from pathlib import Path

source = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MinecraftGLSurface.java")
text = source.read_text()

# Keep SDL lifecycle callbacks safe when Horizon OS resumes the activity before
# SDLActivity has attached its Java surface.
replacements = [
("""        if (sdlEnabled) SDLActivity.getSDLSurface().nativeResize(windowWidth, windowHeight);""",
 """        if (sdlEnabled) {
            SDLSurface sdlSurface = SDLActivity.getSDLSurface();
            if (sdlSurface != null) sdlSurface.nativeResize(windowWidth, windowHeight);
            else Log.d(TAG, "Deferring SDL resize until SDLSurface is initialized");
        }"""),
("""                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);""",
 """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);
                    }"""),
("""                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(holder);""",
 """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceDestroyed(holder);
                    }"""),
("""                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);""",
 """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);
                    }"""),
("""                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(null);""",
 """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceDestroyed(null);
                    }""")
]
for old, new in replacements:
    if text.count(old) != 1:
        raise SystemExit("Expected exactly one SDL lifecycle source snippet; upstream source changed")
    text = text.replace(old, new, 1)

old = """        } catch (NullPointerException ignored){}
        if(useSurfaceView){"""
new = """        } catch (NullPointerException ignored){}
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (isMetaQuest) {
            // Use the native EGL window surface on Quest. The TextureView path
            // leaves the game image black on Horizon OS even when controls draw.
            useSurfaceView = true;
            Log.i(TAG, "Meta Quest detected; using native SurfaceView for Minecraft EGL output");
        }
        if(useSurfaceView){"""
if text.count(old) != 1:
    raise SystemExit("Expected renderer selection anchor exactly once")
text = text.replace(old, new, 1)

old = """            SurfaceView surfaceView = new SurfaceView(getContext());
            mSurface = surfaceView;"""
new = """            SurfaceView surfaceView = new SurfaceView(getContext());
            surfaceView.setZOrderOnTop(false);
            surfaceView.setZOrderMediaOverlay(false);
            mSurface = surfaceView;"""
if text.count(old) != 1:
    raise SystemExit("Expected SurfaceView creation anchor exactly once")
source.write_text(text.replace(old, new, 1))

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
new_bg = """        // Keep the activity window transparent behind Quest's native EGL surface.
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (PREF_USE_ALTERNATE_SURFACE || isMetaQuest) getWindow().setBackgroundDrawable(null);
        else getWindow().setBackgroundDrawable(new ColorDrawable(Color.BLACK));"""
if main.count(old_bg) != 1:
    raise SystemExit("Expected previous Quest window-background block exactly once")
activity.write_text(main.replace(old_bg, new_bg, 1))

print("Applied null-safe SDL callbacks and native SurfaceView EGL rendering for Quest")
