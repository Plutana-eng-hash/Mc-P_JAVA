# Quest renderer patch: keep SDL callbacks null-safe and use native EGL SurfaceView.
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

print("Applied null-safe SDL lifecycle callbacks; left upstream renderer selection unchanged")
