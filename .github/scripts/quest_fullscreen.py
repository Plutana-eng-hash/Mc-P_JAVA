from pathlib import Path
import xml.etree.ElementTree as ET

manifest_file = Path("runtime-source/app_pojavlauncher/src/main/AndroidManifest.xml")
manifest = manifest_file.read_text()

# Meta Horizon OS runs ordinary Android apps as spatial panels. Android
# immersive/fullscreen flags do not enlarge that panel. Declare the Quest
# panel size on the launcher, launcher UI, and Minecraft game activities.
supported = '''        <meta-data
            android:name="com.oculus.supportedDevices"
            android:value="quest2|questpro|quest3|quest3s" />
'''
if 'android:name="com.oculus.supportedDevices"' not in manifest:
    anchor = '        android:theme="@style/AppTheme">\n'
    if manifest.count(anchor) != 1:
        raise SystemExit("Quest panel patch: completed application tag anchor missing")
    manifest = manifest.replace(anchor, anchor + supported, 1)

layout = '''            <layout
                android:defaultWidth="1600dp"
                android:defaultHeight="960dp" />
'''
for activity in (".TestStorageActivity", ".LauncherActivity", ".MainActivity"):
    start = manifest.find('android:name="' + activity + '"')
    if start < 0:
        raise SystemExit("Quest panel patch: activity missing: " + activity)
    activity_start = manifest.rfind("        <activity", 0, start)
    activity_end = manifest.find("</activity>", start)
    self_closing_end = manifest.find("/>", start)
    if self_closing_end >= 0 and (activity_end < 0 or self_closing_end < activity_end):
        # Convert self-closing activities to a normal activity element so the
        # Quest window layout declaration can be nested inside it.
        tag_end = self_closing_end + 2
        tag = manifest[activity_start:tag_end]
        tag = tag[:-2].rstrip() + ">\n" + layout + "        </activity>"
        manifest = manifest[:activity_start] + tag + manifest[tag_end:]
    elif activity_end >= 0:
        if 'android:defaultWidth="1600dp"' not in manifest[activity_start:activity_end]:
            manifest = manifest[:activity_end] + layout + manifest[activity_end:]

try:
    ET.fromstring(manifest)
except ET.ParseError as error:
    raise SystemExit("Quest panel patch produced invalid AndroidManifest.xml: " + str(error))

manifest_file.write_text(manifest)
print("Meta Quest large-panel sizing applied to launcher and Minecraft activities")
