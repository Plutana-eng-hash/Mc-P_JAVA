from pathlib import Path
import re

root = Path("runtime-source/app_pojavlauncher/src/main")
java = root / "java/net/kdt/pojavlaunch/fragments/MainMenuFragment.java"
source = java.read_text()

# Persist an explicit marker so deletion can never target a downloaded version.
profile_model = root / "java/net/kdt/pojavlaunch/value/launcherprofiles/MinecraftProfile.java"
model_source = profile_model.read_text()
if "public boolean pltCustomClient;" not in model_source:
    if "public String type;" not in model_source:
        raise SystemExit("Could not locate MinecraftProfile type field")
    model_source = model_source.replace(
        "public String type;",
        "public String type;\n\tpublic boolean pltCustomClient;",
        1
    )
    profile_model.write_text(model_source)

# Add imports only when absent.
imports = [
    "import android.content.Intent;",
    "import android.database.Cursor;",
    "import android.net.Uri;",
    "import android.provider.DocumentsContract;",
    "import org.json.JSONObject;",
    "import java.io.FileOutputStream;",
    "import java.io.IOException;",
    "import java.io.InputStream;",
    "import net.kdt.pojavlaunch.value.launcherprofiles.LauncherProfiles;",
]
anchor = "import android.app.Dialog;"
if anchor not in source:
    raise SystemExit("MainMenuFragment import anchor changed")
for item in imports:
    if item not in source:
        source = source.replace(anchor, anchor + "\n" + item, 1)

field_anchor = "    private mcVersionSpinner mVersionSpinner;"
field_code = "\n    private static final int REQUEST_IMPORT_CLIENT_FOLDER = 7351;\n"
if "REQUEST_IMPORT_CLIENT_FOLDER" not in source:
    if field_anchor not in source: raise SystemExit("Missing version spinner field")
    source = source.replace(field_anchor, field_anchor + field_code, 1)

button_anchor = "        Button mOpenDirectoryButton = view.findViewById(R.id.open_files_button);"
if button_anchor not in source:
    raise SystemExit("Could not find launcher menu button binding")
if "R.id.custom_client_button" not in source:
    source = source.replace(button_anchor, button_anchor + """
        Button mCustomClientButton = view.findViewById(R.id.custom_client_button);
        Button mDeleteCustomClientButton = view.findViewById(R.id.delete_custom_client_button);
""", 1)

listener_anchor = "        mEditProfileButton.setOnClickListener(v -> mVersionSpinner.openProfileEditor(requireActivity()));"
listener_code = """
        mCustomClientButton.setOnClickListener(v -> {
            Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
            startActivityForResult(intent, REQUEST_IMPORT_CLIENT_FOLDER);
        });
        mDeleteCustomClientButton.setOnClickListener(v -> confirmDeleteCustomClient());
"""
if "private void confirmDeleteCustomClient()" not in source:
    if listener_anchor not in source: raise SystemExit("Could not find profile editor listener")
    source = source.replace(listener_anchor, listener_anchor + listener_code, 1)

