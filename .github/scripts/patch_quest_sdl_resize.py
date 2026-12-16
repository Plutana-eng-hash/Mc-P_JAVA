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


# Quest panel rendering fix:
# A TextureView is required for composition with the Android control overlay.
# Keep the game texture at the bottom of ControlLayout so transparent controls,
# touch overlays and the drawer are composited above the game instead of
# covering its rendered frames.
quest_patch = """
        boolean isMetaQuest = (Build.MODEL + " " + Build.DEVICE + " " + Build.MANUFACTURER)
                .toLowerCase(java.util.Locale.ROOT).contains("quest");
        if (isMetaQuest) {
            useSurfaceView = false;
            Log.i(TAG, "Meta Quest detected: using bottom-layer TextureView for game composition");
        }
"""
anchor = "        if(useSurfaceView){"
if text.count(anchor) != 1:
    raise SystemExit("Could not locate renderer selection point")
text = text.replace(anchor, quest_patch + "\\n" + anchor, 1)

old_texture = """            TextureView textureView = new TextureView(getContext());
            textureView.setOpaque(true);
            textureView.setAlpha(1.0f);"""
new_texture = """            TextureView textureView = new TextureView(getContext());
            // Quest's spatial panel must composite the game texture with the
            // Android control overlay; an opaque texture can leave a black
            // backing plane when the compositor reorders panel layers.
            boolean isMetaQuest = (Build.MODEL + " " + Build.DEVICE + " " + Build.MANUFACTURER)
                    .toLowerCase(java.util.Locale.ROOT).contains("quest");
            textureView.setOpaque(!isMetaQuest);
            textureView.setAlpha(1.0f);"""
if text.count(old_texture) != 1:
    raise SystemExit("Could not locate TextureView initialization")
text = text.replace(old_texture, new_texture, 1)

old_add = "            ((ViewGroup)getParent()).addView(textureView);"
new_add = """            if ((Build.MODEL + " " + Build.DEVICE + " " + Build.MANUFACTURER)
                    .toLowerCase(java.util.Locale.ROOT).contains("quest")) {
                // Insert the game surface behind all control/overlay children.
                ((ViewGroup)getParent()).addView(textureView, 0);
            } else {
                ((ViewGroup)getParent()).addView(textureView);
            }"""
if text.count(old_add) != 1:
    raise SystemExit("Could not locate TextureView parent insertion")
text = text.replace(old_add, new_add, 1)
source.write_text(text)

print("Applied null-safe SDL lifecycle callbacks and Quest TextureView composition fix")
