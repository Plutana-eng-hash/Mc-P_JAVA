from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

repo = Path(".")
runtime = repo / "runtime-source/app_pojavlauncher/src/main"
assets = runtime / "assets/plt-worlds"
source_zip = repo / ".github/assets/Y23-Snowy-Cabin-Minecraft-1.16.5.zip"
asset_zip = assets / "y23-snowy-cabin-1.16.5.zip"
assets.mkdir(parents=True, exist_ok=True)

if source_zip.is_file():
    shutil.copy2(source_zip, asset_zip)
    print(f"Bundled cabin world asset: {asset_zip} ({asset_zip.stat().st_size} bytes)")
else:
    print("WARNING: cabin ZIP is not present at .github/assets/Y23-Snowy-Cabin-Minecraft-1.16.5.zip; the APK will have the installer entry but cannot install the world until the asset is added.")

java_root = runtime / "java/net/kdt/pojavlaunch"
installer = java_root / "PltCabinWorldInstaller.java"
installer.parent.mkdir(parents=True, exist_ok=True)
installer.write_text(r'''package net.kdt.pojavlaunch;

import android.app.Activity;
import android.app.ProgressDialog;
import android.widget.Toast;
import android.os.Handler;
import android.os.Looper;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Installs the bundled Minecraft 1.16.5 Y23 Snowy Cabin save into the active game directory. */
public final class PltCabinWorldInstaller {
    private static final String ASSET = "plt-worlds/y23-snowy-cabin-1.16.5.zip";
    private static final String WORLD = "Y23 - Snowy Cabin (1.16.5)";
    private static final long MAX_UNCOMPRESSED = 512L * 1024L * 1024L;

    private PltCabinWorldInstaller() {}

    public static void install(Activity activity) {
        File saves = new File(Tools.DIR_GAME_NEW, "saves");
        File target = new File(saves, WORLD);
        if (target.isDirectory() && new File(target, "level.dat").isFile()) {
            Toast.makeText(activity, "Y23 Snowy Cabin is already installed. Open Singleplayer to play it.", Toast.LENGTH_LONG).show();
            return;
        }
        ProgressDialog dialog = new ProgressDialog(activity);
        dialog.setTitle("Installing Y23 Snowy Cabin");
        dialog.setMessage("Copying the Minecraft 1.16.5 world into saves…");
        dialog.setIndeterminate(true);
        dialog.setCancelable(false);
        dialog.show();
        new Thread(() -> {
            String result;
            File staging = new File(saves, WORLD + ".installing");
            try {
                if (!saves.exists() && !saves.mkdirs()) throw new Exception("Could not create the Minecraft saves folder.");
                deleteTree(staging);
                if (!staging.mkdirs()) throw new Exception("Could not create temporary world folder.");
                long written = 0;
                int entries = 0;
                try (InputStream raw = activity.getAssets().open(ASSET);
                     ZipInputStream zip = new ZipInputStream(raw)) {
                    ZipEntry entry;
                    byte[] buffer = new byte[32768];
                    while ((entry = zip.getNextEntry()) != null) {
                        String name = entry.getName().replace('\\', '/');
                        String prefix = WORLD + "/";
                        if (!name.startsWith(prefix)) {
                            zip.closeEntry();
                            continue;
                        }
                        String relative = name.substring(prefix.length());
                        if (relative.isEmpty()) { zip.closeEntry(); continue; }
                        File out = new File(staging, relative);
                        String canonicalRoot = staging.getCanonicalPath() + File.separator;
                        if (!out.getCanonicalPath().startsWith(canonicalRoot)) throw new Exception("Unsafe path in cabin archive.");
                        if (entry.isDirectory()) {
                            if (!out.exists() && !out.mkdirs()) throw new Exception("Could not create " + relative);
                        } else {
                            File parent = out.getParentFile();
                            if (parent != null && !parent.exists() && !parent.mkdirs()) throw new Exception("Could not create world subfolder.");
                            try (FileOutputStream stream = new FileOutputStream(out)) {
                                int count;
                                while ((count = zip.read(buffer)) != -1) {
                                    written += count;
                                    if (written > MAX_UNCOMPRESSED) throw new Exception("Cabin archive exceeds the safe extraction limit.");
                                    stream.write(buffer, 0, count);
                                }
                            }
                            entries++;
                        }
                        zip.closeEntry();
                    }
                }
                if (!new File(staging, "level.dat").isFile() || !new File(staging, "region").isDirectory() || entries < 2)
                    throw new Exception("The bundled cabin archive is incomplete or has an unexpected folder structure.");
                if (target.exists()) deleteTree(target);
                if (!staging.renameTo(target)) throw new Exception("Could not move the installed world into Minecraft saves.");
                result = "Y23 - Snowy Cabin installed. Open Singleplayer → Y23 - Snowy Cabin (1.16.5).";
            } catch (Exception error) {
                deleteTree(staging);
                result = "Cabin install failed: " + (error.getMessage() == null ? error.getClass().getSimpleName() : error.getMessage());
            }
            final String message = result;
            new Handler(Looper.getMainLooper()).post(() -> {
                if (dialog.isShowing()) dialog.dismiss();
                Toast.makeText(activity, message, Toast.LENGTH_LONG).show();
            });
        }, "PltCabinWorldInstall").start();
    }

    private static void deleteTree(File file) {
        if (file == null || !file.exists()) return;
        File[] children = file.listFiles();
        if (children != null) for (File child : children) deleteTree(child);
        //noinspection ResultOfMethodCallIgnored
        file.delete();
    }
}
''')

