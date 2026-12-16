from pathlib import Path
import re

source = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MinecraftGLSurface.java")
text = source.read_text()

# Horizon OS can resume the activity before SDLActivity has attached its
# SDLSurface. Guard every SDL surface callback and skip nativeResize until
# the SDL Java surface exists; normal surface-created/changed callbacks will
# apply the latest dimensions once SDL is ready.
old = """        if (sdlEnabled) SDLActivity.getSDLSurface().nativeResize(windowWidth, windowHeight);"""
new = """        if (sdlEnabled) {
            SDLSurface sdlSurface = SDLActivity.getSDLSurface();
            if (sdlSurface != null) {
                sdlSurface.nativeResize(windowWidth, windowHeight);
            } else {
                Log.d(TAG, "Deferring SDL resize until SDLSurface is initialized");
            }
        }"""
if text.count(old) != 1:
    raise SystemExit("Expected exactly one SDL nativeResize call; source changed upstream")
text = text.replace(old, new, 1)

old = """                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);"""
new = """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);
                    }"""
if text.count(old) != 1:
    raise SystemExit("Expected SurfaceView SDL surfaceChanged callback; source changed upstream")
text = text.replace(old, new, 1)

old = """                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(holder);"""
new = """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceDestroyed(holder);
                    }"""
if text.count(old) != 1:
    raise SystemExit("Expected SurfaceView SDL surfaceDestroyed callback; source changed upstream")
text = text.replace(old, new, 1)

old = """                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);"""
new = """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);
                    }"""
if text.count(old) != 1:
    raise SystemExit("Expected TextureView SDL surfaceChanged callback; source changed upstream")
text = text.replace(old, new, 1)

old = """                    if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(null);"""
new = """                    if (sdlEnabled) {
                        SDLSurface sdlSurface = SDLActivity.getSDLSurface();
                        if (sdlSurface != null) sdlSurface.surfaceDestroyed(null);
                    }"""
if text.count(old) != 1:
    raise SystemExit("Expected TextureView SDL surfaceDestroyed callback; source changed upstream")
text = text.replace(old, new, 1)

# SurfaceView is a separately composited Android layer. Force TextureView on
# Quest so Minecraft is composed inside the app's spatial panel.
old = """        } catch (NullPointerException ignored){}
        if(useSurfaceView){"""
new = """        } catch (NullPointerException ignored){}
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (isMetaQuest) {
            useSurfaceView = false;
            Log.i(TAG, "Meta Quest detected; using TextureView for spatial-panel rendering");
        }
        if(useSurfaceView){"""
if text.count(old) != 1:
    raise SystemExit("Expected renderer selection anchor; source changed upstream")
text = text.replace(old, new, 1)
source.write_text(text)

# MainActivity previously chose its window background from the saved
# SurfaceView preference, even though the Quest override above selects
# TextureView. Keep the actual Quest TextureView path opaque and consistent.
activity = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MainActivity.java")
main = activity.read_text()
old_bg = """        // Enabling this on TextureView results in a broken white result
        if(PREF_USE_ALTERNATE_SURFACE) getWindow().setBackgroundDrawable(null);
        else getWindow().setBackgroundDrawable(new ColorDrawable(Color.BLACK));"""
new_bg = """        // Quest is forced to TextureView in MinecraftGLSurface.start().
        // Do not leave the SurfaceView preference's transparent window background
        // enabled for that TextureView path; it can produce a blank render panel.
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        boolean isMetaQuest = questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta");
        if (PREF_USE_ALTERNATE_SURFACE && !isMetaQuest) getWindow().setBackgroundDrawable(null);
        else getWindow().setBackgroundDrawable(new ColorDrawable(Color.BLACK));"""
if main.count(old_bg) != 1:
    raise SystemExit("Expected MainActivity alternate-surface background block; source changed upstream")
activity.write_text(main.replace(old_bg, new_bg, 1))

print("Applied null-safe SDL handling, Quest TextureView selection, and matching Quest window background")
