from pathlib import Path
import base64
import json
import math
import re
import struct
import zlib
import xml.etree.ElementTree as ET

ROOT = Path(".")
RUNTIME = ROOT / "runtime-source/app_pojavlauncher/src/main"
VOXEL_FILE = ROOT / ".github/assets/y23_snowy_cabin_voxels.json"
if not VOXEL_FILE.is_file():
    raise SystemExit("Missing the checked-in Y23 Snowy Cabin voxel asset.")

data = json.loads(VOXEL_FILE.read_text())
if data.get("format") != "plt-voxel-cabin-v1":
    raise SystemExit("Unsupported cabin voxel asset format.")
raw = zlib.decompress(base64.b64decode(data["data"]))
if len(raw) != int(data["block_count"]) * 4:
    raise SystemExit("Cabin voxel payload is corrupt: unexpected decoded byte count.")

bounds = data["bounds"]
palette = data["palette"]
origin = data["origin"]
voxels = {}
for offset in range(0, len(raw), 4):
    x, y, z, block_id = struct.unpack("bbbb", raw[offset:offset + 4])
    if block_id < 0 or block_id >= len(palette):
        raise SystemExit("Cabin voxel payload contains an invalid palette index.")
    key = (bounds["x"] + x, bounds["y"] + y, bounds["z"] + z)
    voxels[key] = palette[block_id]

transparent = {
    "minecraft:air", "minecraft:cave_air", "minecraft:void_air",
    "minecraft:grass", "minecraft:fern", "minecraft:large_fern",
    "minecraft:oak_leaves", "minecraft:spruce_leaves",
    "minecraft:rose_bush", "minecraft:sweet_berry_bush",
    "minecraft:wheat", "minecraft:potatoes",
    "minecraft:potted_blue_orchid", "minecraft:potted_fern",
    "minecraft:potted_oak_sapling", "minecraft:potted_spruce_sapling",
}
colors = {
    "snow": (235, 243, 250, 255), "spruce": (62, 91, 66, 255),
    "wood": (132, 96, 59, 255), "spruce_log": (101, 75, 49, 255),
    "stone": (128, 128, 128, 255), "brick": (151, 83, 70, 255),
    "glass": (168, 215, 228, 150), "lantern": (255, 205, 105, 255),
    "leaves": (52, 98, 64, 255), "bed": (160, 52, 58, 255),
    "grass": (96, 133, 72, 255), "dirt": (121, 86, 60, 255),
}
def block_color(name):
    if name == "minecraft:snow": return colors["snow"]
    if "leaves" in name: return colors["leaves"]
    if "lantern" in name or "torch" in name: return colors["lantern"]
    if "glass" in name or "iron_bars" in name: return colors["glass"]
    if "bed" in name or "carpet" in name: return colors["bed"]
    if "spruce_log" in name or "stripped_spruce" in name: return colors["spruce_log"]
    if "spruce" in name or "oak_fence" in name or "oak_stairs" in name: return colors["wood"]
    if "brick" in name: return colors["brick"]
    if "stone" in name or "cobblestone" in name: return colors["stone"]
    if "grass" in name or "fern" in name or "bush" in name: return colors["grass"]
    if "dirt" in name or "farmland" in name: return colors["dirt"]
    return (145, 135, 119, 255)

# Build a compact, static GLB directly from the supplied 1.16.5 world blocks.
# The model is centered on the original player's saved position.
face_defs = [
    ((1, 0, 0), [(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
    ((-1,0,0),[(0,0,1),(0,1,1),(0,1,0),(0,0,0)]),
    ((0,1,0), [(0,1,1),(1,1,1),(1,1,0),(0,1,0)]),
    ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
    ((0,0,1), [(1,0,1),(1,1,1),(0,1,1),(0,0,1)]),
    ((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)]),
]
positions, normals, vertex_colors, indices = [], [], [], []
for (x, y, z), name in voxels.items():
    rgba = block_color(name)
    for normal, corners in face_defs:
        dx, dy, dz = normal
        neighbor = voxels.get((x + dx, y + dy, z + dz))
        if neighbor is not None and neighbor not in transparent:
            continue
        if neighbor == name:
            continue
        base = len(positions)
        for cx, cy, cz in corners:
            positions.append((
                x + cx - origin["x"],
                y + cy - origin["y"],
                z + cz - origin["z"],
            ))
            normals.append(normal)
            vertex_colors.append(rgba)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))