menu_file = java_root / "fragments/MainMenuFragment.java"
menu = menu_file.read_text()
import_line = "import net.kdt.pojavlaunch.PltCabinWorldInstaller;"
if import_line not in menu:
    anchor = "import net.kdt.pojavlaunch.Tools;"
    if anchor not in menu:
        raise SystemExit("Could not find Tools import in MainMenuFragment")
    menu = menu.replace(anchor, anchor + chr(10) + import_line, 1)
button_anchor = "        Button mOpenDirectoryButton = view.findViewById(R.id.open_files_button);"
button_code = """        Button mCabinWorldButton = view.findViewById(R.id.plt_cabin_world_button);
        if (mCabinWorldButton != null) {
            mCabinWorldButton.setVisibility(View.VISIBLE);
            mCabinWorldButton.setOnClickListener(v -> PltCabinWorldInstaller.install(requireActivity()));
        }
"""
if "PltCabinWorldInstaller.install" not in menu:
    if button_anchor not in menu:
        raise SystemExit("Could not find Open Files button binding in MainMenuFragment")
    menu = menu.replace(button_anchor, button_anchor + chr(10) + button_code, 1)
menu_file.write_text(menu)

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ET.register_namespace("app", "http://schemas.android.com/apk/res-auto")
A = "{http://schemas.android.com/apk/res/android}"
P = "{http://schemas.android.com/apk/res-auto}"
for name in ("layout/fragment_launcher.xml", "layout-land/fragment_launcher.xml"):
    path = runtime / "res" / name
    tree = ET.parse(path)
    root = tree.getroot()
    existing = root.find(".//*[@"+A+"id='@+id/plt_cabin_world_button']")
    if existing is None:
        open_files = root.find(".//*[@"+A+"id='@+id/open_files_button']")
        if open_files is None:
            raise SystemExit("Could not find open_files_button in " + name)
        parent_map = {child: parent for parent in root.iter() for child in list(parent)}
        parent = parent_map.get(open_files)
        if parent is None:
            raise SystemExit("Could not locate scroll content for " + name)
        cabin = ET.Element("com.kdt.mcgui.LauncherMenuButton", {
            A+"id": "@+id/plt_cabin_world_button",
            A+"layout_width": "match_parent",
            A+"layout_height": "wrap_content",
            A+"text": "Install Y23 Snowy Cabin (1.16.5)",
            A+"drawableStart": "@drawable/ic_menu_install_jar",
            A+"visibility": "visible",
            P+"layout_constraintTop_toBottomOf": "@id/open_files_button"
        })
        children = list(parent)
        parent.insert(children.index(open_files) + 1, cabin)
    tree.write(path, encoding="utf-8", xml_declaration=True)
print("Cabin world installer and launcher button integrated.")