method_anchor = "    private void runInstallerWithConfirmation(boolean isCustomArgs) {"
method_code = r"""
    @Override
    public void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQUEST_IMPORT_CLIENT_FOLDER || resultCode != android.app.Activity.RESULT_OK
                || data == null || data.getData() == null) return;
        Uri tree = data.getData();
        try {
            requireContext().getContentResolver().takePersistableUriPermission(
                    tree, Intent.FLAG_GRANT_READ_URI_PERMISSION);
        } catch (Exception ignored) {}
        importClientVersionFolder(tree);
    }

    private void importClientVersionFolder(Uri tree) {
        try {
            String treeId = DocumentsContract.getTreeDocumentId(tree);
            Uri children = DocumentsContract.buildChildDocumentsUriUsingTree(tree, treeId);
            String jarId = null, jsonId = null, jsonName = null;
            try (Cursor cursor = requireContext().getContentResolver().query(children,
                    new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID,
                            DocumentsContract.Document.COLUMN_DISPLAY_NAME}, null, null, null)) {
                if (cursor == null) throw new IOException("Unable to read the selected folder.");
                while (cursor.moveToNext()) {
                    String name = cursor.getString(1);
                    if (name == null) continue;
                    String lower = name.toLowerCase(java.util.Locale.ROOT);
                    if (lower.endsWith(".jar") && jarId == null) jarId = cursor.getString(0);
                    else if (lower.endsWith(".json") && jsonId == null) {
                        jsonId = cursor.getString(0);
                        jsonName = name;
                    }
                }
            }
            if (jarId == null || jsonId == null)
                throw new IOException("Choose a client folder containing both a .jar and a .json file.");

            String folderName = getSelectedFolderName(tree, treeId);
            if (folderName == null || folderName.trim().isEmpty())
                folderName = jsonName.substring(0, jsonName.length() - 5);
            folderName = folderName.trim();

            Uri jarUri = DocumentsContract.buildDocumentUriUsingTree(tree, jarId);
            Uri jsonUri = DocumentsContract.buildDocumentUriUsingTree(tree, jsonId);
            JSONObject metadata;
            try (InputStream input = requireContext().getContentResolver().openInputStream(jsonUri)) {
                if (input == null) throw new IOException("Unable to open the version JSON.");
                java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
                byte[] buffer = new byte[8192];
                int count;
                while ((count = input.read(buffer)) != -1) bytes.write(buffer, 0, count);
                metadata = new JSONObject(bytes.toString("UTF-8"));
            }

            String originalId = metadata.optString("id", "");
            if (originalId.isEmpty()) originalId = jsonName.substring(0, jsonName.length() - 5);
            String safeName = folderName.replaceAll("[^A-Za-z0-9._-]", "_");
            if (safeName.isEmpty()) safeName = "client";
            if (safeName.length() > 70) safeName = safeName.substring(0, 70);

            // Custom versions always get a private namespace. Never write into a
            // downloaded vanilla/mod-loader version directory with the same ID.
            String baseId = "plt-custom-" + safeName;
            File versionsRoot = new File(Tools.DIR_HOME_VERSION);
            if (!versionsRoot.exists() && !versionsRoot.mkdirs())
                throw new IOException("Could not create the Minecraft versions folder.");
            String sourceUri = tree.toString();
            String targetId = baseId;
            File versionDir = new File(versionsRoot, targetId);
            int suffix = 2;
            while (versionDir.exists() && !sourceUri.equals(readCustomSource(versionDir))) {
                targetId = baseId + "-" + suffix++;
                versionDir = new File(versionsRoot, targetId);
            }
            if (versionDir.exists() && !sourceUri.equals(readCustomSource(versionDir)))
                throw new IOException("A different custom client already uses this folder name.");

            if (!versionDir.exists() && !versionDir.mkdirs())
                throw new IOException("Could not create the custom client folder.");

            metadata.put("id", targetId);
            copyImportedFile(jarUri, new File(versionDir, targetId + ".jar"));
            File jsonTarget = new File(versionDir, targetId + ".json");
            try (FileOutputStream output = new FileOutputStream(jsonTarget)) {
                output.write(metadata.toString(2).getBytes("UTF-8"));
                output.flush();
            }
            try (FileOutputStream output = new FileOutputStream(new File(versionDir, ".plt-source-uri"))) {
                output.write(sourceUri.getBytes("UTF-8"));
                output.flush();
            }

            LauncherProfiles.load();
            net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile profile = null;
            String profileKey = null;
            for (String existingKey : LauncherProfiles.mainProfileJson.profiles.keySet()) {
                net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile existing =
                        LauncherProfiles.mainProfileJson.profiles.get(existingKey);
                if (existing != null && existing.pltCustomClient
                        && targetId.equals(existing.lastVersionId)) {
                    profile = existing;
                    profileKey = existingKey;
                    break;
                }
            }
            if (profile == null) {
                profile = new net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile();
                profileKey = LauncherProfiles.getFreeProfileKey();
                LauncherProfiles.mainProfileJson.profiles.put(profileKey, profile);
            }
            profile.name = folderName;
            profile.pltCustomClient = true;
            profile.lastVersionId = targetId;
            LauncherProfiles.write();
            LauncherPreferences.DEFAULT_PREF.edit()
                    .putString(LauncherPreferences.PREF_KEY_CURRENT_PROFILE, profileKey).apply();

            final String importedName = folderName;
            requireActivity().runOnUiThread(() -> {
                mVersionSpinner.reloadProfiles();
                new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                        .setTitle("Custom client added")
                        .setMessage(importedName + " was added without replacing any downloaded version.")
                        .setPositiveButton(android.R.string.ok, null).show();
            });
        } catch (Exception error) {
            String message = error.getMessage() == null ? error.toString() : error.getMessage();
            requireActivity().runOnUiThread(() -> new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                    .setTitle("Import failed").setMessage(message)
                    .setPositiveButton(android.R.string.ok, null).show());
        }
    }

    private String getSelectedFolderName(Uri tree, String treeId) {
        Uri folder = DocumentsContract.buildDocumentUriUsingTree(tree, treeId);
        try (Cursor cursor = requireContext().getContentResolver().query(folder,
                new String[]{DocumentsContract.Document.COLUMN_DISPLAY_NAME}, null, null, null)) {
            if (cursor != null && cursor.moveToFirst()) return cursor.getString(0);
        } catch (Exception ignored) {}
        int colon = treeId.lastIndexOf(':');
        return colon >= 0 ? treeId.substring(colon + 1) : treeId;
    }

    private String readCustomSource(File versionDir) {
        File marker = new File(versionDir, ".plt-source-uri");
        if (!marker.isFile()) return null;
        try (java.io.FileInputStream input = new java.io.FileInputStream(marker)) {
            java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
            byte[] buffer = new byte[4096];
            int count;
            while ((count = input.read(buffer)) != -1) bytes.write(buffer, 0, count);
            return bytes.toString("UTF-8");
        } catch (Exception ignored) { return null; }
    }

    private void copyImportedFile(Uri source, File target) throws IOException {
        File temporary = new File(target.getParentFile(), target.getName() + ".part");
        try (InputStream input = requireContext().getContentResolver().openInputStream(source);
             FileOutputStream output = new FileOutputStream(temporary)) {
            if (input == null) throw new IOException("Could not open selected client file.");
            byte[] buffer = new byte[32768];
            int count;
            while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
            output.flush();
        }
        if (target.exists() && !target.delete()) {
            temporary.delete();
            throw new IOException("Could not replace " + target.getName());
        }
        if (!temporary.renameTo(target)) {
            temporary.delete();
            throw new IOException("Could not save " + target.getName());
        }
    }

    private void confirmDeleteCustomClient() {
        LauncherProfiles.load();
        String key = LauncherPreferences.DEFAULT_PREF.getString(
                LauncherPreferences.PREF_KEY_CURRENT_PROFILE, "");
        net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile profile =
                LauncherProfiles.mainProfileJson.profiles.get(key);
        if (profile == null || !profile.pltCustomClient) {
            new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                    .setTitle("No custom client selected")
                    .setMessage("Select an imported Custom Client first. Downloaded Minecraft versions cannot be deleted here.")
                    .setPositiveButton(android.R.string.ok, null).show();
            return;
        }
        final net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile selectedProfile = profile;
        new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                .setTitle("Delete " + selectedProfile.name + "?")
                .setMessage("This removes the custom client's version folder and its launcher entry. This cannot be undone.")
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton("Delete", (dialog, which) -> deleteSelectedCustomClient(key, selectedProfile))
                .show();
    }

    private void deleteSelectedCustomClient(String profileKey,
            net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile profile) {
        try {
            File versionsRoot = new File(Tools.DIR_HOME_VERSION).getCanonicalFile();
            File versionDir = new File(versionsRoot, profile.lastVersionId).getCanonicalFile();
            if (!versionDir.getParentFile().equals(versionsRoot)
                    || !new File(versionDir, ".plt-source-uri").isFile())
                throw new IOException("This version is not marked as an imported custom client.");
            deleteCustomDirectory(versionDir);
            LauncherProfiles.mainProfileJson.profiles.remove(profileKey);
            if (LauncherProfiles.mainProfileJson.profiles.isEmpty()) {
                LauncherProfiles.mainProfileJson.profiles.put(
                        LauncherProfiles.getFreeProfileKey(),
                        net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile.getDefaultProfile());
            }
            String nextKey = LauncherProfiles.mainProfileJson.profiles.keySet().iterator().next();
            LauncherProfiles.write();
            LauncherPreferences.DEFAULT_PREF.edit()
                    .putString(LauncherPreferences.PREF_KEY_CURRENT_PROFILE, nextKey).apply();
            mVersionSpinner.reloadProfiles();
            new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                    .setTitle("Custom client deleted")
                    .setMessage(profile.name + " and its version folder were deleted.")
                    .setPositiveButton(android.R.string.ok, null).show();
        } catch (Exception error) {
            new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                    .setTitle("Delete failed")
                    .setMessage(error.getMessage() == null ? error.toString() : error.getMessage())
                    .setPositiveButton(android.R.string.ok, null).show();
        }
    }

    private void deleteCustomDirectory(File directory) throws IOException {
        File[] children = directory.listFiles();
        if (children != null) {
            for (File child : children) {
                if (child.isDirectory()) deleteCustomDirectory(child);
                else if (!child.delete()) throw new IOException("Could not delete " + child.getName());
            }
        }
        if (!directory.delete()) throw new IOException("Could not delete custom client folder.");
    }

"""
if "private void confirmDeleteCustomClient()" not in source:
    if method_anchor not in source: raise SystemExit("Could not find MainMenuFragment method insertion point")
    source = source.replace(method_anchor, method_code + method_anchor, 1)