if not positions:
    raise SystemExit("Cabin voxel model produced no visible geometry.")

def pack_floats(values):
    return struct.pack("<" + "f" * len(values), *values)
def pack_u32(values):
    return struct.pack("<" + "I" * len(values), *values)
def align4(blob):
    return blob + (b"\0" * ((-len(blob)) % 4))

pos_flat = [v for p in positions for v in p]
norm_flat = [v for n in normals for v in n]
color_flat = bytes(v for c in vertex_colors for v in c)
bin_data = bytearray()
views, accessors = [], []
def add_view(blob, target):
    while len(bin_data) % 4:
        bin_data.append(0)
    offset = len(bin_data)
    bin_data.extend(blob)
    item = {"buffer": 0, "byteOffset": offset, "byteLength": len(blob)}
    if target:
        item["target"] = target
    views.append(item)
    return len(views) - 1
def add_accessor(view, component, count, kind, normalized=False, minimum=None, maximum=None):
    item = {"bufferView": view, "componentType": component, "count": count, "type": kind}
    if normalized:
        item["normalized"] = True
    if minimum is not None: item["min"] = minimum
    if maximum is not None: item["max"] = maximum
    accessors.append(item)
    return len(accessors) - 1

pview = add_view(pack_floats(pos_flat), 34962)
nview = add_view(pack_floats(norm_flat), 34962)
cview = add_view(color_flat, 34962)
iview = add_view(pack_u32(indices), 34963)
pmin = [min(p[i] for p in positions) for i in range(3)]
pmax = [max(p[i] for p in positions) for i in range(3)]
pa = add_accessor(pview, 5126, len(positions), "VEC3", minimum=pmin, maximum=pmax)
na = add_accessor(nview, 5126, len(normals), "VEC3")
ca = add_accessor(cview, 5121, len(vertex_colors), "VEC4", normalized=True)
ia = add_accessor(iview, 5125, len(indices), "SCALAR")
gltf = {
    "asset": {"version": "2.0", "generator": "Plt-JAVA Y23 Snowy Cabin converter"},
    "scene": 0, "scenes": [{"nodes": [0]}],
    "nodes": [{"name": "Y23 Snowy Cabin", "mesh": 0}],
    "meshes": [{"primitives": [{
        "attributes": {"POSITION": pa, "NORMAL": na, "COLOR_0": ca},
        "indices": ia, "material": 0, "mode": 4
    }]}],
    "materials": [{"pbrMetallicRoughness": {
        "baseColorFactor": [1,1,1,1], "metallicFactor": 0, "roughnessFactor": 1
    }, "doubleSided": True}],
    "buffers": [{"byteLength": len(bin_data)}],
    "bufferViews": views, "accessors": accessors,
}
json_chunk = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
json_chunk = align4(json_chunk)
bin_chunk = align4(bytes(bin_data))
total = 12 + 8 + len(json_chunk) + 8 + len(bin_chunk)
glb = (
    b"glTF" + struct.pack("<II", 2, total) +
    struct.pack("<I4s", len(json_chunk), b"JSON") + json_chunk +
    struct.pack("<I4s", len(bin_chunk), b"BIN\0") + bin_chunk
)
assets = RUNTIME / "assets"
world_assets = assets / "plt-worlds"
scene_assets = assets / "scenes"
world_assets.mkdir(parents=True, exist_ok=True)
scene_assets.mkdir(parents=True, exist_ok=True)
(world_assets / "y23-snowy-cabin.glb").write_bytes(glb)

