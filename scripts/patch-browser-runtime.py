from pathlib import Path
import re

path = Path("runtime/frontend/src/main.tsx")
source = path.read_text()


app_style = source.index("App.style = css")
return_start = source.rfind("\n\treturn (", 0, app_style)
return_end = source.index("\n\t);", return_start, app_style) + len("\n\t);")
if return_start < 0 or return_end < len("\n\t);"):
    raise SystemExit("Could not locate the upstream App render block; refusing to patch.")

replacement = """
	return (
		<Runner
			version="1.16.5"
			fabric="0.19.5"
			auth={{
				playerName: (() => {
					const raw = new URLSearchParams(location.search).get("username") || "Player";
					return raw.replace(/[^A-Za-z0-9_]/g, "").slice(0, 16) || "Player";
				})(),
				uuid: "",
				accessToken: "0",
				userType: "legacy",
			}}
		/>
	);
"""
source = source[:return_start] + replacement + source[return_end:]

# Remove diagnostic-only code that is no longer rendered.
source = source.replace('import { dumpWasmJit } from "./dotnet/jitbench";\\n','')
source = source.replace('import { LogView } from "./ui/LogView";\\n','')
source = source.replace('import { OpfsExplorer } from "./fs";\\n','')
thread_start = source.find('\\n\\tlet toFixed = (x: number) => x.toFixed(0);')
thread_end = source.find('\\n\\treturn (', thread_start)
if thread_start >= 0 and thread_end >= 0:
    source = source[:thread_start] + source[thread_end:]

# Keep the original launcher implementation type-checked but never mount it.
source = source.replace('\\n\\treturn (\\n\\t\\t<Runner', '\\n\\tvoid play;\\n\\tvoid Launcher;\\n\\treturn (\\n\\t\\t<Runner')

# Keep the runtime focused on the game: remove upstream diagnostics and file-browser chrome.
header_start = source.find('\n\t\t\t<div class="header">')
canvas_start = source.find('\n\t\t\t<div class="canvas">', header_start)
if header_start < 0 or canvas_start < 0:
    raise SystemExit("Could not locate Runner header and canvas.")
source = source[:header_start] + source[canvas_start:]
source = source.replace('\n\t\t\t<LogView scrolling={true} />', '')
source = source.replace('\n\t\t\t<OpfsExplorer open={use(this.fsOpen)} />', '')
source = re.sub(r'\s+class:inactive=\{use\(this\.downloadProgress\)\.map\(\s*\(progress\) => progress === null\s*\)\}', '', source)
source = source.replace('width: min(100%, calc(60dvh * 854 / 480));', 'width: 100%;')
source = source.replace('height: auto;\n\t\taspect-ratio: 854 / 480;\n\t\tflex: none;', 'height: 100%;\n\t\taspect-ratio: auto;\n\t\tflex: 1;')
source = source.replace('align-self: center;', 'align-self: stretch;')
source = source.replace('font-size: clamp(1.25rem, 3vw, 2rem);', 'font-size: clamp(1rem, 2.5vw, 1.4rem);')
source = source.replace('font-size: 4rem;', 'font-size: 1rem;')
if 'version="1.16.5"' not in source or 'userType: "legacy"' not in source:
    raise SystemExit("Offline launch patch verification failed.")
# IKVM's Java security provider in this WASM build does not expose MD5.
# Generate the standard offline UUID with .NET's managed MD5 implementation instead.
launcher = Path("runtime/loader/MinecraftLauncher.cs")
launcher_source = launcher.read_text()
old_md5 = """\t\tvar digest = java.security.MessageDigest.getInstance("MD5"); // mono-wasm doesn't have md5 but ikvm does lol
\t\tvar hash = digest.digest(Encoding.UTF8.GetBytes($"OfflinePlayer:{playerName}"));"""
new_md5 = """\t\tvar hash = System.Security.Cryptography.MD5.HashData(Encoding.UTF8.GetBytes($"OfflinePlayer:{playerName}"));"""
if old_md5 not in launcher_source:
    raise SystemExit("Could not locate the upstream offline UUID MD5 call; refusing to patch.")
launcher_source = launcher_source.replace(old_md5, new_md5, 1)
launcher.write_text(launcher_source)

path.write_text(source)
print("Patched IKVMcraft to mount its download-aware Minecraft 1.16.5 Runner with an offline legacy profile.")
