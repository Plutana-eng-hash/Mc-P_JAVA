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
import re

for activity in (".TestStorageActivity", ".LauncherActivity", ".MainActivity"):
    pattern = re.compile(r'<activity\b(?=[^>]*android:name="' + re.escape(activity) + r'")[^>]*?/?>')
    match = pattern.search(manifest)
    if match is None:
        raise SystemExit("Quest panel patch: activity missing: " + activity)
    tag = match.group(0)
    if 'android:defaultWidth="1600dp"' in manifest[match.end():match.end() + 200]:
        continue
    if tag.endswith("/>"):
        replacement = tag[:-2].rstrip() + ">\n" + layout + "        </activity>"
    else:
        replacement = tag + "\n" + layout.rstrip()
    manifest = manifest[:match.start()] + replacement + manifest[match.end():]

try:
    ET.fromstring(manifest)
except ET.ParseError as error:
    raise SystemExit("Quest panel patch produced invalid AndroidManifest.xml: " + str(error))

manifest_file.write_text(manifest)
print("Meta Quest large-panel sizing applied to launcher and Minecraft activities")
