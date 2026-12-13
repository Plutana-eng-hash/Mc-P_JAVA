from pathlib import Path

root = Path("runtime-source/app_pojavlauncher/src/main")
java = root / "java/net/kdt/pojavlaunch/fragments/MainMenuFragment.java"
source = java.read_text()

imports = [
    "import android.content.Intent;",
    "import android.database.Cursor;",
    "import android.net.Uri;",
    "import android.provider.DocumentsContract;",
    "import org.json.JSONObject;",
    "import java.io.FileOutputStream;",
    "import java.io.IOException;",
    "import java.io.InputStream;",
]
anchor = "import android.app.Dialog;"
if anchor not in source:
    raise SystemExit("MainMenuFragment import anchor changed")
for item in imports:
    if item not in source:
        source = source.replace(anchor, anchor + "\n" + item, 1)

field_anchor = "    private mcVersionSpinner mVersionSpinner;"
field_code = """
    private static final int REQUEST_IMPORT_CLIENT_FOLDER = 7351;
"""
if "REQUEST_IMPORT_CLIENT_FOLDER" not in source:
    source = source.replace(field_anchor, field_anchor + field_code, 1)

button_anchor = "        Button mOpenDirectoryButton = view.findViewById(R.id.open_files_button);"
if button_anchor not in source:
    raise SystemExit("Could not find launcher menu button binding")
if "import_version_folder_button" not in source:
    source = source.replace(button_anchor, button_anchor + """
        Button mImportVersionFolderButton = view.findViewById(R.id.import_version_folder_button);
""", 1)
listener_anchor = "        mEditProfileButton.setOnClickListener(v -> mVersionSpinner.openProfileEditor(requireActivity()));"
listener_code = """
        mImportVersionFolderButton.setOnClickListener(v -> {
            Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
            startActivityForResult(intent, REQUEST_IMPORT_CLIENT_FOLDER);
        });
"""
if "startActivityForResult(intent, REQUEST_IMPORT_CLIENT_FOLDER)" not in source:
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
            String jarId = null, jsonId = null, jarName = null, jsonName = null;
            try (Cursor cursor = requireContext().getContentResolver().query(children,
                    new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID,
                            DocumentsContract.Document.COLUMN_DISPLAY_NAME}, null, null, null)) {
                if (cursor == null) throw new IOException("Unable to read the selected folder.");
                while (cursor.moveToNext()) {
                    String name = cursor.getString(1);
                    if (name == null) continue;
                    String lower = name.toLowerCase(java.util.Locale.ROOT);
                    if (lower.endsWith(".jar") && jarId == null) {
                        jarId = cursor.getString(0); jarName = name;
                    } else if (lower.endsWith(".json") && jsonId == null) {
                        jsonId = cursor.getString(0); jsonName = name;
                    }
                }
            }
            if (jarId == null || jsonId == null)
                throw new IOException("Select a version folder containing both its client .jar and version .json.");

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

            String versionId = metadata.optString("id", "");
            if (versionId.isEmpty()) versionId = jsonName.substring(0, jsonName.length() - 5);
            if (!versionId.matches("[A-Za-z0-9._-]+"))
                throw new IOException("The version JSON contains an invalid version id.");

            File versionsRoot = new File(Tools.DIR_GAME_NEW, "versions");
            File versionDir = new File(versionsRoot, versionId);
            if (!versionDir.exists() && !versionDir.mkdirs())
                throw new IOException("Could not create the Minecraft versions folder.");
            copyImportedFile(jarUri, new File(versionDir, versionId + ".jar"));
            copyImportedFile(jsonUri, new File(versionDir, versionId + ".json"));

            final String importedVersionId = versionId;
            requireActivity().runOnUiThread(() -> {
                mVersionSpinner.reloadProfiles();
                new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                        .setTitle("Client version imported")
                        .setMessage(importedVersionId + " was added to the Installed versions list.")
                        .setPositiveButton(android.R.string.ok, null).show();
            });
        } catch (Exception error) {
            String message = error.getMessage() == null ? error.toString() : error.getMessage();
            requireActivity().runOnUiThread(() -> new androidx.appcompat.app.AlertDialog.Builder(requireContext())
                    .setTitle("Import failed").setMessage(message)
                    .setPositiveButton(android.R.string.ok, null).show());
        }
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

"""
if "importClientVersionFolder(Uri tree)" not in source:
    if method_anchor not in source: raise SystemExit("Could not find MainMenuFragment method insertion point")
    source = source.replace(method_anchor, method_code + method_anchor, 1)

java.write_text(source)

for layout_name in ("layout/fragment_launcher.xml", "layout-land/fragment_launcher.xml"):
    layout = root / "res" / layout_name
    if not layout.exists():
        continue
    xml = layout.read_text()
    if "import_version_folder_button" in xml:
        continue
    anchor = "\t\t</androidx.constraintlayout.widget.ConstraintLayout>"
    button = """
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/import_version_folder_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@drawable/ic_folder"
                android:text="Import client version folder"
                app:layout_constraintTop_toBottomOf="@id/open_files_button" />
"""
    if anchor not in xml:
        raise SystemExit("Could not find scroll menu insertion point in " + layout_name)
    xml = xml.replace(anchor, button + anchor, 1)
    layout.write_text(xml)
