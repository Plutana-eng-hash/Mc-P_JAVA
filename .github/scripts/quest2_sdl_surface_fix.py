from pathlib import Path

ROOT = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
surface_file = ROOT / "MinecraftGLSurface.java"
surface = surface_file.read_text()

# SDL's Java surface is created/destroyed independently from the GLSurface view.
# Quest 2 can resume the activity while SDL is still between those lifecycle states.
# Never dereference the nullable SDL surface during resize/change/destroy callbacks.
if "private static SDLSurface getSdlSurfaceIfReady()" not in surface:
    anchor = "    /** Called when the size need to be set at any point during the surface lifecycle **/"
    helper = """    /** Returns SDL's Java surface only while SDL has initialized it. */
    private static SDLSurface getSdlSurfaceIfReady() {
        try {
            return SDLActivity.getSDLSurface();
        } catch (RuntimeException ignored) {
            // SDL may be tearing down or rebuilding its surface during activity resume.
            return null;
        }
    }

"""
    if anchor not in surface:
        raise SystemExit("Could not find MinecraftGLSurface refreshSize insertion point")
    surface = surface.replace(anchor, helper + anchor, 1)

replacements = [
    (
        "if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);",
        "SDLSurface sdlSurface = getSdlSurfaceIfReady();\n                    if (sdlEnabled && sdlSurface != null) sdlSurface.surfaceChanged(holder, format, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);"
    ),
    (
        "if (sdlEnabled) SDLActivity.getSDLSurface().surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);",
        "SDLSurface sdlSurface = getSdlSurfaceIfReady();\n                    if (sdlEnabled && sdlSurface != null) sdlSurface.surfaceChanged(null, 0, Tools.currentDisplayMetrics.widthPixels, Tools.currentDisplayMetrics.heightPixels);"
    ),
    (
        "if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(holder);",
        "SDLSurface sdlSurface = getSdlSurfaceIfReady();\n                    if (sdlEnabled && sdlSurface != null) sdlSurface.surfaceDestroyed(holder);"
    ),
    (
        "if (sdlEnabled) SDLActivity.getSDLSurface().surfaceDestroyed(null);",
        "SDLSurface sdlSurface = getSdlSurfaceIfReady();\n                    if (sdlEnabled && sdlSurface != null) sdlSurface.surfaceDestroyed(null);"
    ),
    (
        "if (sdlEnabled) SDLActivity.getSDLSurface().nativeResize(windowWidth, windowHeight);",
        "SDLSurface sdlSurface = getSdlSurfaceIfReady();\n        if (sdlEnabled && sdlSurface != null) {\n            sdlSurface.nativeResize(windowWidth, windowHeight);\n        }"
    ),
]
for old, new in replacements:
    if old in surface:
        surface = surface.replace(old, new, 1)
    elif new not in surface:
        raise SystemExit("Could not safely patch SDL lifecycle call: " + old)
surface_file.write_text(surface)

# The delayed resume callback can outlive the view that scheduled it. Capture the
# view instance and verify it is still attached before requesting a size refresh.
activity_file = ROOT / "MainActivity.java"
activity = activity_file.read_text()
old = """        if(minecraftGLView != null)  // Useful when backing out of the app
            Tools.MAIN_HANDLER.postDelayed(() -> minecraftGLView.refreshSize(), 500);"""
new = """        final MinecraftGLSurface resumedView = minecraftGLView;
        if (resumedView != null) { // The Android/Quest surface may be recreated during resume.
            Tools.MAIN_HANDLER.postDelayed(() -> {
                if (isFinishing() || minecraftGLView != resumedView
                        || resumedView.getWindowToken() == null) {
                    return;
                }
                resumedView.post(() -> {
                    if (!isFinishing() && minecraftGLView == resumedView
                            && resumedView.getWindowToken() != null) {
                        resumedView.refreshSize();
                    }
                });
            }, 500);
        }"""
if old in activity:
    activity = activity.replace(old, new, 1)
elif "final MinecraftGLSurface resumedView = minecraftGLView;" not in activity:
    raise SystemExit("Could not safely patch MainActivity.onPostResume resize callback")
activity_file.write_text(activity)

print("Applied Quest/Android SDL surface lifecycle guards and stale resume callback protection.")
