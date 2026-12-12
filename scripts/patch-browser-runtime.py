from pathlib import Path

path = Path("runtime/frontend/src/main.tsx")
source = path.read_text()

old_version = 'this.version = "26.2";'
if old_version not in source:
    raise SystemExit("Upstream Minecraft version default changed; refusing to patch.")
source = source.replace(old_version, 'this.version = "1.16.5";', 1)

app_style = source.index("App.style = css")
return_start = source.rfind("\n\treturn (", 0, app_style)
return_end = source.index("\n\t);", return_start, app_style) + len("\n\t);")
if return_start < 0 or return_end < len("\n\t);"):
    raise SystemExit("Could not locate the upstream App render block; refusing to patch.")

replacement = """
\tthis.cx.mount = () => {
\t\tconst params = new URLSearchParams(location.search);
\t\tconst rawName = params.get("username") || "Player";
\t\tconst playerName = rawName.replace(/[^A-Za-z0-9_]/g, "").slice(0, 16) || "Player";
\t\t// Offline legacy profile: no Microsoft account or login flow.
\t\t// The launcher creates the standard offline UUID for an empty UUID.
\t\tplay({ playerName, uuid: "", accessToken: "0", userType: "legacy" });
\t};
\n\treturn <div><div>{use(this.runner)}</div></div>;
"""
source = source[:return_start] + replacement + source[return_end:]
if 'this.version = "1.16.5";' not in source or 'userType: "legacy"' not in source:
    raise SystemExit("Offline launch patch verification failed.")
path.write_text(source)
print("Patched IKVMcraft for direct Minecraft 1.16.5 offline-profile launch.")