java.write_text(source)

# Make custom-client entries display only the selected source folder's name.
adapter = root / "java/net/kdt/pojavlaunch/profiles/ProfileAdapter.java"
if not adapter.exists():
    raise SystemExit("ProfileAdapter.java was not found")
a = adapter.read_text()
old = """        String versionName = minecraftProfile.lastVersionId;

        if (MinecraftProfile.LATEST_RELEASE.equalsIgnoreCase(versionName))"""
new = """        String versionName = minecraftProfile.lastVersionId;
        if (minecraftProfile.pltCustomClient) versionName = null;

        if (versionName != null && MinecraftProfile.LATEST_RELEASE.equalsIgnoreCase(versionName))"""
if old in a:
    a = a.replace(old, new, 1)
elif "if (minecraftProfile.pltCustomClient) versionName = null;" not in a:
    raise SystemExit("Could not locate ProfileAdapter version label logic")
adapter.write_text(a)

# Place Custom Client in its own full-width row. The replacement PLT-JAVA
# layout uses a vertical plt_menu_rows with nested horizontal button rows;
# inserting after open_files_button itself would put this button in the
# two-column row and clip it. Remove any legacy home-screen delete control.
res = root / "res"
for layout_name in ("layout/fragment_launcher.xml", "layout-land/fragment_launcher.xml"):
    layout = res / layout_name
    if not layout.exists(): continue
    xml = layout.read_text()
    xml, _ = re.subn(
        r'\\s*<com\\.kdt\\.mcgui\\.LauncherMenuButton\\s+android:id="@\\+id/delete_custom_client_button".*?/>',
        '', xml, flags=re.S
    )
    xml, _ = re.subn(
        r'\\s*<com\\.kdt\\.mcgui\\.LauncherMenuButton\\s+android:id="@\\+id/custom_client_button".*?/>',
        '', xml, flags=re.S
    )
    custom = """
        <com.kdt.mcgui.LauncherMenuButton
            android:id="@+id/custom_client_button"
            style="@style/LauncherMenuButton.Universal"
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:layout_marginStart="4dp"
            android:layout_marginEnd="4dp"
            android:layout_marginTop="8dp"
            android:layout_marginBottom="4dp"
            android:gravity="center_vertical|start"
            android:paddingStart="16dp"
            android:paddingEnd="12dp"
            android:drawableStart="@drawable/plt_custom_client_icon"
            android:drawablePadding="12dp"
            android:text="Custom Client"
            android:textAllCaps="false"
            android:textColor="#FFFFFFFF"
            android:textSize="14sp"
            android:maxLines="1"
            android:ellipsize="end" />
"""
    # New PLT-JAVA layout: append as a sibling after the second horizontal row
    # inside the vertical shortcut column.
    rows_marker = 'android:id="@+id/plt_menu_rows"'
    rows_pos = xml.find(rows_marker)
    if rows_pos >= 0:
        rows_open = xml.rfind("<LinearLayout", 0, rows_pos)
        if rows_open < 0: raise SystemExit("Could not find PLT-JAVA menu rows container in " + layout_name)
        files_pos = xml.find('android:id="@+id/open_files_button"', rows_pos)
        if files_pos < 0: raise SystemExit("Could not find Game Files button in " + layout_name)
        files_end = xml.find("/>", files_pos)
        row_close = xml.find("</LinearLayout>", files_end)
        if files_end < 0 or row_close < 0:
            raise SystemExit("Could not locate the end of the Game Files row in " + layout_name)
        insert_at = row_close + len("</LinearLayout>")
        xml = xml[:insert_at] + custom + xml[insert_at:]
    else:
        # Upstream fallback: the original layout is a ConstraintLayout inside a
        # ScrollView, so place the full-width button after Open Game Directory.
        open_pos = xml.find('android:id="@+id/open_files_button"')
        if open_pos < 0: raise SystemExit("Could not find Open Game Directory in " + layout_name)
        tag_end = xml.find("/>", open_pos)
        if tag_end < 0: raise SystemExit("Could not find the end of Open Game Directory in " + layout_name)
        custom = custom.replace('android:layout_marginStart="4dp"', 'app:layout_constraintTop_toBottomOf="@id/open_files_button"')
        custom = custom.replace('            android:layout_marginEnd="4dp"\\n', '')
        xml = xml[:tag_end + 2] + custom + xml[tag_end + 2:]
    layout.write_text(xml)

