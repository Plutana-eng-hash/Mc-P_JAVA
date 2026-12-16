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

# SurfaceView is a separately composited Android layer. On Horizon OS spatial
# panels this can appear as an opaque black layer above the game. Force the
# TextureView path on Quest so the game is composed inside the app surface;
# leave the existing renderer choice untouched on phones/tablets.
old = """        } catch (NullPointerException ignored){}
        if(useSurfaceView){"""
new = """        } catch (NullPointerException ignored){}
        String questModel = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(java.util.Locale.ROOT);
        String questManufacturer = Build.MANUFACTURER == null ? "" : Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT);
        if (questModel.contains("quest") || questManufacturer.contains("oculus") || questManufacturer.contains("meta")) {
            useSurfaceView = false;
            Log.i(TAG, "Meta Quest detected; using TextureView for spatial-panel rendering");
        }
        if(useSurfaceView){"""
if text.count(old) != 1:
    raise SystemExit("Expected renderer selection anchor; source changed upstream")
text = text.replace(old, new, 1)

source.write_text(text)
print("Applied null-safe SDL lifecycle handling and Meta Quest TextureView rendering")
