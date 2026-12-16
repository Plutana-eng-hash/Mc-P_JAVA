from pathlib import Path

root = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
path = root / "MainActivity.java"
source = path.read_text()

# MainActivity is only opened for a Minecraft session; keep the launcher itself
# unchanged. Quest firmware runs Android and may expose several device aliases.
marker = "    @Override\n    public void onResume() {"
helper = """    /** True only on Meta/Oculus Quest headsets; do not force fullscreen on phones. */
    private boolean isMetaQuestHeadset() {
        String identity = (Build.MANUFACTURER + " " + Build.MODEL + " "
                + Build.DEVICE + " " + Build.PRODUCT).toLowerCase(java.util.Locale.ROOT);
        return identity.contains("oculus") || identity.contains("meta quest")
                || identity.contains("quest2") || identity.contains("quest_2")
                || identity.contains("questpro") || identity.contains("quest3");
    }

    /** Hide Android system bars so Minecraft fills the Quest display panel. */
    private void applyQuestMinecraftImmersiveMode() {
        if (!isMetaQuestHeadset() || getWindow() == null) return;
        final int immersiveFlags = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY;
        View decor = getWindow().getDecorView();
        decor.setSystemUiVisibility(immersiveFlags);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
    }

"""
if "private void applyQuestMinecraftImmersiveMode()" not in source:
    if marker not in source:
        raise SystemExit("Could not locate MainActivity.onResume for Quest immersive mode")
    source = source.replace(marker, helper + marker, 1)

old = """    public void onResume() {
        super.onResume();
        if(PREF_ENABLE_GYRO) mGyroControl.enable();"""
new = """    public void onResume() {
        super.onResume();
        applyQuestMinecraftImmersiveMode();
        if(PREF_ENABLE_GYRO) mGyroControl.enable();"""
if old in source:
    source = source.replace(old, new, 1)
elif "applyQuestMinecraftImmersiveMode();" not in source:
    raise SystemExit("Could not add Quest immersive mode to onResume")

old = """        if (hasFocus) {
            Tools.setFullscreen(this, setFullscreen());
        }"""
new = """        if (hasFocus) {
            Tools.setFullscreen(this, setFullscreen());
            applyQuestMinecraftImmersiveMode();
        }"""
if old in source:
    source = source.replace(old, new, 1)
elif source.count("applyQuestMinecraftImmersiveMode();") < 2:
    raise SystemExit("Could not reapply Quest immersive mode when game regains focus")

path.write_text(source)
print("Quest-only immersive fullscreen enabled for Minecraft sessions.")