# A screen panel is placed inside the cabin scene; the Quest activity binds it
# to Amethyst's existing Minecraft game Activity.
composition = {
    "nodes": [{
        "name": "Environment",
        "asset": 0,
        "extras": {
            "meta_spatial": {
                "components": {
                    "com.meta.aether.toolkit.SupportsLocomotion": {}
                },
                "version": 1
            }
        }
    }],
    "scenes": [{"name": "Y23 Snowy Cabin", "nodes": [0]}],
    "scene": 0,
    "assets": [{"name": "environment", "uri": "../plt-worlds/y23-snowy-cabin.glb"}],
    "asset": {"experience": False, "copyright": "", "version": "2.0",
              "generator": "Plt-JAVA", "minVersion": "2.0"}
}
(scene_assets / "Composition.glxf").write_text(json.dumps(composition, separators=(",", ":")))

# Add the Spatial SDK to the existing Amethyst runtime without replacing its
# Java/LWJGL implementation or its normal Android launcher.
gradle = RUNTIME.parents[1] / "build.gradle"
build = gradle.read_text()
if "minSdkVersion 32" not in build:
    build = build.replace("minSdkVersion 21", "minSdkVersion 32", 1)
# Spatial SDK inline classes target JVM 11. Keep legacy Amethyst Java at 8;
# D8 supports mixed class-file levels, so relax Gradle target validation below.
# AGP 9 removed the android.kotlinOptions DSL; strip any inherited block.
build = re.sub(r"(?m)^\s*kotlinOptions\s*\{[^}]*\}\s*$", "", build)
if "com.meta.spatial:meta-spatial-sdk-toolkit:0.15.0" not in build:
    deps = """dependencies {
    implementation 'com.meta.spatial:meta-spatial-sdk:0.15.0'
    implementation 'com.meta.spatial:meta-spatial-sdk-toolkit:0.15.0'
    implementation 'com.meta.spatial:meta-spatial-sdk-vr:0.15.0'
    implementation 'com.meta.spatial:meta-spatial-sdk-isdk:0.15.0'
    implementation 'androidx.lifecycle:lifecycle-runtime-ktx:2.8.6'
"""
    if "dependencies {" not in build:
        raise SystemExit("Could not find app dependencies block for Meta Spatial SDK.")
    build = build.replace("dependencies {", deps, 1)
gradle.write_text(build)

# Meta Spatial's toolkit contains inline JVM 11 bytecode. Keep the legacy
# Amethyst Java sources at Java 8, but compile the new Kotlin activity to 11.
build = build.replace("targetCompatibility JavaVersion.VERSION_1_8", "targetCompatibility JavaVersion.VERSION_11")
kotlin_target = """
tasks.withType(org.jetbrains.kotlin.gradle.tasks.KotlinCompile).configureEach {
    compilerOptions.jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_1_8)
}
"""
if "JvmTarget.JVM_1_8" not in build:
    build += kotlin_target
    gradle.write_text(build)


# AGP 9.3.1 has built-in Kotlin support. Enable it rather than applying the
# incompatible external kotlin-android plugin to this runtime.
gradle_properties = ROOT / "runtime-source/gradle.properties"
props = gradle_properties.read_text() if gradle_properties.exists() else ""
if re.search(r"(?m)^android\.builtInKotlin\s*=", props):
    props = re.sub(r"(?m)^android\.builtInKotlin\s*=.*$", "android.builtInKotlin=true", props)
else:
    props += "\nandroid.builtInKotlin=true\n"
gradle_properties.write_text(props)