# Pixel-art isometric box icon, white strokes and small pixel blocks.
icon = res / "drawable/plt_custom_client_icon.xml"
icon.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.5" android:strokeLineJoin="miter"
        android:pathData="M12,2.5 L21,7.2 L21,16.8 L12,21.5 L3,16.8 L3,7.2 Z
                          M3,7.2 L12,12 L21,7.2 M12,12 L12,21.5
                          M7.5,4.8 L16.5,9.5" />
    <path android:fillColor="#FFFFFFFF"
        android:pathData="M5,9 H7 V11 H5 Z M8,11 H10 V13 H8 Z
                          M15,13 H17 V15 H15 Z M18,10 H20 V12 H18 Z
                          M10,16 H12 V18 H10 Z" />
</vector>
""")

# FINAL CLIENT-MENU / LAYOUT PASS
main_source = java.read_text()
main_source = main_source.replace("        Button mDeleteCustomClientButton = view.findViewById(R.id.delete_custom_client_button);\n", "")
main_source = main_source.replace("        mDeleteCustomClientButton.setOnClickListener(v -> confirmDeleteCustomClient());\n", "")

spinner = root / "java/com/kdt/mcgui/mcVersionSpinner.java"
if not spinner.exists(): raise SystemExit("mcVersionSpinner.java was not found")
sp = spinner.read_text()
for imp in ("import net.kdt.pojavlaunch.value.launcherprofiles.LauncherProfiles;",
            "import net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile;"):
    if imp not in sp:
        sp = sp.replace("import net.kdt.pojavlaunch.Tools;", "import net.kdt.pojavlaunch.Tools;\n" + imp, 1)
anchor = "        mListView.setOnItemClickListener((parent, view, position, id) -> {"
if "setOnItemLongClickListener" not in sp:
    if anchor not in sp: raise SystemExit("Could not find version dropdown item listener")
    long_click = """
        // Long-press an imported client to open its own actions menu.
        mListView.setOnItemLongClickListener((parent, row, position, id) -> {
            Object selected = mProfileAdapter.getItem(position);
            if (!(selected instanceof String)) return false;
            String profileKey = (String) selected;
            LauncherProfiles.load();
            MinecraftProfile profile = LauncherProfiles.mainProfileJson.profiles.get(profileKey);
            if (profile == null || !profile.pltCustomClient) return false;
            net.kdt.pojavlaunch.fragments.MainMenuFragment.showCustomClientActions(
                    getContext(), profileKey, () -> {
                        mProfileAdapter.reloadProfiles();
                        setProfileSelection(0);
                    });
            return true;
        });