ids = RUNTIME / "res/values/plt_quest_ids.xml"
ids.write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources><item name="plt_quest_game_screen" type="id"/></resources>
""")

activity = RUNTIME / "java/net/kdt/pojavlaunch/PltCabinVrActivity.kt"
activity.write_text(r'''package net.kdt.pojavlaunch

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import com.meta.spatial.core.Entity
import com.meta.spatial.core.Pose
import com.meta.spatial.core.Quaternion
import com.meta.spatial.core.SpatialFeature
import com.meta.spatial.core.Vector3
import com.meta.spatial.runtime.ReferenceSpace
import com.meta.spatial.toolkit.AppSystemActivity
import com.meta.spatial.toolkit.IntentPanelRegistration
import com.meta.spatial.toolkit.DpPerMeterDisplayOptions
import com.meta.spatial.toolkit.PanelRegistration
import com.meta.spatial.toolkit.Panel
import com.meta.spatial.toolkit.Transform
import com.meta.spatial.toolkit.Visible
import com.meta.spatial.toolkit.QuadShapeOptions
import com.meta.spatial.toolkit.UIPanelSettings
import com.meta.spatial.vr.VRFeature

class PltCabinVrActivity : AppSystemActivity() {
    private var cabinRoot: Entity? = null
    private val sceneScope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)

    override fun registerFeatures(): List<SpatialFeature> = listOf(VRFeature(this))

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        cabinRoot = Entity.create()
        sceneScope.launch {
            glXFManager.inflateGLXF(
                Uri.parse("apk:///scenes/Composition.glxf"),
                rootEntity = cabinRoot!!
            )
        }
    }

    override fun onSceneReady() {
        super.onSceneReady()
        scene.setReferenceSpace(ReferenceSpace.LOCAL_FLOOR)
        scene.setLightingEnvironment(
            ambientColor = Vector3(0.42f, 0.48f, 0.55f),
            sunColor = Vector3(2.2f, 2.25f, 2.4f),
            sunDirection = -Vector3(0.3f, 1.0f, -0.4f),
            environmentIntensity = 0.65f
        )
        scene.setViewOrigin(0.0f, 1.6f, 0.0f, 180.0f)
        scene.enableHolePunching(true)
        Entity.create(
            listOf(
                Panel(panelRegistrationId = R.id.plt_quest_game_screen),
                Transform(Pose(Vector3(0.0f, 1.55f, -2.6f), Quaternion.fromAxisAngle(Vector3(0.0f, 1.0f, 0.0f), 180.0f))),
                Visible(true)
            )
        )
    }

    override fun onDestroy() {
        sceneScope.cancel()
        super.onDestroy()
    }

    override fun registerPanels(): List<PanelRegistration> = listOf(
        IntentPanelRegistration(
            registrationId = R.id.plt_quest_game_screen,
            intentCreator = {
                Intent(this, MainActivity::class.java).apply {
                    action = Intent.ACTION_MAIN
                    putExtra("plt_embedded_panel", true)
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                }
            },
            settingsCreator = {
                UIPanelSettings(shape = QuadShapeOptions(width = 3.4f, height = 1.91f), display = DpPerMeterDisplayOptions(dpPerMeter = 300f, resolutionScale = 1.0f))
            }
        )
    )
}
''')

# Run the real Minecraft renderer Activity inside the Quest panel. The launcher
# Activity only displays menus, so embedding it leaves the panel without gameplay.
main_activity = next(RUNTIME.rglob("MainActivity.java"), None)
if main_activity is None:
    raise SystemExit("Could not find Amethyst MainActivity.java for Quest panel sizing patch.")
main_source = main_activity.read_text()
class_match = re.search(r"(public class MainActivity[^\\{]*\\{)", main_source)
if not class_match:
    raise SystemExit("Could not locate MainActivity class declaration.")
embedded_fullscreen = '''
    // In the Quest cabin this Activity is hosted as a resizable Spatial panel.
    // Do not force phone-style immersive fullscreen over the panel's own bounds.
    @Override
    public boolean setFullscreen() {
        return !getIntent().getBooleanExtra("plt_embedded_panel", false);
    }

'''
if "plt_embedded_panel" not in main_source:
    pos = class_match.end()
    main_source = main_source[:pos] + embedded_fullscreen + main_source[pos:]
main_activity.write_text(main_source)

manifest = RUNTIME / "AndroidManifest.xml"
m = manifest.read_text()
if "xmlns:metavr=" not in m:
    m = m.replace(
        "<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\"",
        "<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" xmlns:metavr=\"http://schemas.meta.com/metavr-sdk\"",
        1
    )
if "uses-metavr-sdk" not in m:
    m = m.replace(
        "<application",
        '<metavr:uses-metavr-sdk metavr:minSdkVersion="69" metavr:targetSdkVersion="207" />\n    <uses-feature android:name="android.hardware.vr.headtracking" android:required="false" />\n    <application',
        1
    )
if "com.oculus.supportedDevices" not in m:
    m = m.replace(
        "<application",
        '<application',
        1
    )
    m = m.replace(
        "</application>",
        '    <meta-data android:name="com.oculus.supportedDevices" android:value="quest2|questpro|quest3|quest3s" />\n        <activity android:name=".PltCabinVrActivity" android:exported="true" android:launchMode="singleTask" android:screenOrientation="landscape" android:theme="@android:style/Theme.Black.NoTitleBar.Fullscreen" android:configChanges="density|smallestScreenSize|screenSize|screenLayout|orientation|keyboardHidden|keyboard|navigation|uiMode" android:resizeableActivity="false">\n            <intent-filter>\n                <action android:name="android.intent.action.MAIN" />\n                <category android:name="com.oculus.intent.category.VR" />\n                <category android:name="android.intent.category.DEFAULT" />\n                <category android:name="com.oculus.intent.category.VR_HOME_LAUNCHER" />\n            </intent-filter>\n        </activity>\n    </application>',
        1
    )

# Mark the existing Minecraft game Activity as embeddable. Spatial SDK uses
# the Android activity itself as the live 3D panel surface.
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ET.register_namespace("metavr", "http://schemas.meta.com/metavr-sdk")
ET.register_namespace("tools", "http://schemas.android.com/tools")
root = ET.fromstring(m)
android_ns = "{http://schemas.android.com/apk/res/android}"
application = root.find("application")
if application is None:
    raise SystemExit("Runtime manifest has no application element.")
for activity_node in application.findall("activity"):
    activity_name = activity_node.get(android_ns + "name", "")
    if activity_name.endswith(("MainActivity", "LauncherActivity")):
        activity_node.set(android_ns + "allowEmbedded", "true")
        activity_node.set(android_ns + "resizeableActivity", "true")
        activity_node.set(android_ns + "exported", "true")
        if activity_name.endswith("MainActivity"):
            # Embedded game panels must follow the panel's aspect ratio rather than
            # locking the whole Android Activity to the headset's landscape display.
            activity_node.attrib.pop(android_ns + "screenOrientation", None)
        # Meta Spatial hybrid apps identify embedded Android activities as 2D.
        has_2d_filter = any(
            any(category.get(android_ns + "name") == "com.oculus.intent.category.2D"
                for category in intent_filter.findall("category"))
            for intent_filter in activity_node.findall("intent-filter")
        )
        if not has_2d_filter:
            panel_filter = ET.SubElement(activity_node, "intent-filter")
            ET.SubElement(panel_filter, "action", {
                android_ns + "name": "android.intent.action.MAIN"
            })
            ET.SubElement(panel_filter, "category", {
                android_ns + "name": "android.intent.category.DEFAULT"
            })
            ET.SubElement(panel_filter, "category", {
                android_ns + "name": "com.oculus.intent.category.2D"
            })
if not any(node.get(android_ns + "name") == "com.oculus.vr.focusaware" for node in application.findall("meta-data")):
    ET.SubElement(application, "meta-data", {
        android_ns + "name": "com.oculus.vr.focusaware",
        android_ns + "value": "true",
    })
if not any(node.get(android_ns + "name") == "libossdk.oculus.so" for node in application.findall("uses-native-library")):
    ET.SubElement(application, "uses-native-library", {
        android_ns + "name": "libossdk.oculus.so",
        android_ns + "required": "false",
    })
manifest.write_text(ET.tostring(root, encoding="unicode"))

print(f"Built Y23 Snowy Cabin Quest scene: {len(voxels)} source blocks, {len(indices)//6} visible quads, {len(glb)} byte GLB.")
print("Added Meta Spatial SDK immersive activity and Minecraft activity-panel registration.")