"""
    sp = sp.replace(anchor, long_click + anchor, 1)
spinner.write_text(sp)

if "showCustomClientActions(" not in main_source:
    methods = r"""
    public static void showCustomClientActions(android.content.Context context,
            String profileKey, Runnable afterDelete) {
        LauncherProfiles.load();
        MinecraftProfile profile = LauncherProfiles.mainProfileJson.profiles.get(profileKey);
        if (profile == null || !profile.pltCustomClient) return;
        new androidx.appcompat.app.AlertDialog.Builder(context)
                .setTitle(profile.name == null ? "Custom Client" : profile.name)
                .setMessage("Manage this imported client.")
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton("Delete Custom Client", (dialog, which) ->
                        confirmCustomClientDeletion(context, profileKey, profile, afterDelete))
                .show();
    }

    private static void confirmCustomClientDeletion(android.content.Context context,
            String profileKey, MinecraftProfile profile, Runnable afterDelete) {
        new androidx.appcompat.app.AlertDialog.Builder(context)
                .setTitle("Delete " + profile.name + "?")
                .setMessage("This removes this custom client's version folder and launcher entry. Downloaded Minecraft versions are not affected.")
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton("Delete", (dialog, which) -> {
                    try {
                        File versionsRoot = new File(Tools.DIR_HOME_VERSION).getCanonicalFile();
                        File versionDir = new File(versionsRoot, profile.lastVersionId).getCanonicalFile();
                        if (versionDir.getParentFile() == null
                                || !versionDir.getParentFile().equals(versionsRoot)
                                || !new File(versionDir, ".plt-source-uri").isFile())
                            throw new java.io.IOException("This folder is not a verified imported custom client.");
                        deleteCustomClientTree(versionDir);
                        LauncherProfiles.mainProfileJson.profiles.remove(profileKey);
                        if (LauncherProfiles.mainProfileJson.profiles.isEmpty()) {
                            LauncherProfiles.mainProfileJson.profiles.put(
                                    LauncherProfiles.getFreeProfileKey(), MinecraftProfile.getDefaultProfile());
                        }
                        String nextKey = LauncherProfiles.mainProfileJson.profiles.keySet().iterator().next();
                        LauncherProfiles.write();
                        LauncherPreferences.DEFAULT_PREF.edit()
                                .putString(LauncherPreferences.PREF_KEY_CURRENT_PROFILE, nextKey).apply();
                        if (afterDelete != null) afterDelete.run();
                        android.widget.Toast.makeText(context, "Custom client deleted", android.widget.Toast.LENGTH_SHORT).show();
                    } catch (Exception error) {
                        new androidx.appcompat.app.AlertDialog.Builder(context)
                                .setTitle("Delete failed")
                                .setMessage(error.getMessage() == null ? error.toString() : error.getMessage())
                                .setPositiveButton(android.R.string.ok, null).show();
                    }
                }).show();
    }

    private static void deleteCustomClientTree(File directory) throws java.io.IOException {
        File[] children = directory.listFiles();
        if (children != null) {
            for (File child : children) {
                if (child.isDirectory()) deleteCustomClientTree(child);
                else if (!child.delete()) throw new java.io.IOException("Could not delete " + child.getName());
            }
        }
        if (!directory.delete()) throw new java.io.IOException("Could not delete the custom client folder.");
    }

"""
    method_anchor = "    private void runInstallerWithConfirmation(boolean isCustomArgs) {"
    if method_anchor not in main_source: raise SystemExit("Could not find MainMenuFragment method insertion point")
    main_source = main_source.replace(method_anchor, methods + method_anchor, 1)
java.write_text(main_source)

# Keep the launcher layout transformations above. The later generic rebuild
# assumed upstream button IDs that are intentionally moved/removed by the
# shortcut-grid and skins patches, causing the build to abort. The Custom
# Client entry is already inserted after Open Game Directory in the scroll view.
